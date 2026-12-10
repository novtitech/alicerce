"""Utilitários comuns dos hooks do alicerce.

Princípios:
- Falha aberta: entrada ilegível nunca trava o trabalho (o hook sai 0).
- Saída antecipada: cada hook descobre cedo que não se aplica e sai.
- Toda mensagem diz o problema, o porquê e o caminho seguro.
"""
from __future__ import annotations

import json
import os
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


def caminho_relativo(dados: dict) -> tuple[str, str]:
    """(caminho como veio, caminho relativo à raiz com '/')."""
    ti = dados.get("tool_input") or {}
    p = ti.get("file_path") or ti.get("notebook_path") or ti.get("path") or ""
    base = str(raiz(dados))
    rel = os.path.relpath(p, base) if p and os.path.isabs(p) else p
    return p, rel.replace("\\", "/")


def conteudo_novo(dados: dict) -> str:
    """Só o texto que a ferramenta vai escrever (não o arquivo inteiro)."""
    ti = dados.get("tool_input") or {}
    partes = [ti.get("content") or "", ti.get("new_string") or "", ti.get("new_source") or ""]
    for edicao in ti.get("edits") or []:
        if isinstance(edicao, dict):
            partes.append(edicao.get("new_string") or "")
    return "\n".join(p for p in partes if p)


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
