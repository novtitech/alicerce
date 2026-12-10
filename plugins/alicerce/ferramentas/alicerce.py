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
ARQUIVO_SESSAO = DIR_ESTADO / "sessao.json"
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
    cfg = _mesclar(PADRAO, dados)
    _validar_tipos(cfg, PADRAO, "", avisos)
    return cfg, avisos


def _validar_tipos(cfg: dict, padrao: dict, prefixo: str, avisos: list[str]) -> None:
    """Troca pelo padrão (com aviso) todo valor de tipo errado: config errada não desliga guardas."""
    for chave, esperado in padrao.items():
        nome = f"{prefixo}{chave}"
        valor = cfg.get(chave)
        if isinstance(esperado, dict):
            if not isinstance(valor, dict):
                avisos.append(f"{nome} deveria ser uma tabela: usando o padrão")
                cfg[chave] = _mesclar(esperado, {})
                continue
            if esperado:
                _validar_tipos(valor, esperado, nome + ".", avisos)
            elif not all(isinstance(k, str) and isinstance(v, str) for k, v in valor.items()):
                avisos.append(f"{nome}: valores precisam ser texto; entradas inválidas ignoradas")
                cfg[chave] = {k: v for k, v in valor.items() if isinstance(v, str)}
        elif isinstance(esperado, list):
            if not isinstance(valor, list):
                avisos.append(f"{nome} deveria ser uma lista: usando o padrão")
                cfg[chave] = list(esperado)
            elif nome in ("padroes", "segredos.padroes", "revisao.rotas", "guardas.comandos"):
                validos = [v for v in valor if isinstance(v, dict)
                           and all(isinstance(x, str) for k, x in v.items() if k in ("regex", "mensagem", "modo"))]
                if len(validos) != len(valor):
                    avisos.append(f"{nome}: entradas inválidas ignoradas")
                cfg[chave] = validos
            elif not all(isinstance(v, str) for v in valor):
                avisos.append(f"{nome}: itens precisam ser texto; itens inválidos ignorados")
                cfg[chave] = [v for v in valor if isinstance(v, str)]
        elif isinstance(esperado, str) and not isinstance(valor, str):
            avisos.append(f"{nome} deveria ser texto: usando o padrão")
            cfg[chave] = esperado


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
        try:
            rx = re.compile("^" + _glob_para_regex(padrao) + "$")
        except re.error:
            rx = re.compile("^" + re.escape(padrao) + "$")  # classe inválida: casa literalmente
        _CACHE_GLOB[padrao] = rx
    return bool(rx.match(caminho))


def casa_algum(caminho: str, padroes: list[str]) -> bool:
    return any(casa_glob(caminho, p) for p in padroes)


# --------------------------------------------------------------------------
# Git
# --------------------------------------------------------------------------


def git(raiz: Path, *args: str, binario: bool = False) -> str | bytes | None:
    try:
        r = subprocess.run(["git", "-C", str(raiz), "-c", "core.quotePath=false", *args],
                           capture_output=True, timeout=20)
    except (OSError, subprocess.TimeoutExpired):
        return None
    if r.returncode != 0:
        return None
    return r.stdout if binario else r.stdout.decode("utf-8", "replace")


def branch_atual(raiz: Path) -> str:
    saida = git(raiz, "branch", "--show-current")
    return (saida or "").strip()


class ErroDeBase(Exception):
    """A ref base não resolve: quem chama falha em vez de concluir que não há mudanças."""


def resolver_base(raiz: Path, base: str | None) -> str:
    """Commit contra o qual comparar: merge-base com a base, ou HEAD sem base."""
    if not base:
        return "HEAD"
    if base.startswith("-"):
        raise ErroDeBase(f"base inválida: {base!r}")
    sha = git(raiz, "rev-parse", "--verify", "--quiet", f"{base}^{{commit}}")
    if not sha:
        raise ErroDeBase(f"a ref base '{base}' não existe neste clone (faltou git fetch? fetch-depth: 0 no CI?)")
    mb = git(raiz, "merge-base", sha.strip(), "HEAD")
    if not mb:
        raise ErroDeBase(f"sem ancestral comum entre '{base}' e HEAD")
    return mb.strip()


