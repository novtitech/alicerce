#!/usr/bin/env python3
"""PreToolUse (Edit|Write|MultiEdit|NotebookEdit): barra ANTES de gravar.

- Caminhos protegidos ([guardas].caminhos_protegidos e a tabela de segredos): .env,
  chaves, credenciais. Symlink é resolvido: um link para .env também é barrado.
- Arquivos de governança (alicerce.toml, .alicerce/, .claude/settings*.json): pede
  confirmação, porque mudam os próprios guardas e o gate.
- Segredos no texto novo (mesma tabela do `alicerce.py segredos` usado no CI).
- Padrões do projeto com modo "bloqueio" ([[padroes]] no alicerce.toml).

Bloquear depois de gravar (PostToolUse) deixa o segredo no disco; aqui ele
nunca chega lá. Só o texto novo é analisado, não o arquivo inteiro, para não
repetir avisos sobre código antigo a cada edição.
"""
from __future__ import annotations

import re
import sys

from _comum import alvo_protegido, caminho_relativo, config, conteudo_novo, decidir_pre, ler_entrada, nucleo, raiz


def governanca(tipo: str | None, rel: str) -> None:
    if tipo == "governanca":
        decidir_pre("ask", f"'{rel}' governa os guardas e o gate do projeto. Confirme a mudança.")


def main() -> None:
    dados = ler_entrada()
    original, rel = caminho_relativo(dados)
    if not rel:
        sys.exit(0)
    cfg = config(dados)
    tipo = alvo_protegido(original, cfg, raiz(dados))
    if tipo == "segredo":
        decidir_pre("deny", f"'{rel}' é protegido (segredo ou dado de runtime). Edite o modelo versionado "
                            "(ex.: .env.example) ou peça à pessoa para editar.")
    texto = conteudo_novo(dados)
    if not texto:
        governanca(tipo, rel)
        sys.exit(0)
    if not nucleo.casa_algum(rel, cfg["segredos"].get("ignorar", [])):
        achados = nucleo.achar_segredos(texto, nucleo.padroes_segredo(cfg))
        if achados:
            linha, desc = achados[0]
            decidir_pre("deny", f"o texto novo de '{rel}' parece conter {desc} (linha {linha} do trecho). "
                                f"Use variável de ambiente ou dado fictício. Falso positivo: comente a linha com "
                                f"'# {nucleo.MARCADOR_ESCAPE}: <motivo>' (ou // -- /* <!-- conforme a linguagem).")
    for padrao in cfg.get("padroes", []):
        if padrao.get("modo") != "bloqueio":
            continue
        if not nucleo.casa_algum(rel, padrao.get("arquivos", ["**"])) or nucleo.casa_algum(rel, padrao.get("exceto", [])):
            continue
        escape = padrao.get("escape", nucleo.MARCADOR_ESCAPE)
        try:
            rx = re.compile(padrao.get("regex", "(?!)"), re.M)
        except re.error:
            continue
        for n, linha in enumerate(texto.splitlines(), 1):
            if escape in linha:
                continue
            if rx.search(linha):
                decidir_pre("deny", f"[{padrao.get('nome', 'padrão')}] {padrao.get('mensagem', 'padrão proibido')} "
                                    f"(linha {n} do trecho novo de '{rel}'). Exceção justificada: '{escape}' na linha.")
    governanca(tipo, rel)
    sys.exit(0)


if __name__ == "__main__":
    main()
