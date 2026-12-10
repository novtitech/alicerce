"""Testes da ferramenta alicerce.py (gate, roteamento, segredos, validação, instalação)."""
from __future__ import annotations

import io
import json
import os
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "plugins" / "alicerce" / "ferramentas"))

import alicerce  # noqa: E402

from test_hooks import CHAVE_AWS, repo_temporario  # noqa: E402

FERRAMENTA = RAIZ / "plugins" / "alicerce" / "ferramentas" / "alicerce.py"


def cli(*args: str, cwd: Path) -> subprocess.CompletedProcess:
    env = dict(os.environ, CLAUDE_PROJECT_DIR=str(cwd))
    return subprocess.run([sys.executable, str(FERRAMENTA), *args], cwd=cwd, env=env, capture_output=True, text=True)


class Globs(unittest.TestCase):
    def test_globs(self):
        casos = [
            ("src/a.py", "src/**/*.py", True), ("src/x/y/a.py", "src/**/*.py", True),
            ("a.py", "**/*.py", True), ("src/a.ts", "src/**/*.py", False),
            ("app/x.tsx", "**/*.{ts,tsx}", True), (".env", ".env", True), ("cfg/.env.prod", "**/.env.*", True),
            ("./src/a.py", "src/*.py", True), ("src/sub/a.py", "src/*.py", False),
        ]
        for caminho, padrao, esperado in casos:
            self.assertEqual(alicerce.casa_glob(caminho, padrao), esperado, (caminho, padrao))


class Gate(unittest.TestCase):
    def test_acumula_falhas_e_nao_para_na_primeira(self):
        repo = repo_temporario(config='[etapas]\na = "false"\nb = "true"\n')
        r = cli("verificar", "--json", cwd=repo)
        dados = json.loads(r.stdout)
        self.assertEqual(r.returncode, 1)
        self.assertEqual([e["ok"] for e in dados["etapas"]], [False, True])

    def test_sem_etapas_nao_finge_verde(self):
        repo = repo_temporario(config="[projeto]\nnome='x'\n")
        self.assertEqual(cli("verificar", cwd=repo).returncode, 2)

    def test_etapa_citada_sem_comando_falha(self):
        repo = repo_temporario(config='[etapas]\na = "true"\n[portao]\ncompleto = ["a", "fantasma"]\n')
        self.assertEqual(cli("verificar", cwd=repo).returncode, 1)

    def test_conjunto_rapido_nao_grava_carimbo(self):
        repo = repo_temporario(config='[etapas]\na = "true"\n[portao]\nrapido = ["a"]\n')
        (repo / "x").write_text("1")
        cli("verificar", "--conjunto", "rapido", cwd=repo)
        self.assertFalse((repo / ".alicerce/estado/verificacao.json").exists())


class Roteamento(unittest.TestCase):
    def test_rotas(self):
        cfg = alicerce._mesclar(alicerce.PADRAO, {"revisao": {"sempre": ["revisor-codigo"], "rotas": [
            {"arquivos": ["**/auth/**", "**/*.sql"], "revisores": ["auditor-seguranca"]},
            {"arquivos": ["**/package.json", "**/*.lock"], "revisores": ["auditor-dependencias"]},
            {"arquivos": ["**/*.md"], "exceto": ["CHANGELOG.md"], "revisores": ["revisor-documentacao"]},
        ]}})
        r = alicerce.rotear(cfg, ["src/auth/login.ts", "package.json", "CHANGELOG.md"])
        self.assertEqual(r["auditor-seguranca"], ["src/auth/login.ts"])
        self.assertEqual(r["auditor-dependencias"], ["package.json"])
        self.assertNotIn("revisor-documentacao", r)
        self.assertEqual(len(r["revisor-codigo"]), 3)
        self.assertEqual(alicerce.rotear(cfg, []), {})


class Segredos(unittest.TestCase):
    def test_diff_com_segredo_falha_e_escape_passa(self):
        repo = repo_temporario()
        (repo / "a.py").write_text(f'K = "{CHAVE_AWS}"\n')
        self.assertEqual(cli("segredos", cwd=repo).returncode, 1)
        (repo / "a.py").write_text(f'K = "{CHAVE_AWS}"  # alicerce-ok: fixture\n')
        self.assertEqual(cli("segredos", cwd=repo).returncode, 0)

    def test_padrao_extra_do_projeto(self):
        repo = repo_temporario(config='[[segredos.padroes]]\nregex = "INTERNO-[0-9]{6}"\ndescricao = "id interno"\n')
        (repo / "b.txt").write_text("INTERNO-123456\n")
        r = cli("segredos", cwd=repo)
        self.assertEqual(r.returncode, 1)
        self.assertIn("id interno", r.stdout)


