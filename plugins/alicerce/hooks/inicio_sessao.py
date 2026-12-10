#!/usr/bin/env python3
"""SessionStart: estado real do repositório, contado do disco (não escrito à mão).

Número escrito à mão em documento envelhece em silêncio; este hook conta.
"""
from __future__ import annotations

import sys

from _comum import contexto, ler_entrada, nucleo, raiz


def main() -> None:
    dados = ler_entrada()
    base = raiz(dados)
    cfg, avisos = nucleo.carregar_config(base)
    linhas = []
    if nucleo.git(base, "rev-parse", "--git-dir") is not None:
        if dados.get("source") in (None, "startup", "clear"):
            nucleo.registrar_sessao(base)
        branch = nucleo.branch_atual(base) or "(destacada)"
        mudancas = [l for l in (nucleo.git(base, "status", "--porcelain") or "").splitlines() if l]
        linhas.append(f"Branch: {branch} · {len(mudancas)} arquivo(s) com mudança.")
        if branch in cfg["projeto"]["branches_protegidas"]:
            linhas.append(f"Atenção: '{branch}' é protegida. Antes de editar, crie uma branch de trabalho.")
        estado, motivo = nucleo.estado_verificacao(base)
        if estado in ("vencida", "ausente"):
            linhas.append(f"Gate: {motivo}.")
    claude = base / ".claude"
    regras = len(list(claude.glob("rules/**/*.md"))) if claude.exists() else 0
    linhas.append(f"Governança local: {regras} regra(s) em .claude/rules.")
    if not (base / nucleo.ARQUIVO_CONFIG).exists():
        linhas.append("Sem alicerce.toml: o gate não sabe os comandos do projeto. Use a skill adotando-alicerce.")
    for a in avisos:
        if "não encontrado" not in a:
            linhas.append(f"Aviso: {a}")
    linhas.append("Antes de dizer 'pronto': skill verificando-pronto (sem evidência não há pronto). "
                  "Contratos: docs/governanca/contratos.md · Imposição: docs/governanca/imposicao.md.")
    contexto("SessionStart", "\n".join(linhas))
    sys.exit(0)


if __name__ == "__main__":
    main()
