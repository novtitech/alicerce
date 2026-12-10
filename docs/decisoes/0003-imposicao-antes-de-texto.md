# 0003. Imposição antes de texto

**Status:** aceita

## Contexto

Regras escritas em Markdown eram ignoradas sob pressão de contexto, e ninguém sabia quais ainda valiam.

## Decisão

Toda regra é colocada no degrau mais alto possível da escada: impossível (tipo, permissão, hook que nega) > detectado (lint, teste, padrão, gate) > visível na revisão (agente, checklist) > lembrado (texto). Cada projeto mantém `docs/governanca/imposicao.md` com a regra, o mecanismo e o degrau. Erros recorrentes sobem de degrau (`corrigindo-recorrencia`).

## Alternativas

- Mais texto e mais ênfase: comprovadamente insuficiente.
- Tudo em hooks: caro de manter e sem espaço para julgamento.

## Consequências

- O texto das regras fica curto e explica o porquê; a verificação mora em código.
- O próprio pack é validado (`validar-pack`) e testado.

Deriva do método do pstack (MIT); ver [THIRD_PARTY_NOTICES](../../plugins/alicerce/THIRD_PARTY_NOTICES.md).