class ValidarPack(unittest.TestCase):
    def test_os_packs_deste_repositorio_sao_validos(self):
        nucleo = RAIZ / "plugins" / "alicerce"
        dominios = RAIZ / "plugins" / "alicerce-dominios"
        for pack, externos in ((nucleo, set()), (dominios, alicerce._nomes_de(nucleo))):
            rel = alicerce.validar_pack(pack, externos)
            self.assertEqual(rel.erros, [], f"{pack.name}: {rel.erros}")

    def test_detecta_problemas_comuns(self):
        d = Path(tempfile.mkdtemp())
        (d / "skills" / "boa").mkdir(parents=True)
        (d / "skills" / "boa" / "SKILL.md").write_text("---\nname: outra\ndescription: x\n---\ncorpo\n")
        (d / "agents").mkdir()
        (d / "agents" / "a.md").write_text("Linha antes\n---\nname: a\n---\n")
        (d / "regras").mkdir()
        (d / "regras" / "r.md").write_text("---\napplyTo: '**'\n---\n[x](nao-existe.md)\n")
        rel = alicerce.validar_pack(d)
        texto = "\n".join(rel.erros)
        self.assertIn("difere da pasta", texto)
        self.assertIn("fora da linha 1", texto)
        self.assertIn("applyTo", texto)
        self.assertIn("link quebrado", texto)


class Instalacao(unittest.TestCase):
    def test_instala_preserva_editado_e_atualiza_o_resto(self):
        destino = Path(tempfile.mkdtemp())
        with redirect_stdout(io.StringIO()):
            self.assertEqual(alicerce.main(["instalar", "--destino", str(destino), "--perfil", "python", "--github"]), 0)
        for esperado in ["alicerce.toml", "CLAUDE.md", "AGENTS.md", ".claude/settings.json",
                         ".claude/rules/alicerce-00-invariantes.md", ".alicerce/alicerce.py",
                         ".alicerce/referencias/formato-de-achados.md", ".alicerce/lock.json",
                         ".github/pull_request_template.md", "docs/governanca/imposicao.md"]:
            self.assertTrue((destino / esperado).exists(), esperado)
        self.assertIn(".alicerce/estado/", (destino / ".gitignore").read_text())
        editado = destino / ".claude/rules/alicerce-testes.md"
        editado.write_text("minha versão\n")
        lock = json.loads((destino / ".alicerce/lock.json").read_text())
        lock[".claude/rules/alicerce-seguranca.md"] = "hash-antigo-qualquer"
        (destino / ".alicerce/lock.json").write_text(json.dumps(lock))
        (destino / ".claude/rules/alicerce-seguranca.md").write_text("versão instalada antiga\n")
        lock[".claude/rules/alicerce-seguranca.md"] = alicerce._hash(destino / ".claude/rules/alicerce-seguranca.md")
        (destino / ".alicerce/lock.json").write_text(json.dumps(lock))
        with redirect_stdout(io.StringIO()):
            alicerce.main(["atualizar", "--destino", str(destino), "--perfil", "python"])
        self.assertEqual(editado.read_text(), "minha versão\n")
        self.assertNotEqual((destino / ".claude/rules/alicerce-seguranca.md").read_text(), "versão instalada antiga\n")

    def test_modelos_saem_fixados_por_sha(self):
        sha = "0123456789abcdef0123456789abcdef01234567"
        destino = Path(tempfile.mkdtemp())
        with redirect_stdout(io.StringIO()):
            self.assertEqual(alicerce.main(["instalar", "--destino", str(destino), "--perfil", "generico",
                                            "--github", "--sha", sha]), 0)
        for rel in [".github/workflows/qualidade.yml", ".github/workflows/revisao-ia.yml",
                    ".github/workflows/pr-regras.yml", ".github/workflows/seguranca.yml",
                    ".claude/settings.json"]:
            texto = (destino / rel).read_text()
            self.assertNotIn("__ALICERCE_SHA__", texto, rel)
            self.assertIn(sha, texto, rel)
        self.assertNotIn("@v0.", (destino / ".github/workflows/revisao-ia.yml").read_text())
        # Lock guarda o hash do conteúdo instalado: reinstalar com o mesmo SHA não muda nada.
        saida = io.StringIO()
        with redirect_stdout(saida):
            alicerce.main(["atualizar", "--destino", str(destino), "--perfil", "generico", "--github", "--sha", sha])
        self.assertIn("0 atualizado(s), 0 preservado(s)", saida.getvalue())

    def test_sha_invalido_e_recusado(self):
        with redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
            self.assertEqual(alicerce.main(["instalar", "--destino", tempfile.mkdtemp(), "--sha", "v0.1.0"]), 2)

    def test_todos_os_perfis_tem_config_valida(self):
        import tomllib
        for perfil in (RAIZ / "plugins" / "alicerce" / "perfis").iterdir():
            dados = tomllib.loads((perfil / "alicerce.toml").read_text(encoding="utf-8"))
            self.assertTrue(dados.get("etapas"), perfil.name)
            for conjunto in ("rapido", "completo"):
                for etapa in dados.get("portao", {}).get(conjunto, []):
                    self.assertIn(etapa, dados["etapas"], f"{perfil.name}: {conjunto} cita {etapa}")
            self.assertTrue((perfil / "revisao.md").exists(), perfil.name)


