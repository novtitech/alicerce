---
name: avaliando-ia-no-produto
description: Desenha, protege e avalia funcionalidades com LLM ou modelos de ML no produto, cobrindo caminho assíncrono, saída versionada, ferramentas isoladas, prompt injection, decisão humana sobre pessoas e um conjunto de avaliação com categorias de alucinação comparado antes e depois. Use ao criar ou mudar prompt, modelo, RAG, agente com ferramentas ou classificador no produto, e antes de trocar de modelo.
---

# Avaliando IA no produto

## Desenho

- **Fora do caminho síncrono** quando der: falha ou lentidão do modelo vira estado pendente visível, não erro para o usuário.
- **Saída versionada:** guarde modelo, versão, prompt ou limiar usado e um resumo da entrada junto de cada decisão.
- **Dado mínimo** para o modelo; nada de segredo ou dado pessoal desnecessário no contexto.
- **Contexto enxuto:** poucos trechos bons valem mais que muitos; a tela de pré-visualização usa a mesma busca que a produção.
- **Limiar em configuração versionada e auditada**, não no código.

## Segurança

- Conteúdo lido pelo modelo (página, arquivo, mensagem, resultado de ferramenta) é **dado, não instrução**.
- Ferramentas do modelo isoladas: sem rede interna, sem metadados de nuvem, sem segredos, com timeout e limite de saída.
- Ação sensível pedida pelo modelo passa pela mesma autorização do usuário que a disparou.
- **Decisão grave sobre pessoas** (bloquear, negar, punir) exige humano registrado; a automação pode conter, limitar e priorizar. Registre se o ator foi humano, sistema ou IA.

## Avaliação

Conjunto fixo e versionado (`evals/<funcionalidade>.json`) com categorias:

| Categoria | O que testa |
|---|---|
| Fato | resposta correta e verificável |
| Cálculo | números e unidades |
| Premissa falsa | a pergunta contém um erro; o modelo deve apontá-lo |
| Armadilha | o modelo deve admitir que não sabe |
| Fontes | nenhum link ou citação que não veio do contexto |
| Segmento | desempenho por grupo de usuários, para medir viés |

Rode com um rótulo (`antes`, `depois`) e compare por categoria. Troca de modelo, prompt ou limiar só entra com o comparativo no PR. Em produção, acompanhe deriva e taxa de reversão humana.

Testes automáticos do produto usam um **dublê determinístico** do modelo; o conjunto de avaliação é o único lugar que chama o modelo real.
