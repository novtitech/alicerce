---
name: conferindo-fidelidade-visual
description: Confere a fidelidade de uma tela implementada ao design aprovado, em web, mobile ou desktop, com capturas automatizadas em dois temas e dois tamanhos, comparação lado a lado e por sobreposição, lista das medidas que mais erram e bloqueio mecânico de valores fora dos tokens. Use depois de implementar ou alterar uma tela com design de referência, e quando a pessoa diz que a tela não está igual ao design. Não use para desenhar a tela (use o agente designer-produto) nem para auditar acessibilidade (use revisando-acessibilidade).
argument-hint: "<tela ou fluxo>"
---

# Conferindo fidelidade visual

## Fonte da verdade

Um único lugar com o design aprovado (arquivo de design, HTML de referência ou capturas) e um documento `docs/design/FIDELIDADE.md` com as medidas e a lista das **que mais erram** neste projeto. "Copie as medidas da referência; não reinterprete." O design só muda com aprovação da pessoa responsável.

## Matriz de aceite

2 temas (claro e escuro) × 2 tamanhos que o projeto declara (ex.: desktop e celular; celular pequeno e tablet), mais o maior tamanho de fonte do sistema quando a plataforma permite. Capture na densidade da referência.

## Captura por plataforma

Escolha a ferramenta que o projeto já usa; declare o comando como etapa no `alicerce.toml` (ex.: `visual`), para a comparação rodar igual na máquina e no CI.

| Plataforma | Como capturar | Estados difíceis |
|---|---|---|
| Web | navegador automatizado (Playwright, Cypress, WebDriver) com viewport fixa | respostas de API simuladas |
| Flutter | testes de golden (`matchesGoldenFile`) | dados falsos injetados no widget |
| iOS | testes de snapshot de view, ou captura do simulador por UI test | dependências substituídas por dublês |
| Android | testes de screenshot (Compose ou View) em JVM, ou captura do emulador | idem |
| Desktop | captura da janela por teste de UI do toolkit | idem |
| Multiplataforma | a ferramenta de snapshot do framework; senão, a de cada plataforma alvo | idem |

Regras comuns: fontes e animações fixadas (sem cursor piscando, sem relógio), dados determinísticos, mesma escala da referência, saída numa pasta ignorada pelo git.

## Comparar

1. Referência × implementação **lado a lado** e **sobrepostas a 50 %**, alinhadas no canto superior esquerdo.
2. **Diferença visível é bug.** Meça e corrija na fonte (token, componente), não com ajuste local.
3. Atualize a lista das medidas que mais erram em `FIDELIDADE.md`.
4. Snapshot de referência só é atualizado com o design aprovado; nunca para "fazer o teste passar".

## Imposição mecânica

Declare em `[[padroes]]` do `alicerce.toml`, com modo `bloqueio` e escape justificado:
- classes, estilos e componentes do design antigo que não devem voltar;
- valores fora dos tokens (cor hexadecimal solta, espaçamento ou tamanho de fonte mágico). Exemplos por plataforma na skill `cuidando-do-sistema-de-design`.

## Ordem

Sem design aprovado não há implementação: chame o agente `designer-produto`. Divergência de comportamento entre design e componente é pergunta para a pessoa.

## Saída

Tabela tela × tema × tamanho com "igual" ou a diferença medida, as correções feitas, e os caminhos das capturas.