class Doutor(unittest.TestCase):
    def _doutor(self, projeto: Path, ci: bool) -> str:
        env = {k: v for k, v in os.environ.items() if k != "CI"}
        env["CLAUDE_PROJECT_DIR"] = str(projeto)
        if ci:
            env["CI"] = "true"
        r = subprocess.run([sys.executable, str(FERRAMENTA), "doutor"], cwd=projeto, env=env,
                           capture_output=True, text=True)
        return r.stdout + r.stderr

    def test_branch_protegida_avisa_localmente_e_nao_no_ci(self):
        projeto = repo_temporario("main", '[etapas]\ntestes = "true"\n')
        self.assertIn("branch protegida", self._doutor(projeto, ci=False))
        self.assertNotIn("branch protegida", self._doutor(projeto, ci=True))


class ExemploIntegrado(unittest.TestCase):
    def test_gate_do_exemplo_fica_verde(self):
        exemplo = RAIZ / "exemplos" / "projeto-python"
        env = dict(os.environ, CLAUDE_PROJECT_DIR=str(exemplo))
        r = subprocess.run([sys.executable, str(FERRAMENTA), "verificar", "--etapas", "testes,tipos-basicos"],
                           cwd=exemplo, env=env, capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)


if __name__ == "__main__":
    unittest.main()


def _git(repo: Path, *args: str) -> None:
    subprocess.run(["git", *args], cwd=repo, check=True, capture_output=True)


def _commitar(repo: Path, msg: str = "c") -> None:
    _git(repo, "add", "-A")
    _git(repo, "commit", "-q", "-m", msg)


