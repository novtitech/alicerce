# Compatibilidade com outras ferramentas

O alicerce é feito para o Claude Code, mas metade dele é texto e um script Python, que outras ferramentas também aproveitam.

| Peça | Claude Code | Outras ferramentas |
|---|---|---|
| `AGENTS.md` | lido via `CLAUDE.md` (`@AGENTS.md`) | lido nativamente por Codex, Cursor, Copilot, Gemini CLI e outros |
| Regras (`.claude/rules/`) | carregadas por caminho (`paths:`) | Markdown comum: aponte para elas no `AGENTS.md` |
| `alicerce.py` (gate, rotear, segredos) | via skills e hooks | qualquer terminal ou CI |
| Git hooks | sim | sim (independem do agente) |
| Workflows de CI | sim | sim |
| Agentes e skills | nativos | o texto serve como prompt; sem despacho automático |
| Hooks de proteção | nativos | não (cada ferramenta tem seu mecanismo) |

## Cursor

Crie `.cursor/rules/alicerce.mdc` que referencia as regras:

```markdown
---
description: Regras do projeto
alwaysApply: true
---
Siga AGENTS.md e as regras em .claude/rules/. Antes de dizer que terminou, rode `python3 .alicerce/alicerce.py verificar`.
```

## Codex e outros leitores de AGENTS.md

Já funciona: o `AGENTS.md` instalado diz onde estão as regras e qual é o gate.

## GitHub Copilot

`.github/copilot-instructions.md` com uma linha apontando para o `AGENTS.md`. Para instruções por caminho, o Copilot usa `.github/instructions/*.instructions.md` com `applyTo:`; essa chave **não** vale no Claude Code, onde a chave é `paths:`. Não misture os dois formatos no mesmo arquivo.

## O que se perde fora do Claude Code

A camada de imposição feita por hooks (negar antes de gravar, exigir o gate ao parar). Ela é compensada em parte pelo git hook `pre-commit` e pelo gate no CI, que valem para qualquer ferramenta e para pessoas.
