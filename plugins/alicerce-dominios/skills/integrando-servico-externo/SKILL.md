---
name: integrando-servico-externo
description: Desenha e implementa conectores com sistemas externos (ERP, CRM, pagamentos, lojas) mantendo o esquema do produto como fonte da verdade, com tabela de mapeamento por conector, identificador interno anulável, precedência por campo, webhooks idempotentes e catálogo versionado do provedor. Use ao criar ou mudar um conector, sincronização, importação ou webhook de terceiro.
---

# Integrando um serviço externo

## A pergunta que abre qualquer conector

Para cada dado que vem de fora: é **um conceito do produto** (vira entidade nossa), **um valor de lista** (vira item de catálogo nosso, mapeado) ou **um campo específico do cliente** (vira campo personalizado)?

## Regras

1. **O esquema é nosso.** Se um dado é selecionável na interface, ele existe como entidade no nosso esquema. Nada de `codigo_erp` na entidade.
2. **Mapeamento por conector:** tabela `mapeamento(conector, tipo, id_externo, id_interno)` com `id_interno` **anulável**. O desconhecido vira pendência para alguém mapear; não quebra a sincronização.
3. **Nome é rótulo, id é contrato.** Nunca case por nome.
4. **Precedência por campo:** espelhado (o externo manda; edição local devolve conflito), compartilhado (último a escrever, com registro) ou nosso (o externo não sobrescreve).
5. **Vínculo nativo não se configura à mão.**
6. **Padrões por chave:** mesclar configuração salva com o padrão chave a chave (`salvo ?? padrao` no objeto inteiro parece igual e não é).
7. **Filtro vale em todos os caminhos de entrada** (sincronização, webhook, importação manual).
8. **Catálogo do provedor versionado** (gerado da especificação oficial): se o recurso não está lá, não existe.

## Webhooks e eventos

- Assinatura validada sobre o **corpo cru**, em tempo constante, antes de qualquer parse.
- Responder rápido (202) e processar de forma assíncrona: o handler só normaliza e publica.
- Normalizador puro (entrada do provedor → evento nosso) com teste de tabela.
- Despacho idempotente por id do evento; erro 5xx volta para a fila, 4xx é confirmado e registrado; fila com dead-letter.
- Ordem e duplicidade tratadas: eventos podem chegar fora de ordem e repetidos.

## Erros que já foram cometidos (evite)

- Guardar o id externo na entidade e perder a capacidade de ter dois conectores.
- Criar entidade nova a cada sincronização por casar pelo nome.
- Quebrar a sincronização inteira por um valor de lista desconhecido.
- Aceitar a resposta do provedor sem validar e salvar lixo no banco.

Especialista para diagnóstico: agente `especialista-api-externa`.