class AuditoriaFerramenta(unittest.TestCase):
    """Regressões dos achados da auditoria de segurança de 2026-12-10."""

    def test_base_inexistente_e_erro_e_nao_nenhum_segredo(self):
        repo = repo_temporario()
        (repo / "cred.py").write_text(f'K = "{CHAVE_AWS}"\n')
        _commitar(repo)
        self.assertEqual(cli("segredos", "--base", "main", cwd=repo).returncode, 1)
        r = cli("segredos", "--base", "origin/main", cwd=repo)
        self.assertEqual(r.returncode, 2)
        self.assertIn("não existe", r.stderr)
        self.assertEqual(cli("rotear", "--base", "origin/main", cwd=repo).returncode, 2)

    def test_base_com_opcao_nao_vira_argumento_do_git(self):
        repo = repo_temporario()
        alvo = repo / "escrito.txt"
        for cmd in ("segredos", "rotear"):
            r = cli(cmd, f"--base=--output={alvo}", cwd=repo)
            self.assertEqual(r.returncode, 2, cmd)
        self.assertFalse(alvo.exists())

    def test_linha_que_comeca_com_mais_mais_nao_cancela_a_varredura(self):
        repo = repo_temporario()
        (repo / "app.py").write_text("x = 1\n")
        _commitar(repo)
        (repo / "app.py").write_text(f'x = 1\n++ qualquer\nk = "{CHAVE_AWS}"\n')
        r = cli("segredos", cwd=repo)
        self.assertEqual(r.returncode, 1, r.stdout)
        self.assertIn("app.py:3:", r.stdout)  # número real da linha

    def test_nome_nao_ascii_e_varrido_e_roteado(self):
        repo = repo_temporario(config='[revisao]\nsempre = []\n[[revisao.rotas]]\narquivos = ["**/*.py"]\nrevisores = ["x"]\n')
        _commitar(repo)
        (repo / "configuração.py").write_text(f'K = "{CHAVE_AWS}"\n')
        _git(repo, "add", "configuração.py")
        self.assertEqual(cli("segredos", cwd=repo).returncode, 1)
        dados = json.loads(cli("rotear", "--json", cwd=repo).stdout)
        self.assertEqual(dados["revisores"], {"x": ["configuração.py"]})

    def test_arquivo_novo_nao_utf8_e_varrido(self):
        repo = repo_temporario()
        (repo / "latin1.py").write_bytes(b"caf\xe9 = 1\nK = '" + CHAVE_AWS.encode() + b"'\n")
        self.assertEqual(cli("segredos", cwd=repo).returncode, 1)

    def test_escape_so_vale_como_comentario(self):
        repo = repo_temporario()
        (repo / "a.py").write_text(f'K = "{CHAVE_AWS}alicerce-ok"\n')
        self.assertEqual(cli("segredos", cwd=repo).returncode, 1)

    def test_formatos_comuns_de_segredo(self):
        padroes = alicerce.padroes_segredo(alicerce._mesclar(alicerce.PADRAO, {}))
        # Montados por concatenação para a própria varredura do repositório não acusá-los.
        positivos = ['DB_PASS' + 'WORD="Sup3rSecretValue123"', '{"pass' + 'word": "abcdefgh12345678xyz"}',
                     "api_" + "key: abcdefgh12345678xyzw", "-----BEGIN PGP PRIVATE" + " KEY BLOCK-----",
                     "ASIA" + "ABCDEFGHIJKLMNOP", "postgres://app:" + "s3nh4forte@db:5432/x"]
        negativos = ["secret_key = settings.SECRET_KEY_FROM_ENV", "password: ${{ secrets.DB }}",
                     'api_key = os.environ["API_KEY"]', "postgres://app:${SENHA}@db/x"]
        for linha in positivos:
            self.assertTrue(alicerce.achar_segredos(linha, padroes), linha)
        for linha in negativos:
            self.assertFalse(alicerce.achar_segredos(linha, padroes), linha)

    def test_config_de_tipo_errado_nao_desliga_a_varredura(self):
        repo = repo_temporario(config='[segredos]\nignorar = "**"\npadroes = ["x"]\n')
        (repo / "novo.py").write_text(f'K = "{CHAVE_AWS}"\n')
        r = cli("segredos", cwd=repo)
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)

    def test_glob_invalido_nao_derruba(self):
        self.assertFalse(alicerce.casa_glob("a.py", "[z-a]"))

    def test_estado_nao_confunde_pastas_parecidas_com_a_de_estado(self):
        repo = repo_temporario()
        (repo / ".alicerce").mkdir()
        (repo / ".alicerce" / "estado_hack.py").write_text("x = 1\n")
        estado, _ = alicerce.estado_verificacao(repo)
        self.assertNotEqual(estado, "limpo")

    def test_instalador_nao_escreve_atraves_de_link(self):
        destino = Path(tempfile.mkdtemp())
        fora = Path(tempfile.mkdtemp())
        (destino / "docs").symlink_to(fora, target_is_directory=True)
        (destino / "CLAUDE.md").symlink_to(fora / "criado_fora.md")
        saida = io.StringIO()
        with redirect_stdout(saida):
            alicerce.main(["instalar", "--destino", str(destino), "--perfil", "generico"])
        self.assertEqual(list(fora.iterdir()), [])
        self.assertIn("RECUSADOS", saida.getvalue())

    def test_lock_ilegivel_para_com_mensagem(self):
        destino = Path(tempfile.mkdtemp())
        (destino / ".alicerce").mkdir()
        (destino / ".alicerce" / "lock.json").write_text("{")
        with redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
            self.assertEqual(alicerce.main(["atualizar", "--destino", str(destino), "--perfil", "generico"]), 2)

    def test_validar_pack_recusa_link_para_fora_do_repositorio(self):
        pack = Path(tempfile.mkdtemp())
        (pack / "skills" / "boa").mkdir(parents=True)
        (pack / "skills" / "boa" / "SKILL.md").write_text(
            "---\nname: boa\ndescription: Faz x. Use quando y.\n---\n[a](../../../../../../etc/passwd)\n")
        rel = alicerce.validar_pack(pack)
        self.assertTrue(any("sai do repositório" in e for e in rel.erros), rel.erros)

    def test_validar_pack_nao_quebra_com_hooks_malformado(self):
        pack = Path(tempfile.mkdtemp())
        (pack / "hooks").mkdir()
        (pack / "hooks" / "hooks.json").write_text('{"hooks": []}')
        rel = alicerce.validar_pack(pack)
        self.assertTrue(rel.erros)
