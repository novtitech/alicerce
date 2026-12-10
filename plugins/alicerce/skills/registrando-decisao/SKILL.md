---
name: registrando-decisao
description: Registra uma decisão de arquitetura ou de processo como ADR numerada, com contexto, decisão, alternativas rejeitadas, consequências, custo de reversão e como conferir a conformidade, sem nunca apagar ADRs antigas. Use quando uma decisão estruturante for tomada ou proposta, quando um agente recomendar ADR ou quando uma decisão anterior for substituída.
argument-hint: "<título da decisão>"
---

# Registrando uma decisão (ADR)

1. **Número:** próximo número livre de 4 dígitos em `docs/decisoes/` (`ls docs/decisoes | sort | tail -1`). Números nunca são reaproveitados.
2. **Arquivo:** `docs/decisoes/NNNN-titulo-em-kebab.md`, a partir de `docs/modelos/adr.md`.
3. **Status:** `Proposta` até um mantenedor aprovar no PR; depois `Aceita`.
4. **Substituição:** a antiga ganha o status `Substituída por NNNN` e continua no índice. Nunca apague ADR: a nota do que estava errado é a parte mais útil, porque mostra onde a intuição falhou.
5. **Índice e documentos afetados** atualizados no mesmo commit.

Uma ADR responde: qual problema, o que força a decisão agora, o que decidimos, o que rejeitamos e por quê, o que fica mais fácil ou mais difícil depois, quanto custa voltar atrás e **como conferir** que o código segue a decisão (de preferência um comando). Uma página, no máximo.
