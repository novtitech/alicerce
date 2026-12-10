"""Utilitários comuns dos hooks do alicerce.

Princípios:
- Falha aberta: entrada ilegível nunca trava o trabalho (o hook sai 0).
- Saída antecipada: cada hook descobre cedo que não se aplica e sai.
- Toda mensagem diz o problema, o porquê e o caminho seguro.
"""
from __future__ import annotations

import json
import os
import re
import sys
from pathlib import Path

_FERRAMENTAS = Path(__file__).resolve().parents[1] / "ferramentas"
sys.path.insert(0, str(_FERRAMENTAS))

import alicerce as nucleo  # noqa: E402  (precisa do sys.path acima)

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")


def ler_entrada() -> dict:
    try:
        dados = json.load(sys.stdin)
        return dados if isinstance(dados, dict) else {}
    except Exception:  # noqa: BLE001 - falha aberta
        return {}


def raiz(dados: dict) -> Path:
    return Path(os.environ.get("CLAUDE_PROJECT_DIR") or dados.get("cwd") or os.getcwd())


def config(dados: dict) -> dict:
    cfg, _ = nucleo.carregar_config(raiz(dados))
    return cfg


def _texto(valor) -> str:
    return valor if isinstance(valor, str) else ("" if valor is None else str(valor))


def caminho_relativo(dados: dict) -> tuple[str, str]:
    """(caminho como veio, caminho relativo à raiz com '/')."""
    ti = dados.get("tool_input") if isinstance(dados.get("tool_input"), dict) else {}
    p = _texto(ti.get("file_path") or ti.get("notebook_path") or ti.get("path"))
    return p, relativo(p, raiz(dados))


def relativo(caminho: str, base: Path) -> str:
    """Caminho relativo à raiz, normalizado, com '/'. Fora da raiz começa com '..'."""
    if not caminho:
        return ""
    caminho = os.path.expanduser(caminho)
    rel = os.path.relpath(caminho, str(base)) if os.path.isabs(caminho) else os.path.normpath(caminho)
    return rel.replace("\\", "/")


def conteudo_novo(dados: dict) -> str:
    """Só o texto que a ferramenta vai escrever (não o arquivo inteiro)."""
    ti = dados.get("tool_input") if isinstance(dados.get("tool_input"), dict) else {}
    partes = [_texto(ti.get("content")), _texto(ti.get("new_string")), _texto(ti.get("new_source"))]
    edicoes = ti.get("edits")
    for edicao in edicoes if isinstance(edicoes, list) else []:
        if isinstance(edicao, dict):
            partes.append(_texto(edicao.get("new_string")))
    return "\n".join(p for p in partes if p)


# Tabela única de caminhos de segredo (guarda de Bash e guarda de escrita).
SEGREDO_CAMINHO = re.compile(
    r"(^|/)(\.env(\.[\w.-]+)?|id_(rsa|ed25519|ecdsa|dsa)[^/]*|"
    r"[^/]*\.(pem|key|p12|pfx|jks|keystore)|credentials[^/]*\.json|serviceAccount[^/]*\.json|"
    r"\.npmrc|\.pypirc|\.netrc|\.git-credentials|\.pgpass)$"
    r"|(^|/)\.aws/credentials$|(^|/)\.kube/config$|(^|/)\.docker/config\.json$|(^|/)gh/hosts\.yml$"
    r"|(^|/)\.ssh/(?!known_hosts$)[^/]+$|^/proc/[^/]+/environ$"
)
MODELO = re.compile(r"\.(example|sample|template|dist|pub)$")
# Arquivos que governam os próprios guardas: o agente pode propor, a pessoa confirma.
GOVERNANCA = ["alicerce.toml", ".alicerce/**", ".claude/settings.json", ".claude/settings.local.json"]


def eh_segredo(caminho: str) -> bool:
    return bool(SEGREDO_CAMINHO.search(caminho)) and not MODELO.search(caminho)


def alvo_protegido(caminho: str, cfg: dict, base: Path) -> str | None:
    """'segredo', 'governanca' ou None para um caminho que vai ser escrito ou lido."""
    if not caminho:
        return None
    candidatos = {caminho, relativo(caminho, base)}
    try:
        real = os.path.realpath(os.path.join(str(base), os.path.expanduser(caminho)))
        candidatos.add(relativo(real, base))
        candidatos.add(real)
    except (OSError, ValueError):
        pass
    g = cfg["guardas"]
    for c in candidatos:
        if eh_segredo(c):
            return "segredo"
        if nucleo.casa_algum(c, g["caminhos_protegidos"]) and not nucleo.casa_algum(c, g["excecoes_protegidas"]) \
                and not MODELO.search(c):
            return "segredo"
    for c in candidatos:
        if nucleo.casa_algum(c, GOVERNANCA):
            return "governanca"
    return None


def decidir_pre(decisao: str, motivo: str) -> None:
    """PreToolUse: 'deny' ou 'ask', com o motivo que volta ao agente."""
    print(json.dumps({"hookSpecificOutput": {
        "hookEventName": "PreToolUse",
        "permissionDecision": decisao,
        "permissionDecisionReason": f"alicerce: {motivo}",
    }}, ensure_ascii=False))
    sys.exit(0)


def contexto(evento: str, texto: str) -> None:
    print(json.dumps({"hookSpecificOutput": {
        "hookEventName": evento, "additionalContext": texto,
    }}, ensure_ascii=False))
    sys.exit(0)
