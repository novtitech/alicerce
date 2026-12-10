---
name: conferindo-fidelidade-visual
description: Confere a fidelidade de uma tela implementada ao design aprovado com capturas automatizadas em dois temas e duas larguras, comparação lado a lado e por sobreposição, lista das medidas que mais erram e bloqueio mecânico de valores fora dos tokens. Use depois de implementar ou alterar uma tela com design de referência, e quando a pessoa diz que a tela não está igual ao design.
---

# Conferindo fidelidade visual

## Fonte da verdade

Um único lugar com o design aprovado (arquivo de design, HTML de referência ou capturas) e um documento `docs/design/FIDELIDADE.md` com as medidas e a lista das **que mais erram** neste projeto. "Copie as medidas da referência; não reinterprete." O design só muda com aprovação da pessoa responsável.

## Matriz de aceite

2 temas (claro e escuro) × 2 larguras (a de desktop e a de celular que o projeto declara), captura em escala 2.

## Ferramenta

1. **Capturar** com um navegador automatizado (ex.: Playwright), com passos declarados (clicar, esperar) e respostas de API simuladas para estados difíceis (vazio, erro).
2. **Comparar** referência × implementação lado a lado e sobrepostas a 50 %, alinhadas no canto superior esquerdo. Saída numa pasta ignorada pelo git.
3. **Diferença visível é bug.**

## Imposição mecânica

Declare em `[[padroes]]` do `alicerce.toml`, com modo `bloqueio` e escape justificado:
- classes e valores do design antigo que não devem voltar;
- valores arbitrários fora dos tokens (cor hexadecimal solta, espaçamento mágico).

## Ordem

Sem design aprovado não há implementação: chame o agente `designer-produto`. Divergência de comportamento entre design e componente é pergunta para a pessoa.
