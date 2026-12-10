# 0004. Achados com nível de evidência e validação

**Status:** aceita

## Contexto

Revisões por IA produziam muitos achados plausíveis e falsos. Filtrar por confiança declarada não ajudava: o revisor confiava em tudo.

## Decisão

- Todo achado declara o nível de evidência (1 afirmado a 5 reproduzido no app).
- Crítica e Alta exigem nível 4; Média e Baixa, nível 2.
- O `validador-achados`, que não é quem acusou, tenta refutar e executa a reprodução numa worktree temporária.
- Crítica/Alta não refutadas abaixo do nível vão para "Não provado", que o autor responde; não são descartadas nem tratadas como confirmadas.

## Alternativas

- Limite de confiança: o número é autodeclarado.
- O próprio revisor executa: quem acusa tende a confirmar a própria tese, e o revisor ficaria com permissão de escrita.

## Consequências

- Revisão mais lenta e mais cara; relatório mais curto e confiável.
- Exige um comando de teste no `alicerce.toml` para chegar ao nível 4.

Deriva do método do pstack (MIT); ver [THIRD_PARTY_NOTICES](../../plugins/alicerce/THIRD_PARTY_NOTICES.md).
