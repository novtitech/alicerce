#!/usr/bin/env python3
"""alicerce: gate único, roteamento de revisores, varredura de segredos,
validação do pack e instalação com lock.

Só usa a biblioteca padrão (Python >= 3.11, por causa do tomllib), para rodar
igual na máquina de desenvolvimento, no hook do Claude Code e no CI.

Subcomandos:
  verificar      roda as etapas do gate declaradas em alicerce.toml
  estado         diz se a última verificação verde ainda vale para a árvore atual
  rotear         diz quais revisores chamar para os arquivos alterados
  segredos       procura segredos nas linhas acrescentadas do diff
  validar-pack   confere skills, agentes, regras, links e hooks de um pack
  doutor         confere configuração e ferramentas
  instalar       instala regras, modelos e a própria ferramenta num projeto
  atualizar      atualiza o que foi instalado sem tocar no que a pessoa editou
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shlex
import shutil
import subprocess
import sys
import time
from dataclasses import dataclass, field
from pathlib import Path

try:
    import tomllib
except ModuleNotFoundError:  # pragma: no cover - Python < 3.11
    tomllib = None

VERSAO = "0.1.0"
ARQUIVO_CONFIG = "alicerce.toml"
DIR_ESTADO = Path(".alicerce") / "estado"
ARQUIVO_CARIMBO = DIR_ESTADO / "verificacao.json"
ARQUIVO_LOCK = Path(".alicerce") / "lock.json"
MARCADOR_ESCAPE = "alicerce-ok"

# --------------------------------------------------------------------------
# Configuração
# --------------------------------------------------------------------------

PADRAO = {
    "projeto": {
        "nome": "",
        "idioma": "pt-BR",
        "branch_principal": "main",
        "branches_protegidas": ["main", "master", "develop"],
        "app_de_referencia": "",
    },
    "etapas": {},
    "portao": {"rapido": [], "completo": [], "ao_parar": "avisar"},
    "formatadores": {},
    "guardas": {
        "modo_bash": "negar",
        "caminhos_protegidos": [".env", ".env.*", "**/.env", "**/.env.*", "**/*.pem", "**/*.key"],
        "excecoes_protegidas": ["**/.env.example", "**/.env.sample", "**/.env.template", ".env.example"],
        "descartaveis": [
            "target", "node_modules", "dist", "build", ".next", "coverage",
            "__pycache__", ".pytest_cache", ".mypy_cache", ".ruff_cache", "tmp", ".turbo", "out",
        ],
        "hosts_producao": [],
        "comandos": [],
    },
    "segredos": {"ignorar": [], "padroes": []},
    "padroes": [],
    "revisao": {"checklist": ".alicerce/revisao.md", "sempre": ["revisor-codigo"], "rotas": []},
}


def _mesclar(base: dict, extra: dict) -> dict:
    saida = dict(base)
    for chave, valor in extra.items():
        if isinstance(valor, dict) and isinstance(saida.get(chave), dict):
            saida[chave] = _mesclar(saida[chave], valor)
        else:
            saida[chave] = valor
    return saida


def raiz_projeto(inicio: Path | None = None) -> Path:
    env = os.environ.get("CLAUDE_PROJECT_DIR")
    if env and inicio is None:
        return Path(env)
    atual = (inicio or Path.cwd()).resolve()
    for p in [atual, *atual.parents]:
        if (p / ARQUIVO_CONFIG).exists() or (p / ".git").exists():
            return p
    return atual


def carregar_config(raiz: Path) -> tuple[dict, list[str]]:
    """Devolve (config mesclada com o padrão, avisos). Nunca levanta exceção."""
    avisos: list[str] = []
    caminho = raiz / ARQUIVO_CONFIG
    if not caminho.exists():
        return _mesclar(PADRAO, {}), [f"{ARQUIVO_CONFIG} não encontrado: usando padrões"]
    if tomllib is None:
        return _mesclar(PADRAO, {}), ["Python < 3.11: tomllib ausente, usando padrões"]
    try:
        dados = tomllib.loads(caminho.read_text(encoding="utf-8"))
    except Exception as erro:  # noqa: BLE001 - qualquer erro de leitura vira aviso
        return _mesclar(PADRAO, {}), [f"{ARQUIVO_CONFIG} inválido: {erro}"]
    return _mesclar(PADRAO, dados), avisos


# --------------------------------------------------------------------------
# Globs com ** e {a,b}
# --------------------------------------------------------------------------

_CACHE_GLOB: dict[str, re.Pattern] = {}


def _glob_para_regex(padrao: str) -> str:
    i, saida = 0, []
    while i < len(padrao):
        c = padrao[i]
        if padrao.startswith("**/", i):
            saida.append("(?:.*/)?")
            i += 3
            continue
        if padrao.startswith("**", i):
            saida.append(".*")
            i += 2
            continue
        if c == "*":
            saida.append("[^/]*")
        elif c == "?":
            saida.append("[^/]")
        elif c == "{":
            fim = padrao.find("}", i)
            if fim == -1:
                saida.append(re.escape(c))
            else:
                opcoes = padrao[i + 1:fim].split(",")
                saida.append("(?:" + "|".join(_glob_para_regex(o) for o in opcoes) + ")")
                i = fim + 1
                continue
        elif c == "[":
            fim = padrao.find("]", i)
            if fim == -1:
                saida.append(re.escape(c))
            else:
                saida.append(padrao[i:fim + 1])
                i = fim + 1
                continue
        else:
            saida.append(re.escape(c))
        i += 1
    return "".join(saida)


def casa_glob(caminho: str, padrao: str) -> bool:
    caminho = caminho.replace("\\", "/")
    while caminho.startswith("./"):
        caminho = caminho[2:]
    rx = _CACHE_GLOB.get(padrao)
    if rx is None:
        rx = re.compile("^" + _glob_para_regex(padrao) + "$")
        _CACHE_GLOB[padrao] = rx
    return bool(rx.match(caminho))


def casa_algum(caminho: str, padroes: list[str]) -> bool:
    return any(casa_glob(caminho, p) for p in padroes)


# --------------------------------------------------------------------------
# Git
# --------------------------------------------------------------------------


def git(raiz: Path, *args: str, binario: bool = False) -> str | bytes | None:
    try:
        r = subprocess.run(["git", "-C", str(raiz), *args], capture_output=True, timeout=20)
    except (OSError, subprocess.TimeoutExpired):
        return None
    if r.returncode != 0:
        return None
    return r.stdout if binario else r.stdout.decode("utf-8", "replace")


def branch_atual(raiz: Path) -> str:
    saida = git(raiz, "branch", "--show-current")
    return (saida or "").strip()


def arquivos_alterados(raiz: Path, base: str | None) -> list[str]:
    """Arquivos alterados em relação à base (merge-base), mais os não rastreados."""
    arquivos: set[str] = set()
    if base:
        mb = git(raiz, "merge-base", base, "HEAD")
        ref = (mb or base).strip()
        saida = git(raiz, "diff", "--name-only", ref)
    else:
        saida = git(raiz, "diff", "--name-only", "HEAD")
    arquivos.update(l for l in (saida or "").splitlines() if l)
    nao_rastreados = git(raiz, "ls-files", "--others", "--exclude-standard")
    arquivos.update(l for l in (nao_rastreados or "").splitlines() if l)
    return sorted(arquivos)


def impressao_digital(raiz: Path) -> str | None:
    """Hash do estado da árvore de trabalho (HEAD + mudanças + não rastreados).

    Ignora a pasta de estado do próprio alicerce, para que gravar o carimbo
    não invalide o carimbo.
    """
    head = git(raiz, "rev-parse", "HEAD")
    if head is None:
        return None
    h = hashlib.sha256(head.strip().encode())
    diff = git(raiz, "diff", "HEAD", "--binary", "--", ".", f":(exclude){DIR_ESTADO.as_posix()}", binario=True)
    h.update(diff or b"")
    novos = git(raiz, "ls-files", "--others", "--exclude-standard", "-z", binario=True) or b""
    for nome in sorted(n for n in novos.split(b"\0") if n):
        texto = nome.decode("utf-8", "replace")
        if texto.startswith(DIR_ESTADO.as_posix()):
            continue
        h.update(nome)
        try:
            h.update(hashlib.sha256((raiz / texto).read_bytes()).digest())
        except OSError:
            pass
    return h.hexdigest()


# --------------------------------------------------------------------------
# verificar / estado
# --------------------------------------------------------------------------


@dataclass
class ResultadoEtapa:
    nome: str
    comando: str
    ok: bool
    codigo: int | None
    segundos: float
    cauda: str = ""


def _executar(nome: str, comando: str, raiz: Path, silencioso: bool) -> ResultadoEtapa:
    inicio = time.monotonic()
    if not silencioso:
        print(f"\n▶ {nome}: {comando}", flush=True)
    try:
        r = subprocess.run(comando, shell=True, cwd=raiz, capture_output=silencioso, text=True)
        codigo = r.returncode
        cauda = ""
        if silencioso:
            cauda = "\n".join(((r.stdout or "") + (r.stderr or "")).splitlines()[-30:])
    except OSError as erro:
        codigo, cauda = None, str(erro)
    return ResultadoEtapa(nome, comando, codigo == 0, codigo, round(time.monotonic() - inicio, 2), cauda)


def etapas_do_conjunto(cfg: dict, conjunto: str | None, explicitas: list[str] | None) -> list[str]:
    if explicitas:
        return explicitas
    lista = cfg["portao"].get(conjunto or "completo") or []
    return lista or list(cfg["etapas"].keys())


def cmd_verificar(args) -> int:
    raiz = raiz_projeto()
    cfg, avisos = carregar_config(raiz)
    for a in avisos:
        print(f"aviso: {a}", file=sys.stderr)
    nomes = etapas_do_conjunto(cfg, args.conjunto, args.etapas.split(",") if args.etapas else None)
    if not nomes:
        print("Nenhuma etapa declarada em [etapas] do alicerce.toml: nada foi verificado.", file=sys.stderr)
        return 2
    resultados: list[ResultadoEtapa] = []
    for nome in nomes:
        comando = (cfg["etapas"].get(nome) or "").strip()
        if not comando:
            resultados.append(ResultadoEtapa(nome, "", False, None, 0.0, "etapa sem comando no alicerce.toml"))
            continue
        resultados.append(_executar(nome, comando, raiz, args.json))
    ok = all(r.ok for r in resultados)
    if ok and args.conjunto in (None, "completo") and not args.etapas:
        digital = impressao_digital(raiz)
        if digital:
            (raiz / DIR_ESTADO).mkdir(parents=True, exist_ok=True)
            (raiz / ARQUIVO_CARIMBO).write_text(json.dumps({
                "impressao": digital, "quando": int(time.time()), "etapas": nomes,
            }, ensure_ascii=False, indent=2), encoding="utf-8")
    if args.json:
        print(json.dumps({"ok": ok, "etapas": [r.__dict__ for r in resultados]}, ensure_ascii=False, indent=2))
    else:
        print("\nVerificação (comandos executados agora):")
        for r in resultados:
            marca = "ok" if r.ok else ("FALHOU" if r.codigo is not None else "NÃO EXECUTADO")
            print(f"  {r.nome}: {marca} ({r.segundos}s){'' if r.ok else ' - ' + (r.cauda or f'código {r.codigo}')}")
        print("Resultado:", "VERDE" if ok else "VERMELHO")
    return 0 if ok else 1


def estado_verificacao(raiz: Path) -> tuple[str, str]:
    """('limpo'|'valida'|'vencida'|'ausente'|'sem-git', explicação)."""
    if git(raiz, "rev-parse", "--git-dir") is None:
        return "sem-git", "não é um repositório git"
    mudancas = git(raiz, "status", "--porcelain")
    if mudancas is not None and not [l for l in mudancas.splitlines() if DIR_ESTADO.as_posix() not in l]:
        return "limpo", "árvore sem mudanças"
    carimbo = raiz / ARQUIVO_CARIMBO
    if not carimbo.exists():
        return "ausente", "há mudanças e nenhuma verificação completa registrada"
    try:
        dados = json.loads(carimbo.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return "ausente", "carimbo de verificação ilegível"
    if dados.get("impressao") == impressao_digital(raiz):
        return "valida", "a última verificação completa vale para a árvore atual"
    return "vencida", "houve mudanças depois da última verificação completa"


def cmd_estado(args) -> int:
    estado, motivo = estado_verificacao(raiz_projeto())
    if args.json:
        print(json.dumps({"estado": estado, "motivo": motivo}, ensure_ascii=False))
    else:
        print(f"{estado}: {motivo}")
    return 0 if estado in ("limpo", "valida") else 1


# --------------------------------------------------------------------------
# rotear
# --------------------------------------------------------------------------


def rotear(cfg: dict, arquivos: list[str]) -> dict[str, list[str]]:
    """Revisor -> arquivos que o acionaram. Determinístico e auditável."""
    saida: dict[str, list[str]] = {}
    if arquivos:
        for revisor in cfg["revisao"].get("sempre", []):
            saida.setdefault(revisor, []).extend(arquivos)
    for rota in cfg["revisao"].get("rotas", []):
        padroes = rota.get("arquivos", [])
        exceto = rota.get("exceto", [])
        casados = [a for a in arquivos if casa_algum(a, padroes) and not casa_algum(a, exceto)]
        if casados:
            for revisor in rota.get("revisores", []):
                saida.setdefault(revisor, []).extend(casados)
    return {r: sorted(set(a)) for r, a in saida.items()}


def cmd_rotear(args) -> int:
    raiz = raiz_projeto()
    cfg, _ = carregar_config(raiz)
    arquivos = args.arquivos or arquivos_alterados(raiz, args.base)
    resultado = rotear(cfg, arquivos)
    if args.json:
        print(json.dumps({"arquivos": arquivos, "revisores": resultado}, ensure_ascii=False, indent=2))
    else:
        if not arquivos:
            print("Nenhum arquivo alterado.")
        for revisor, lista in resultado.items():
            print(f"{revisor}: {len(lista)} arquivo(s)")
            for a in lista[:10]:
                print(f"  - {a}")
            if len(lista) > 10:
                print(f"  … e mais {len(lista) - 10}")
    return 0


# --------------------------------------------------------------------------
# segredos (fonte única: usada pelo hook e pelo CI)
# --------------------------------------------------------------------------

PADROES_SEGREDO: list[tuple[str, str]] = [
    (r"AKIA[0-9A-Z]{16}", "chave de acesso AWS"),
    (r"\bgh[pousr]_[A-Za-z0-9]{36,}", "token do GitHub"),
    (r"\bgithub_pat_[A-Za-z0-9_]{40,}", "token do GitHub"),
    (r"\bxox[abposr]-[A-Za-z0-9-]{10,}", "token do Slack"),
    (r"\bsk_live_[A-Za-z0-9]{20,}", "chave de produção do Stripe"),
    (r"\bsk-ant-[A-Za-z0-9_-]{20,}", "chave da API da Anthropic"),
    (r"\bsk-(?:proj-)?[A-Za-z0-9]{32,}", "chave de API estilo sk-"),
    (r"\bAIza[0-9A-Za-z_-]{35}", "chave de API do Google"),
    (r"-----BEGIN (?:[A-Z]+ )?PRIVATE KEY-----", "chave privada"),
    (r"(?i)\b(?:secret|password|passwd|senha|token|api[_-]?key)\b\s*[:=]\s*[\"'][^\"'\s]{16,}[\"']",
     "segredo literal atribuído"),
]


def padroes_segredo(cfg: dict) -> list[tuple[re.Pattern, str]]:
    extras = [(p.get("regex", ""), p.get("descricao", "padrão do projeto")) for p in cfg["segredos"].get("padroes", [])]
    saida = []
    for rx, desc in PADROES_SEGREDO + extras:
        try:
            saida.append((re.compile(rx), desc))
        except re.error:
            continue
    return saida


def achar_segredos(texto: str, padroes: list[tuple[re.Pattern, str]]) -> list[tuple[int, str]]:
    achados = []
    for n, linha in enumerate(texto.splitlines(), 1):
        if MARCADOR_ESCAPE in linha:
            continue
        for rx, desc in padroes:
            if rx.search(linha):
                achados.append((n, desc))
                break
    return achados


def linhas_acrescentadas(raiz: Path, base: str | None) -> dict[str, str]:
    ref = "HEAD"
    if base:
        mb = git(raiz, "merge-base", base, "HEAD")
        ref = (mb or base).strip()
    diff = git(raiz, "diff", "-U0", "--no-color", ref) or ""
    por_arquivo: dict[str, list[str]] = {}
    atual = None
    for linha in diff.splitlines():
        if linha.startswith("+++ "):
            atual = linha[6:] if linha.startswith("+++ b/") else None
        elif linha.startswith("+") and not linha.startswith("+++") and atual:
            por_arquivo.setdefault(atual, []).append(linha[1:])
    for nome in (git(raiz, "ls-files", "--others", "--exclude-standard") or "").splitlines():
        try:
            por_arquivo[nome] = (raiz / nome).read_text(encoding="utf-8").splitlines()
        except (OSError, UnicodeDecodeError):
            continue
    return {k: "\n".join(v) for k, v in por_arquivo.items()}


def cmd_segredos(args) -> int:
    raiz = raiz_projeto()
    cfg, _ = carregar_config(raiz)
    padroes = padroes_segredo(cfg)
    ignorar = cfg["segredos"].get("ignorar", [])
    if args.arquivos:
        fontes = {}
        for a in args.arquivos:
            try:
                fontes[a] = (raiz / a).read_text(encoding="utf-8")
            except (OSError, UnicodeDecodeError):
                continue
    else:
        fontes = linhas_acrescentadas(raiz, args.base)
    total = 0
    for arquivo, texto in sorted(fontes.items()):
        if casa_algum(arquivo, ignorar):
            continue
        for linha, desc in achar_segredos(texto, padroes):
            total += 1
            print(f"{arquivo}:{linha}: parece conter {desc}")
    if total:
        print(f"\n{total} possível(is) segredo(s). Use variável de ambiente ou dado fictício; "
              f"falso positivo: marque a linha com '{MARCADOR_ESCAPE}' e explique no PR.", file=sys.stderr)
        return 1
    print("Nenhum segredo encontrado nas linhas analisadas.")
    return 0


# --------------------------------------------------------------------------
# validar-pack
# --------------------------------------------------------------------------

FERRAMENTAS_VALIDAS = {
    "Read", "Write", "Edit", "MultiEdit", "Glob", "Grep", "Bash", "WebFetch", "WebSearch",
    "Agent", "Task", "Skill", "NotebookEdit", "TodoWrite",
}
NOME_VALIDO = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")


def ler_frontmatter(texto: str) -> tuple[dict | None, str]:
    """Frontmatter simples (chave: valor). Exige que comece na linha 1."""
    if not texto.startswith("---\n"):
        return None, texto
    fim = texto.find("\n---", 4)
    if fim == -1:
        return None, texto
    bloco, corpo = texto[4:fim], texto[fim + 4:].lstrip("\n")
    dados: dict = {}
    chave_atual = None
    for linha in bloco.splitlines():
        if not linha.strip() or linha.lstrip().startswith("#"):
            continue
        if linha[0] in " \t" and chave_atual:
            continue  # valor aninhado: não precisamos dele aqui
        if ":" in linha:
            chave, valor = linha.split(":", 1)
            chave_atual = chave.strip()
            valor = valor.strip()
            if len(valor) >= 2 and valor[0] == valor[-1] and valor[0] in "\"'":
                valor = valor[1:-1]
            dados[chave_atual] = valor
    return dados, corpo


@dataclass
class Relatorio:
    erros: list[str] = field(default_factory=list)
    avisos: list[str] = field(default_factory=list)

    def erro(self, msg: str) -> None:
        self.erros.append(msg)

    def aviso(self, msg: str) -> None:
        self.avisos.append(msg)


def _validar_skills(raiz: Path, rel: Relatorio, descricoes: dict[str, str]) -> set[str]:
    nomes = set()
    for skill in sorted((raiz / "skills").glob("*/SKILL.md")):
        pasta = skill.parent.name
        texto = skill.read_text(encoding="utf-8")
        fm, corpo = ler_frontmatter(texto)
        onde = skill.relative_to(raiz).as_posix()
        if fm is None:
            rel.erro(f"{onde}: frontmatter ausente ou fora da linha 1")
            continue
        nome = fm.get("name", "")
        if nome != pasta:
            rel.erro(f"{onde}: name '{nome}' difere da pasta '{pasta}'")
        if not NOME_VALIDO.match(nome or "x_"):
            rel.erro(f"{onde}: name deve ser minúsculas com hífens")
        desc = fm.get("description", "")
        if not desc:
            rel.erro(f"{onde}: description vazia")
        elif len(desc) > 1024:
            rel.erro(f"{onde}: description com {len(desc)} caracteres (máximo 1024)")
        elif not re.search(r"\buse (quando|para|ao|antes|depois|em|periodicamente|na|no)\b", desc.lower()):
            rel.aviso(f"{onde}: description não diz quando usar ('Use quando …')")
        linhas = corpo.count("\n") + 1
        if linhas > 500:
            rel.erro(f"{onde}: corpo com {linhas} linhas (máximo 500; mova detalhes para arquivos de referência)")
        if not texto.strip():
            rel.erro(f"{onde}: arquivo vazio")
        descricoes[onde] = desc
        nomes.add(nome)
    return nomes


def _validar_agentes(raiz: Path, rel: Relatorio, descricoes: dict[str, str]) -> set[str]:
    nomes = set()
    for agente in sorted((raiz / "agents").glob("*.md")):
        texto = agente.read_text(encoding="utf-8")
        fm, corpo = ler_frontmatter(texto)
        onde = agente.relative_to(raiz).as_posix()
        if fm is None:
            rel.erro(f"{onde}: frontmatter ausente ou fora da linha 1")
            continue
        if fm.get("name") != agente.stem:
            rel.erro(f"{onde}: name '{fm.get('name')}' difere do arquivo '{agente.stem}'")
        if not fm.get("description"):
            rel.erro(f"{onde}: description vazia")
        ferramentas = [f.strip() for f in fm.get("tools", "").split(",") if f.strip()]
        if not ferramentas:
            rel.aviso(f"{onde}: sem 'tools' (herda todas as ferramentas; declare o mínimo)")
        for f in ferramentas:
            base = f.split("(")[0]
            if base not in FERRAMENTAS_VALIDAS and not base.startswith("mcp__"):
                rel.erro(f"{onde}: ferramenta desconhecida '{f}'")
        if fm.get("model") and fm["model"] not in {"opus", "sonnet", "haiku", "inherit"}:
            rel.aviso(f"{onde}: model '{fm['model']}' fora de opus|sonnet|haiku|inherit")
        if "## Saída" not in corpo and "## Formato de saída" not in corpo:
            rel.erro(f"{onde}: sem seção '## Saída' (contrato de handoff)")
        descricoes[onde] = fm.get("description", "")
        nomes.add(agente.stem)
    return nomes


def _validar_regras(raiz: Path, rel: Relatorio) -> None:
    for regra in sorted((raiz / "regras").glob("*.md")) if (raiz / "regras").exists() else []:
        texto = regra.read_text(encoding="utf-8")
        onde = regra.relative_to(raiz).as_posix()
        if texto.startswith("---\n"):
            fm, _ = ler_frontmatter(texto)
            if fm is None:
                rel.erro(f"{onde}: frontmatter malformado")
        if "applyTo:" in texto.split("\n---", 2)[0]:
            rel.erro(f"{onde}: 'applyTo' é convenção do Copilot; o Claude Code usa 'paths'")


_LINK_MD = re.compile(r"\[[^\]]*\]\(([^)\s]+)\)")


def _validar_links(raiz: Path, rel: Relatorio) -> None:
    for md in sorted(raiz.rglob("*.md")):
        if any(p in md.parts for p in ("node_modules", ".git")):
            continue
        texto = md.read_text(encoding="utf-8")
        texto_sem_codigo = re.sub(r"```.*?```", "", texto, flags=re.S)
        texto_sem_codigo = re.sub(r"`[^`\n]*`", "", texto_sem_codigo)
        for alvo in _LINK_MD.findall(texto_sem_codigo):
            if re.match(r"^[a-z]+:", alvo) or alvo.startswith("#"):
                continue
            caminho = alvo.split("#", 1)[0]
            if not caminho:
                continue
            if not (md.parent / caminho).resolve().exists():
                rel.erro(f"{md.relative_to(raiz).as_posix()}: link quebrado -> {alvo}")


def _validar_hooks(raiz: Path, rel: Relatorio) -> None:
    arquivo = raiz / "hooks" / "hooks.json"
    if not arquivo.exists():
        return
    try:
        dados = json.loads(arquivo.read_text(encoding="utf-8"))
    except json.JSONDecodeError as erro:
        rel.erro(f"hooks/hooks.json inválido: {erro}")
        return
    for evento, grupos in dados.get("hooks", {}).items():
        for grupo in grupos:
            for h in grupo.get("hooks", []):
                for alvo in re.findall(r"\$\{CLAUDE_PLUGIN_ROOT\}/([^\"'\s]+)", h.get("command", "")):
                    if not (raiz / alvo).exists():
                        rel.erro(f"hooks/hooks.json ({evento}): script inexistente {alvo}")


def _validar_referencias_cruzadas(raiz: Path, rel: Relatorio, skills: set[str], agentes: set[str],
                                  externos: set[str]) -> None:
    conhecidos = skills | agentes | externos
    for md in sorted(list((raiz / "skills").glob("*/SKILL.md")) + list((raiz / "agents").glob("*.md"))):
        texto = re.sub(r"```.*?```|`[^`\n]*`", "", md.read_text(encoding="utf-8"), flags=re.S)
        for nome in re.findall(r"\[\[([a-z0-9-]+)\]\]", texto):
            if nome not in conhecidos:
                rel.erro(f"{md.relative_to(raiz).as_posix()}: referência [[{nome}]] não existe")


def _validar_sobreposicao(rel: Relatorio, descricoes: dict[str, str]) -> None:
    def palavras(t: str) -> set[str]:
        return {w for w in re.findall(r"[a-záéíóúâêôãõç]{5,}", t.lower())}
    itens = list(descricoes.items())
    for i, (a, da) in enumerate(itens):
        for b, db in itens[i + 1:]:
            pa, pb = palavras(da), palavras(db)
            if pa and pb and len(pa & pb) / min(len(pa), len(pb)) > 0.8:
                rel.aviso(f"descrições muito parecidas (competem no roteamento): {a} × {b}")


def validar_pack(raiz: Path, externos: set[str] | None = None) -> Relatorio:
    rel = Relatorio()
    descricoes: dict[str, str] = {}
    skills = _validar_skills(raiz, rel, descricoes) if (raiz / "skills").exists() else set()
    agentes = _validar_agentes(raiz, rel, descricoes) if (raiz / "agents").exists() else set()
    _validar_regras(raiz, rel)
    _validar_links(raiz, rel)
    _validar_hooks(raiz, rel)
    _validar_referencias_cruzadas(raiz, rel, skills, agentes, externos or set())
    _validar_sobreposicao(rel, descricoes)
    manifesto = raiz / ".claude-plugin" / "plugin.json"
    if manifesto.exists():
        try:
            json.loads(manifesto.read_text(encoding="utf-8"))
        except json.JSONDecodeError as erro:
            rel.erro(f".claude-plugin/plugin.json inválido: {erro}")
    return rel


def _nomes_de(raiz: Path) -> set[str]:
    nomes = {p.parent.name for p in raiz.glob("skills/*/SKILL.md")}
    nomes |= {p.stem for p in raiz.glob("agents/*.md")}
    return nomes


def cmd_validar_pack(args) -> int:
    raiz = Path(args.raiz).resolve()
    externos: set[str] = set()
    for outro in args.com or []:
        externos |= _nomes_de(Path(outro).resolve())
    rel = validar_pack(raiz, externos)
    for a in rel.avisos:
        print(f"aviso: {a}")
    for e in rel.erros:
        print(f"ERRO: {e}")
    print(f"\n{raiz.name}: {len(rel.erros)} erro(s), {len(rel.avisos)} aviso(s)")
    return 1 if rel.erros else 0


# --------------------------------------------------------------------------
# doutor
# --------------------------------------------------------------------------


def cmd_doutor(args) -> int:
    raiz = raiz_projeto()
    cfg, avisos = carregar_config(raiz)
    problemas = list(avisos)
    print(f"Projeto: {raiz}")
    print(f"Python: {sys.version.split()[0]}")
    if git(raiz, "rev-parse", "--git-dir") is None:
        problemas.append("não é um repositório git (estado, roteamento e segredos dependem de git)")
    else:
        b = branch_atual(raiz)
        print(f"Branch: {b or '(destacada)'}")
        # No CI a branch protegida é o alvo normal (push na principal); o aviso é para quem edita.
        if b in cfg["projeto"]["branches_protegidas"] and not os.environ.get("CI"):
            problemas.append(f"você está na branch protegida '{b}': crie uma branch de trabalho")
    if not cfg["etapas"]:
        problemas.append("[etapas] vazio: o gate não verifica nada")
    for nome, comando in cfg["etapas"].items():
        try:
            primeiro = shlex.split(comando)[0] if comando.strip() else ""
        except ValueError:
            primeiro = comando.split()[0] if comando.split() else ""
        if primeiro and "=" not in primeiro and shutil.which(primeiro) is None and not (raiz / primeiro).exists():
            problemas.append(f"etapa '{nome}': comando '{primeiro}' não encontrado no PATH")
    for conjunto in ("rapido", "completo"):
        for nome in cfg["portao"].get(conjunto, []):
            if nome not in cfg["etapas"]:
                problemas.append(f"portao.{conjunto} cita a etapa '{nome}', que não existe em [etapas]")
    if cfg["portao"].get("ao_parar") not in ("desligado", "avisar", "exigir"):
        problemas.append("portao.ao_parar deve ser desligado | avisar | exigir")
    checklist = cfg["revisao"].get("checklist")
    if checklist and not (raiz / checklist).exists():
        problemas.append(f"revisao.checklist aponta para {checklist}, que não existe")
    for p in problemas:
        print(f"  ✗ {p}")
    if not problemas:
        print("  ✓ tudo certo")
    return 1 if problemas else 0


# --------------------------------------------------------------------------
# instalar / atualizar (com lock: arquivo editado pela pessoa nunca é tocado)
# --------------------------------------------------------------------------

RAIZ_PACK = Path(__file__).resolve().parents[1]


def _hash(caminho: Path) -> str:
    return hashlib.sha256(caminho.read_bytes()).hexdigest()


MARCADOR_SHA = b"__ALICERCE_SHA__"


def sha_do_pack(informado: str | None = None) -> str | None:
    """SHA de 40 caracteres do commit do pack: o informado, ou o HEAD do clone do pack."""
    sha = informado or git(RAIZ_PACK, "rev-parse", "HEAD")
    sha = (sha or "").strip()
    return sha if re.fullmatch(r"[0-9a-f]{40}", sha) else None


def _conteudo(origem: Path, sha: str | None) -> bytes:
    """Conteúdo a instalar: modelos que citam o alicerce recebem o SHA (tags podem ser movidas)."""
    dados = origem.read_bytes()
    if sha and MARCADOR_SHA in dados:
        dados = dados.replace(MARCADOR_SHA, sha.encode())
    return dados


def plano_de_instalacao(perfil: str, github: bool) -> list[tuple[Path, str]]:
    """(origem no pack, destino relativo no projeto)."""
    itens: list[tuple[Path, str]] = []
    for regra in sorted((RAIZ_PACK / "regras").glob("*.md")):
        itens.append((regra, f".claude/rules/alicerce-{regra.name}"))
    for ref in sorted((RAIZ_PACK / "referencias").glob("*.md")):
        itens.append((ref, f".alicerce/referencias/{ref.name}"))
    itens.append((Path(__file__).resolve(), ".alicerce/alicerce.py"))
    dir_perfil = RAIZ_PACK / "perfis" / perfil
    itens.append((dir_perfil / "alicerce.toml", "alicerce.toml"))
    itens.append((dir_perfil / "revisao.md", ".alicerce/revisao.md"))
    modelos = RAIZ_PACK / "modelos"
    fixos = {
        "projeto/CLAUDE.md": "CLAUDE.md",
        "projeto/AGENTS.md": "AGENTS.md",
        "projeto/settings.json": ".claude/settings.json",
        "governanca/imposicao.md": "docs/governanca/imposicao.md",
        "governanca/contratos.md": "docs/governanca/contratos.md",
        "git-hooks/pre-commit": ".alicerce/git-hooks/pre-commit",
        "git-hooks/commit-msg": ".alicerce/git-hooks/commit-msg",
    }
    for origem, destino in fixos.items():
        itens.append((modelos / origem, destino))
    for doc in sorted((modelos / "docs").glob("*.md")):
        itens.append((doc, f"docs/modelos/{doc.name}"))
    if github:
        for arq in sorted((modelos / "github").rglob("*")):
            if arq.is_file():
                itens.append((arq, ".github/" + arq.relative_to(modelos / "github").as_posix()))
    return [(o, d) for o, d in itens if o.exists()]


def _instalar(destino: Path, itens: list[tuple[Path, str]], atualizar: bool, simular: bool,
              sha: str | None = None) -> int:
    lock_arq = destino / ARQUIVO_LOCK
    lock = json.loads(lock_arq.read_text(encoding="utf-8")) if lock_arq.exists() else {}
    criados, atualizados, preservados, iguais, sem_sha = [], [], [], [], []
    for origem, rel in itens:
        alvo = destino / rel
        conteudo = _conteudo(origem, sha)
        if MARCADOR_SHA in conteudo:
            sem_sha.append(rel)
        novo_hash = hashlib.sha256(conteudo).hexdigest()
        if alvo.exists():
            atual = _hash(alvo)
            if atual == novo_hash:
                iguais.append(rel)
                lock[rel] = novo_hash
                continue
            if not atualizar or lock.get(rel) != atual:
                preservados.append(rel)
                continue
            atualizados.append(rel)
        else:
            criados.append(rel)
        if not simular:
            alvo.parent.mkdir(parents=True, exist_ok=True)
            alvo.write_bytes(conteudo)
            if rel.startswith(".alicerce/git-hooks/") or rel.endswith(".py"):
                alvo.chmod(0o755)
            lock[rel] = novo_hash
    if not simular:
        lock_arq.parent.mkdir(parents=True, exist_ok=True)
        lock_arq.write_text(json.dumps(dict(sorted(lock.items())), indent=2) + "\n", encoding="utf-8")
        gi = destino / ".gitignore"
        linha = ".alicerce/estado/"
        atual = gi.read_text(encoding="utf-8") if gi.exists() else ""
        if linha not in atual.splitlines():
            gi.write_text(atual + ("" if atual.endswith("\n") or not atual else "\n") + linha + "\n", encoding="utf-8")
    prefixo = "(simulação) " if simular else ""
    for titulo, lista in (("criados", criados), ("atualizados", atualizados),
                          ("preservados (editados por você ou já existentes)", preservados)):
        if lista:
            print(f"{prefixo}{titulo}:")
            for r in lista:
                print(f"  - {r}")
    print(f"{prefixo}{len(criados)} criado(s), {len(atualizados)} atualizado(s), "
          f"{len(preservados)} preservado(s), {len(iguais)} sem mudança.")
    if preservados and not atualizar:
        print("Arquivos preservados não foram sobrescritos. Compare com o pack e mescle à mão o que fizer sentido.")
    if sem_sha:
        print("ATENÇÃO: não foi possível descobrir o SHA do pack (rode a partir de um clone git ou use --sha).\n"
              "Substitua __ALICERCE_SHA__ pelo SHA de 40 caracteres do alicerce em:")
        for r in sem_sha:
            print(f"  - {r}")
    return 0


def cmd_instalar(args) -> int:
    perfis = sorted(p.name for p in (RAIZ_PACK / "perfis").iterdir() if p.is_dir()) if (RAIZ_PACK / "perfis").exists() else []
    if args.perfil not in perfis:
        print(f"Perfil '{args.perfil}' não existe. Disponíveis: {', '.join(perfis) or 'nenhum (rode a partir do pack)'}",
              file=sys.stderr)
        return 2
    destino = Path(args.destino).resolve()
    itens = plano_de_instalacao(args.perfil, args.github)
    sha = sha_do_pack(args.sha)
    if args.sha and not sha:
        print("--sha precisa ser um SHA de 40 caracteres hexadecimais.", file=sys.stderr)
        return 2
    codigo = _instalar(destino, itens, atualizar=args.comando == "atualizar", simular=args.simular, sha=sha)
    if not args.simular and args.comando == "instalar":
        print("\nPróximos passos:\n"
              "  1. Revise alicerce.toml (comandos das etapas) e rode: python3 .alicerce/alicerce.py doutor\n"
              "  2. Ative os git hooks: git config core.hooksPath .alicerce/git-hooks\n"
              "  3. Preencha docs/governanca/imposicao.md com as regras do seu projeto\n"
              "  4. Rode o gate: python3 .alicerce/alicerce.py verificar")
    return codigo


# --------------------------------------------------------------------------
# CLI
# --------------------------------------------------------------------------


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="alicerce", description=__doc__.split("\n\n")[0])
    p.add_argument("--versao", action="version", version=VERSAO)
    sub = p.add_subparsers(dest="comando", required=True)

    v = sub.add_parser("verificar", help="roda o gate")
    v.add_argument("--conjunto", choices=["rapido", "completo"], default=None)
    v.add_argument("--etapas", help="lista separada por vírgula")
    v.add_argument("--json", action="store_true")
    v.set_defaults(func=cmd_verificar)

    e = sub.add_parser("estado", help="a última verificação ainda vale?")
    e.add_argument("--json", action="store_true")
    e.set_defaults(func=cmd_estado)

    r = sub.add_parser("rotear", help="revisores para os arquivos alterados")
    r.add_argument("--base", help="ref base (ex.: origin/main)")
    r.add_argument("--arquivos", nargs="*")
    r.add_argument("--json", action="store_true")
    r.set_defaults(func=cmd_rotear)

    s = sub.add_parser("segredos", help="procura segredos no diff")
    s.add_argument("--base")
    s.add_argument("--arquivos", nargs="*")
    s.set_defaults(func=cmd_segredos)

    vp = sub.add_parser("validar-pack", help="confere um pack de skills/agentes")
    vp.add_argument("--raiz", default=".")
    vp.add_argument("--com", nargs="*", help="outros packs cujos nomes podem ser citados")
    vp.set_defaults(func=cmd_validar_pack)

    d = sub.add_parser("doutor", help="confere configuração e ferramentas")
    d.set_defaults(func=cmd_doutor)

    for nome in ("instalar", "atualizar"):
        i = sub.add_parser(nome, help=f"{nome} o alicerce num projeto")
        i.add_argument("--destino", default=".")
        i.add_argument("--perfil", default="generico")
        i.add_argument("--github", action="store_true", help="inclui workflows e modelos do GitHub")
        i.add_argument("--simular", action="store_true")
        i.add_argument("--sha", help="SHA do alicerce a fixar nos workflows (padrão: HEAD do clone do pack)")
        i.set_defaults(func=cmd_instalar)

    args = p.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
