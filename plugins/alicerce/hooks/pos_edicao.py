#!/usr/bin/env python3
"""PostToolUse (Edit|Write|MultiEdit): formata o arquivo e avisa padrões do projeto.

- [formatadores]: extensão -> comando, com {arquivo} substituído. Roda sem shell (o
  comando é quebrado como no shell, mas pipes, ; e $VAR não funcionam). Só arquivos
  dentro do projeto. Nunca bloqueia.
- [[padroes]] com modo "aviso": olha só o texto novo e devolve contexto ao agente.
Cada aviso diz problema, porquê e o que fazer.
"""
from __future__ import annotations

import os
import re
import shlex
import subprocess
import sys
from pathlib import Path

from _comum import caminho_relativo, config, contexto, conteudo_novo, ler_entrada, nucleo, raiz


def formatar(rel: str, cfg: dict, base: Path) -> str | None:
    """Roda o formatador sem shell: o caminho vira um argumento, nunca código."""
    sufixo = Path(rel).suffix
    comando = cfg.get("formatadores", {}).get(sufixo)
    if not comando or not isinstance(comando, str):
        return None
    alvo = base / rel
    if not alvo.is_file() or alvo.is_symlink():
        return None
    try:
        dentro = Path(os.path.realpath(alvo)).is_relative_to(Path(os.path.realpath(base)))
        partes = shlex.split(comando)
    except ValueError:
        return f"o formatador de '{sufixo}' tem aspas desbalanceadas ({comando})."
    if not dentro:
        return None
    if not partes:
        return None
    caminho = str(alvo)
    argv = [p.replace("{arquivo}", caminho) for p in partes]
    try:
        r = subprocess.run(argv, cwd=base, capture_output=True, text=True, timeout=25)
    except (OSError, subprocess.TimeoutExpired):
        return f"o formatador de '{sufixo}' não rodou ({comando}). Rode o gate antes de concluir."
    if r.returncode != 0:
        erro = (r.stderr or r.stdout).strip().splitlines()[-1:] or [""]
        return f"o formatador de '{sufixo}' falhou em {rel}: {erro[0]}"
    return None


def avisos_de_padroes(rel: str, texto: str, cfg: dict) -> list[str]:
    avisos = []
    for padrao in cfg.get("padroes", []):
        if padrao.get("modo", "aviso") != "aviso":
            continue
        if not nucleo.casa_algum(rel, padrao.get("arquivos", ["**"])) or nucleo.casa_algum(rel, padrao.get("exceto", [])):
            continue
        escape = padrao.get("escape", nucleo.MARCADOR_ESCAPE)
        try:
            rx = re.compile(padrao.get("regex", "(?!)"), re.M)
        except re.error:
            continue
        if any(rx.search(l) for l in texto.splitlines() if escape not in l):
            avisos.append(f"[{padrao.get('nome', 'padrão')}] {rel}: {padrao.get('mensagem', '')}")
    return avisos


def main() -> None:
    dados = ler_entrada()
    _, rel = caminho_relativo(dados)
    if not rel:
        sys.exit(0)
    cfg = config(dados)
    mensagens = []
    falha = formatar(rel, cfg, raiz(dados))
    if falha:
        mensagens.append(falha)
    mensagens += avisos_de_padroes(rel, conteudo_novo(dados), cfg)
    if mensagens:
        contexto("PostToolUse", "\n".join(f"⚠️ {m}" for m in mensagens))
    sys.exit(0)


if __name__ == "__main__":
    main()
