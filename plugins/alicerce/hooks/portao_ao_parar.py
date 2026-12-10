#!/usr/bin/env python3
"""Stop: não deixa a sessão terminar com mudanças que o gate não viu.

[portao].ao_parar no alicerce.toml:
  desligado - não faz nada
  avisar    - mostra um aviso à pessoa (padrão)
  exigir    - devolve ao agente: rode o gate (uma vez; stop_hook_active evita laço)
"""
from __future__ import annotations

import json
import sys

from _comum import ler_entrada, nucleo, raiz


def main() -> None:
    dados = ler_entrada()
    if dados.get("stop_hook_active"):
        sys.exit(0)
    base = raiz(dados)
    cfg, _ = nucleo.carregar_config(base)
    modo = cfg["portao"].get("ao_parar", "avisar")
    if modo == "desligado" or not cfg["etapas"]:
        sys.exit(0)
    estado, motivo = nucleo.estado_verificacao(base)
    if estado not in ("vencida", "ausente"):
        sys.exit(0)
    comando = "python3 .alicerce/alicerce.py verificar"
    if modo == "exigir":
        print(json.dumps({"decision": "block", "reason": (
            f"alicerce: {motivo}. Rode `{comando}` (skill verificando-pronto), corrija o que falhar e relate "
            "o resultado real. Se a tarefa ainda não terminou, diga o que falta em vez de declarar pronto.")},
            ensure_ascii=False))
    else:
        print(json.dumps({"systemMessage": f"alicerce: {motivo}. Rode `{comando}` antes de considerar pronto."},
                         ensure_ascii=False))
    sys.exit(0)


if __name__ == "__main__":
    main()
