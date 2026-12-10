# 0002. A stack entra por um único alicerce.toml

**Status:** aceita

## Contexto

Os comandos de verificação apareciam em três lugares (CLAUDE.md, hook, CI) e divergiam. Agentes escritos para uma stack não serviam em outra.

## Decisão

Um arquivo `alicerce.toml` na raiz declara etapas do gate, formatadores, guardas, padrões proibidos e rotas de revisão. Agentes, skills, hooks, git hooks e CI leem dele, via `alicerce.py`. Perfis prontos cobrem stacks comuns. A ferramenta usa só a biblioteca padrão do Python ≥ 3.11 (`tomllib`).

## Alternativas

- YAML ou JSON: TOML tem leitor na biblioteca padrão e aceita comentários.
- Makefile/justfile como contrato: nem todo projeto tem, e não carrega rotas nem padrões.
- Ferramenta em Node ou binário: exigiria instalação; Python 3 já está em quase todo ambiente de CI.

## Consequências

- Etapa citada sem comando falha: o gate não fica verde por omissão.
- Python 3.11+ passa a ser requisito para hooks e gate.
