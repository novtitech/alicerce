---
paths:
  - "**/*.{ts,tsx,js,jsx,mjs,py,go,rs,java,kt,rb,php,cs,ex,exs,scala,swift,dart}"
---

# O servidor impõe as regras

O cliente é não confiável: qualquer requisição pode ser forjada pulando a interface.

1. Validação de entrada no servidor é obrigatória; a do cliente é cosmética.
2. O cliente envia intenção (`produtoId`, `quantidade`, `% de desconto pedido`), nunca o resultado (`preco`, `total`, `aprovado`). O servidor recalcula.
3. Esconder ou desabilitar botão é UX; a ação tem autorização no servidor.
4. Políticas (janela de edição, status editável, alçada, limite do plano) devolvem 4xx no servidor.
5. A resposta não leva segredo nem campo fora do escopo de quem pediu.
6. Toda função chamável pelo cliente é API, inclusive server actions, RPC e mutations.
7. Regra compartilhada vira função pura executada pelo servidor sobre dados do banco; o cliente pode espelhá-la para UX.

Ordem de implementação: servidor (validação, autorização, regra, testes) → contrato → espelho na interface. PR que cria regra nova só no cliente é recusado.
