---
name: especificando
description: Escreve e mantém specs vivas sincronizadas com o código, com decisões numeradas, contratos, topologia, critério de aceite demonstrável, perguntas abertas com recomendação e um gate humano antes de codar, além da passada final de conferência entre spec e código. Use quando a mudança atravessa módulos ou serviços, cria contrato compartilhado, vai precisar de mais de um PR, ou quando a pessoa pede uma spec, RFC ou desenho.
argument-hint: "<assunto> | conferir <spec>"
---

# Especificando

Spec e código andam juntos: nenhum lidera o outro.

## Quando criar

Crie spec se a mudança: atravessa módulos ou serviços; cria contrato compartilhado, fila, evento, permissão ou tabela consumida por outro módulo; ou vai precisar de mais de um PR. Não crie para bug isolado, refatoração interna, texto ou ajuste visual. Se os critérios se aplicam e não há spec, **pergunte à pessoa antes de codar**.

## Escrevendo

Use `docs/modelos/spec.md`. Pontos que não podem faltar:
- **Fora de escopo** escrito.
- **Critério de aceite demonstrável** (o que alguém executa para ver funcionando).
- **Decisões `[Dn]`** com motivo e alternativa rejeitada. Comentários no código citam `[Dn]`.
- **Estado atual investigado** (tabela peça | arquivo | hoje) e a raiz do problema, antes de propor.
- **Perguntas abertas `Qn`**, cada uma com as opções, o impacto de cada uma e a sua **recomendação ✅**.
- **Status** em um destes valores: `rascunho`, `aguardando-decisao`, `em-andamento`, `entregue`, `substituida`.

## Gate humano

Com perguntas abertas, o status é `aguardando-decisao` e **ninguém coda**. As respostas da pessoa viram um bloco "Decisões confirmadas (data)" no topo, mapeando `Qn → Dn`.

## Implementando com spec

Leia a spec inteira. Não re-decida o que ela já decidiu. Divergiu durante a implementação? Atualize a spec **na mesma sessão**, com o motivo. Itens do TODO marcados; itens pulados riscados com o motivo (`~~item~~ → motivo`).

## Conferência final (`conferir <spec>`)

```markdown
| Item da spec | ✅ Alinhado / 🟡 Divergente / 🔴 Lacuna | Onde (arquivo:linha) |
|---|---|---|
```
Divergência se corrige (no código ou na spec, com motivo); lacuna se reporta. Divida a spec quando passar de ~400 linhas.