def _nomes_z(saida: str | bytes | None) -> list[str]:
    if isinstance(saida, bytes):
        saida = saida.decode("utf-8", "replace")
    return [n for n in (saida or "").split("\0") if n]


def arquivos_alterados(raiz: Path, base: str | None) -> list[str]:
    """Arquivos alterados em relação à base (merge-base), mais os não rastreados. Levanta ErroDeBase."""
    ref = resolver_base(raiz, base)
    arquivos = set(_nomes_z(git(raiz, "diff", "--name-only", "-z", ref, "--")))
    arquivos.update(_nomes_z(git(raiz, "ls-files", "--others", "--exclude-standard", "-z")))
    return sorted(arquivos)


def _eh_estado(nome: str) -> bool:
    d = DIR_ESTADO.as_posix()
    return nome == d or nome.startswith(d + "/")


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
        if _eh_estado(texto):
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
    carimbar = args.conjunto in (None, "completo") and not args.etapas
    antes = impressao_digital(raiz) if carimbar else None
    resultados: list[ResultadoEtapa] = []
    for nome in nomes:
        comando = (cfg["etapas"].get(nome) or "").strip()
        if not comando:
            resultados.append(ResultadoEtapa(nome, "", False, None, 0.0, "etapa sem comando no alicerce.toml"))
            continue
        resultados.append(_executar(nome, comando, raiz, args.json))
    ok = all(r.ok for r in resultados)
    if ok and carimbar:
        digital = impressao_digital(raiz)
        if digital and digital != antes:
            print("aviso: a árvore mudou durante a verificação; carimbo não gravado (rode de novo).",
                  file=sys.stderr)
        elif digital:
            (raiz / DIR_ESTADO).mkdir(parents=True, exist_ok=True)
            head = (git(raiz, "rev-parse", "HEAD") or "").strip()
            (raiz / ARQUIVO_CARIMBO).write_text(json.dumps({
                "impressao": digital, "head": head, "quando": int(time.time()), "etapas": nomes,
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


def _ler_json(caminho: Path) -> dict | None:
    try:
        dados = json.loads(caminho.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    return dados if isinstance(dados, dict) else None


def registrar_sessao(raiz: Path) -> None:
    """Guarda o HEAD do início da sessão: commit feito nela sem verificação não passa por 'limpo'."""
    head = git(raiz, "rev-parse", "HEAD")
    if head is None:
        return
    try:
        (raiz / DIR_ESTADO).mkdir(parents=True, exist_ok=True)
        (raiz / ARQUIVO_SESSAO).write_text(json.dumps({"head": head.strip(), "quando": int(time.time())}),
                                           encoding="utf-8")
    except OSError:
        pass


def estado_verificacao(raiz: Path) -> tuple[str, str]:
    """('limpo'|'valida'|'vencida'|'ausente'|'sem-git', explicação)."""
    if git(raiz, "rev-parse", "--git-dir") is None:
        return "sem-git", "não é um repositório git"
    carimbo = raiz / ARQUIVO_CARIMBO
    dados = _ler_json(carimbo) if carimbo.exists() else None
    mudancas = git(raiz, "status", "--porcelain", "-z", "--untracked-files=all")
    if mudancas is not None:
        entradas = [e[3:] for e in mudancas.split("\0") if len(e) > 3 and e[2] == " "]
        if not [n for n in entradas if not _eh_estado(n)]:
            sessao = _ler_json(raiz / ARQUIVO_SESSAO) or {}
            head = (git(raiz, "rev-parse", "HEAD") or "").strip()
            inicio = sessao.get("head")
            if isinstance(inicio, str) and inicio and head and inicio != head and (dados or {}).get("head") != head:
                return "vencida", "houve commits nesta sessão sem verificação completa do HEAD atual"
            return "limpo", "árvore sem mudanças"
    if not carimbo.exists():
        return "ausente", "há mudanças e nenhuma verificação completa registrada"
    if dados is None:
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
    try:
        arquivos = args.arquivos if args.arquivos is not None else arquivos_alterados(raiz, args.base)
    except ErroDeBase as erro:
        print(f"erro: {erro}", file=sys.stderr)
        return 2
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
    (r"(?:AKIA|ASIA)[0-9A-Z]{16}", "chave de acesso AWS"),
    (r"\bgh[pousr]_[A-Za-z0-9]{36,}", "token do GitHub"),
    (r"\bgithub_pat_[A-Za-z0-9_]{40,}", "token do GitHub"),
    (r"\bglpat-[A-Za-z0-9_-]{20,}", "token do GitLab"),
    (r"\bnpm_[A-Za-z0-9]{36}\b", "token do npm"),
    (r"\bxox[abposr]-[A-Za-z0-9-]{10,}", "token do Slack"),
    (r"hooks\.slack\.com/services/T[A-Za-z0-9_]+/B[A-Za-z0-9_]+/[A-Za-z0-9_]+", "webhook do Slack"),
    (r"\b[sr]k_live_[A-Za-z0-9]{20,}", "chave de produção do Stripe"),
    (r"\bsk-ant-[A-Za-z0-9_-]{20,}", "chave da API da Anthropic"),
    (r"\bsk-(?:proj-)?[A-Za-z0-9]{32,}", "chave de API estilo sk-"),
    (r"\bAIza[0-9A-Za-z_-]{35}", "chave de API do Google"),
    (r"-----BEGIN [A-Z0-9 ]*PRIVATE KEY(?: BLOCK)?-----", "chave privada"),
    (r"\b[a-z][a-z0-9+.-]{1,15}://[^\s:/@'\"]{1,64}:[^\s@/'\"$%{<]{8,}@[^\s/]", "credencial em URL"),
    # chave com nome de segredo (DB_PASSWORD, "api_key", client_secret...) recebendo valor literal:
    # entre aspas com 16+ caracteres, ou sem aspas com 20+ caracteres e ao menos um dígito.
    (r"(?i)(?<![A-Za-z0-9])[A-Za-z0-9_]*(?:secret|password|passwd|senha|token|api[_-]?key)[A-Za-z0-9_]*[\"']?"
     r"\s*[:=]\s*(?:[\"'](?![$%{<])[^\"'\s]{16,}[\"']|(?![$%{<])(?=[A-Za-z0-9+/=_-]*\d)[A-Za-z0-9+/=_-]{20,}(?![\w.(]))",
     "segredo literal atribuído"),
]

# Escape só em forma de comentário (# // -- /* <!-- ;), para não ser acionado por acaso dentro de um valor.
ESCAPE_SEGREDO = re.compile(r"(?:#|//|--|/\*|<!--|;)\s*" + re.escape(MARCADOR_ESCAPE) + r"\b")
LIMITE_LINHA_EXTRA = 2000  # regex do projeto não roda em linhas gigantes (evita ReDoS)
LIMITE_ARQUIVO = 5 * 1024 * 1024


def padroes_segredo(cfg: dict) -> list[tuple[re.Pattern, str, bool]]:
    """(regex, descrição, é do projeto)."""
    extras = [(p.get("regex"), p.get("descricao") or "padrão do projeto")
              for p in cfg["segredos"].get("padroes", []) if isinstance(p, dict)]
    saida = []
    for i, (rx, desc) in enumerate([(r, d) for r, d in PADROES_SEGREDO] + extras):
        if not isinstance(rx, str) or not rx:
            continue
        try:
            saida.append((re.compile(rx), str(desc), i >= len(PADROES_SEGREDO)))
        except re.error:
            continue
    return saida


def _achar_em_linhas(linhas, padroes) -> list[tuple[int, str]]:
    achados = []
    for n, linha in linhas:
        if ESCAPE_SEGREDO.search(linha):
            continue
        for padrao in padroes:
            rx, desc = padrao[0], padrao[1]
            do_projeto = padrao[2] if len(padrao) > 2 else False
            if rx.search(linha[:LIMITE_LINHA_EXTRA] if do_projeto else linha):
                achados.append((n, desc))
                break
    return achados


def achar_segredos(texto: str, padroes) -> list[tuple[int, str]]:
    return _achar_em_linhas(enumerate(texto.splitlines(), 1), padroes)


def _ler_texto(caminho: Path) -> str | None:
    """Conteúdo como texto (bytes inválidos substituídos); None se não der para ler ou for grande demais."""
    try:
        if caminho.is_symlink() or caminho.stat().st_size > LIMITE_ARQUIVO:
            return None
        return caminho.read_bytes().decode("utf-8", "replace")
    except OSError:
        return None


_HUNK = re.compile(r"^@@ -\d+(?:,(\d+))? \+(\d+)(?:,(\d+))? @@")


def _linhas_novas_do_diff(diff: str) -> list[tuple[int, str]]:
    """Linhas acrescentadas com o número real, contando pelo cabeçalho de cada hunk."""
    saida: list[tuple[int, str]] = []
    resta_velho = resta_novo = 0
    numero = 0
    for linha in diff.split("\n"):
        if resta_velho <= 0 and resta_novo <= 0:
            m = _HUNK.match(linha)
            if m:
                resta_velho = int(m.group(1) or 1)
                numero = int(m.group(2))
                resta_novo = int(m.group(3) or 1)
            continue
        if linha.startswith("\\"):
            continue
        marca, conteudo = linha[:1], linha[1:]
        if marca == "+":
            saida.append((numero, conteudo))
            numero += 1
            resta_novo -= 1
        elif marca == "-":
            resta_velho -= 1
        else:
            numero += 1
            resta_novo -= 1
            resta_velho -= 1
    return saida


def linhas_acrescentadas(raiz: Path, base: str | None) -> dict[str, list[tuple[int, str]]]:
    """Arquivo -> [(linha, texto)] acrescentados desde a base, mais os não rastreados. Levanta ErroDeBase."""
    ref = resolver_base(raiz, base)
    por_arquivo: dict[str, list[tuple[int, str]]] = {}
    for nome in _nomes_z(git(raiz, "diff", "--name-only", "-z", "--diff-filter=ACMRT", ref, "--")):
        diff = git(raiz, "diff", "-U0", "--no-color", "--no-ext-diff", "--text", ref, "--", nome)
        if diff is None:
            continue
        por_arquivo[nome] = _linhas_novas_do_diff(diff)
    for nome in _nomes_z(git(raiz, "ls-files", "--others", "--exclude-standard", "-z")):
        texto = _ler_texto(raiz / nome)
        if texto is not None:
            por_arquivo[nome] = list(enumerate(texto.splitlines(), 1))
    return por_arquivo


def cmd_segredos(args) -> int:
    raiz = raiz_projeto()
    cfg, _ = carregar_config(raiz)
    padroes = padroes_segredo(cfg)
    ignorar = cfg["segredos"].get("ignorar", [])
    if args.arquivos:
        fontes = {}
        for a in args.arquivos:
            texto = _ler_texto(raiz / a)
            if texto is None:
                print(f"aviso: {a} não foi lido (ausente, link ou maior que {LIMITE_ARQUIVO // 1048576} MB)",
                      file=sys.stderr)
                continue
            fontes[a] = list(enumerate(texto.splitlines(), 1))
    else:
        try:
            fontes = linhas_acrescentadas(raiz, args.base)
        except ErroDeBase as erro:
            print(f"erro: {erro}", file=sys.stderr)
            return 2
        if not fontes:
            print("Nada a analisar: nenhuma linha acrescentada" + (f" desde {args.base}." if args.base else
                  " em relação ao HEAD (sem --base, commits já feitos não entram)."))
            return 0
    total = 0
    for arquivo, linhas in sorted(fontes.items()):
        if casa_algum(arquivo, ignorar):
            continue
        for linha, desc in _achar_em_linhas(linhas, padroes):
            total += 1
            print(f"{arquivo}:{linha}: parece conter {desc}")
    if total:
        print(f"\n{total} possível(is) segredo(s). Use variável de ambiente ou dado fictício; "
              f"falso positivo: comente a linha com '# {MARCADOR_ESCAPE}: <motivo>' e explique no PR.",
              file=sys.stderr)
        return 1
    print(f"Nenhum segredo encontrado em {sum(len(v) for v in fontes.values())} linha(s) analisada(s).")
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


def _ler_md(arquivo: Path, raiz: Path, rel: Relatorio) -> str | None:
    """Texto de um arquivo do pack; links simbólicos e bytes inválidos viram erro, não exceção."""
    onde = arquivo.relative_to(raiz).as_posix()
    if arquivo.is_symlink():
        rel.erro(f"{onde}: link simbólico (o pack precisa ser autocontido)")
        return None
    try:
        return arquivo.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        rel.erro(f"{onde}: não é UTF-8")
    except OSError as erro:
        rel.erro(f"{onde}: ilegível ({erro})")
    return None


def _validar_skills(raiz: Path, rel: Relatorio, descricoes: dict[str, str]) -> set[str]:
    nomes = set()
    for skill in sorted((raiz / "skills").glob("*/SKILL.md")):
        pasta = skill.parent.name
        texto = _ler_md(skill, raiz, rel)
        if texto is None:
            continue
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
        texto = _ler_md(agente, raiz, rel)
        if texto is None:
            continue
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
        texto = _ler_md(regra, raiz, rel)
        if texto is None:
            continue
        onde = regra.relative_to(raiz).as_posix()
        if texto.startswith("---\n"):
            fm, _ = ler_frontmatter(texto)
            if fm is None:
                rel.erro(f"{onde}: frontmatter malformado")
        if "applyTo:" in texto.split("\n---", 2)[0]:
            rel.erro(f"{onde}: 'applyTo' é convenção do Copilot; o Claude Code usa 'paths'")


_LINK_MD = re.compile(r"\[[^\]\n]{0,500}\]\(([^)\s]+)\)")


def _limite_dos_links(raiz: Path) -> Path:
    """Links podem apontar para dentro do repositório git que contém o pack (ou do próprio pack)."""
    topo = git(raiz, "rev-parse", "--show-toplevel")
    return Path(topo.strip()).resolve() if topo else raiz.resolve()


def _validar_links(raiz: Path, rel: Relatorio) -> None:
    limite = _limite_dos_links(raiz)
    for md in sorted(raiz.rglob("*.md")):
        if any(p in md.parts for p in ("node_modules", ".git")):
            continue
        texto = _ler_md(md, raiz, rel)
        if texto is None:
            continue
        texto_sem_codigo = re.sub(r"```.*?```", "", texto, flags=re.S)
        texto_sem_codigo = re.sub(r"`[^`\n]*`", "", texto_sem_codigo)
        for alvo in _LINK_MD.findall(texto_sem_codigo):
            if re.match(r"^[a-z]+:", alvo) or alvo.startswith("#"):
                continue
            caminho = alvo.split("#", 1)[0]
            if not caminho:
                continue
            destino = (md.parent / caminho).resolve()
            if destino != limite and limite not in destino.parents:
                rel.erro(f"{md.relative_to(raiz).as_posix()}: link sai do repositório -> {alvo}")
            elif not destino.exists():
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
    if not isinstance(dados, dict) or not isinstance(dados.get("hooks", {}), dict):
        rel.erro("hooks/hooks.json: esperado {\"hooks\": {evento: [grupos]}}")
        return
    for evento, grupos in dados.get("hooks", {}).items():
        if not isinstance(grupos, list) or not all(isinstance(g, dict) and isinstance(g.get("hooks", []), list)
                                                   for g in grupos):
            rel.erro(f"hooks/hooks.json ({evento}): esperado lista de grupos com 'hooks'")
            continue
        for grupo in grupos:
            for h in grupo.get("hooks", []):
                comando = h.get("command", "") if isinstance(h, dict) else ""
                for alvo in re.findall(r"\$\{CLAUDE_PLUGIN_ROOT\}/([^\"'\s]+)", comando if isinstance(comando, str) else ""):
                    if not (raiz / alvo).exists():
                        rel.erro(f"hooks/hooks.json ({evento}): script inexistente {alvo}")


def _validar_referencias_cruzadas(raiz: Path, rel: Relatorio, skills: set[str], agentes: set[str],
                                  externos: set[str]) -> None:
    conhecidos = skills | agentes | externos
    for md in sorted(list((raiz / "skills").glob("*/SKILL.md")) + list((raiz / "agents").glob("*.md"))):
        bruto = _ler_md(md, raiz, rel)
        if bruto is None:
            continue
        texto = re.sub(r"```.*?```|`[^`\n]*`", "", bruto, flags=re.S)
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


def _caminho_seguro(destino: Path, rel: str) -> bool:
    """O alvo fica dentro do destino e nenhum componente (nem ele) é link simbólico."""
    atual = destino
    for parte in Path(rel).parts:
        if parte in ("..", "") or Path(parte).is_absolute():
            return False
        atual = atual / parte
        if atual.is_symlink():
            return False
    return True


def _gravar(alvo: Path, conteudo: bytes, modo: int | None = None) -> None:
    """Grava num temporário ao lado e troca: nunca escreve através de um link."""
    alvo.parent.mkdir(parents=True, exist_ok=True)
    tmp = alvo.with_name(f".{alvo.name}.alicerce-tmp")
    # Só o dono: o git versiona apenas o bit de execução, e quem clona recebe as permissões do próprio umask.
    fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC | getattr(os, "O_NOFOLLOW", 0), 0o600)
    with os.fdopen(fd, "wb") as f:
        f.write(conteudo)
    if modo is not None:
        os.chmod(tmp, modo)
    os.replace(tmp, alvo)


def _instalar(destino: Path, itens: list[tuple[Path, str]], atualizar: bool, simular: bool,
              sha: str | None = None) -> int:
    lock_arq = destino / ARQUIVO_LOCK
    try:
        lock = json.loads(lock_arq.read_text(encoding="utf-8")) if lock_arq.exists() else {}
        if not isinstance(lock, dict):
            raise ValueError("não é um objeto")
    except (ValueError, OSError) as erro:
        print(f"{ARQUIVO_LOCK} ilegível ({erro}). Apague-o para reinstalar do zero.", file=sys.stderr)
        return 2
    criados, atualizados, preservados, iguais, sem_sha, recusados = [], [], [], [], [], []
    for origem, rel in itens:
        alvo = destino / rel
        if not _caminho_seguro(destino, rel):
            recusados.append(rel)
            continue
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
            executavel = rel.startswith(".alicerce/git-hooks/") or rel.endswith(".py")
            _gravar(alvo, conteudo, 0o700 if executavel else None)
            lock[rel] = novo_hash
    if not simular:
        if _caminho_seguro(destino, ARQUIVO_LOCK.as_posix()):
            _gravar(lock_arq, (json.dumps(dict(sorted(lock.items())), indent=2) + "\n").encode())
        else:
            recusados.append(ARQUIVO_LOCK.as_posix())
        gi = destino / ".gitignore"
        linha = ".alicerce/estado/"
        if _caminho_seguro(destino, ".gitignore"):
            atual = gi.read_text(encoding="utf-8") if gi.exists() else ""
            if linha not in atual.splitlines():
                _gravar(gi, (atual + ("" if atual.endswith("\n") or not atual else "\n") + linha + "\n").encode())
        else:
            recusados.append(".gitignore")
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
    if recusados:
        print("RECUSADOS (o caminho passa por um link simbólico): confira se é intencional e instale à mão:")
        for r in recusados:
            print(f"  - {r}")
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
