---
name: investigando-teste-instavel
description: Investiga um teste instável até a causa (sincronização por sleep, estado compartilhado, ordem, relógio, rede, recurso) usando repetição controlada e bisseção, e corrige a causa em vez de adicionar retry ou desligar o teste. Use quando um teste falha às vezes, passa localmente e falha no CI, ou alguém propõe pular, repetir ou marcar um teste como instável.
argument-hint: "<nome do teste>"
---

# Investigando teste instável

Instável não se ignora com retry: se investiga. Teste desligado com comentário é dívida com juros.

## 1. Reproduza a instabilidade

Rode o teste isolado muitas vezes (ex.: `for i in $(seq 50); do <comando do teste> || echo "falhou em $i"; done`), depois junto da suíte, depois em ordem aleatória e em paralelo, se a ferramenta permitir. Anote a taxa de falha e a mensagem de cada falha.

## 2. Ranking de causas (confira nesta ordem)

| Causa | Sinal | Correção |
|---|---|---|
| `sleep` como sincronização | falha mais em máquina lenta ou CI | esperar a condição (evento, poll com prazo), barreira |
| Estado compartilhado | falha só junto de outros testes | banco/diretório/porta por teste; limpar cache global |
| Dependência de ordem | falha com ordem aleatória | cada teste cria o que usa |
| Relógio e mesmo milissegundo | falha perto de virada de segundo/dia/fuso | relógio injetado; ordenação com desempate |
| Rede ou serviço real | falha com timeout | dublê local determinístico |
| Recurso (memória, descritores, porta efêmera) | falha sob paralelismo | limitar paralelismo, liberar recursos |
| Bug real de concorrência no código | falha com mensagem de dado errado | é bug: skill `reproduzindo-bug` |

## 3. Bisseção

Se a falha só aparece junto da suíte, divida a suíte ao meio até achar o teste vizinho que contamina o estado.

## 4. Corrija e prove

Corrija a causa e rode o mesmo laço de repetição: 0 falhas em N execuções, com N e o comando no relato. Se for preciso quarentena enquanto investiga, ela tem issue, dono e prazo, e o teste continua rodando num job que não bloqueia.

## Saída

```markdown
## Teste instável: <nome>
**Taxa antes:** x/N · **Causa:** … (evidência) · **Correção:** … · **Taxa depois:** 0/N (comando)
```
