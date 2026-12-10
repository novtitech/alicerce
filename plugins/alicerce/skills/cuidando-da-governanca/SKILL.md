---
name: cuidando-da-governanca
description: Checa a saúde da governança de agentes do projeto (frontmatter, nomes, links, regras de caminho sem alvo, descrições sobrepostas, hooks, tabela de imposição, mecanismos prometidos que nada aciona e memória de agentes) com scripts e corrige o que for texto. Use periodicamente, depois de mudar .claude/ ou AGENTS.md, ou quando agentes começam a ignorar regras ou escolher a skill errada.
argument-hint: "[caminho; vazio = .claude]"
---

# Cuidando da governança

Comece pelo mecânico, termine pelo julgamento. Quem faz a parte de julgamento é o agente `curador-conhecimento`.

## 1. Validação mecânica

```bash
python3 .alicerce/alicerce.py validar-pack --raiz .claude
python3 .alicerce/alicerce.py doutor
```

## 2. Checagens com script

```bash
# regras com paths: que não casam com nenhum arquivo
for f in .claude/rules/*.md; do
  awk '/^paths:/{p=1;next} p&&/^ *- /{gsub(/^ *- *["'\'']?|["'\'']?$/,"");print} p&&!/^ *- /{p=0}' "$f" |
  while read -r g; do [ -z "$(git ls-files -- ":(glob)$g" | head -1)" ] && echo "$f: '$g' não casa com nada"; done
done
# skills citadas em texto que não existem
rg -o --no-filename 'skill `[a-z0-9-]+`' .claude AGENTS.md CLAUDE.md | sort -u
# arquivos citados que não existem
rg -o --no-filename '`(\.?[a-zA-Z0-9_/-]+\.(md|toml|json|yml|py|sh))`' .claude AGENTS.md | tr -d '`' | sort -u |
  while read -r p; do [ -e "$p" ] || echo "citado e inexistente: $p"; done
```

## 3. Julgamento (delegue ao `curador-conhecimento`)

- Afirmações de `CLAUDE.md`, `AGENTS.md` e regras conferidas no código.
- Linhas da `docs/governanca/imposicao.md` cujo mecanismo não existe ou não roda.
- **Mecanismo prometido que nada aciona** (tabela, campo, flag descrita como garantia que nenhum código chama).
- Afirmações "entregue" ou "implementado" sem verificação.
- Arquivos sempre carregados (`AGENTS.md`, regras sem `paths:`) inchados com estado datado ou histórico.

## Saída

```markdown
| Item | Problema | Gravidade | Correção | O que conferir antes de corrigir |
|---|---|---|---|---|
```
