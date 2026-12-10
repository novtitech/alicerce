---
name: executando-autonomo
description: Executa uma tarefa longa sem supervisão até um predicado verificável, iterando com a menor mudança justificada, registrando decisões num log só por acréscimo e deixando um arquivo de retomada para pausar e continuar entre sessões. Use quando a pessoa pede para trabalhar sozinho por um longo período, deixar rodando, migrar muitos itens, ou retomar uma execução pausada.
disable-model-invocation: true
argument-hint: "<objetivo> | retomar"
---

# Executando de forma autônoma

## 1. Enquadrar (mostre uma vez e siga)

- **Predicado de pronto:** verificável por comando ("gate verde e 0 ocorrências de X em `rg`", "N de N migrados com teste"). "Melhorar X" não é predicado.
- **Escopo quantificado** e **freios** (ver abaixo).
- Arquivos de controle em `.alicerce/estado/autonomo/<assunto>/` (ignorado pelo git): `decisoes.tsv` e `retomada.md`.

## 2. Iterar

Cada iteração: a menor mudança que a evidência justifica → conferir no artefato real → manter ou desfazer. "Pode ajudar" sem evidência é desfeito, não fica de carona. Verifique cada unidade antes da próxima.

O que surge no caminho e serve ao objetivo é seu: corrija e anote. Só suba para a pessoa:
1. ação irreversível;
2. decisão de produto que nenhum experimento resolve;
3. beco sem saída real (depois de mudar de abordagem).

Patamar não é parada: mude a abordagem. **Nunca afrouxe o predicado para declarar vitória.**

Para esperar CI ou processo longo, agende a retomada (`/loop` ou ScheduleWakeup) com intervalo proporcional ao que está esperando; não fique consultando a cada minuto.

### Freios (pare e confirme)

Commit ou push não pedidos, force push, deploy, migração em banco compartilhado, apagar dados, mensagem para fora (e-mail, chat, comentário público), gasto de dinheiro. Os hooks do alicerce bloqueiam parte disso; o resto depende de você.

## 3. Registro de decisões

`decisoes.tsv`, só por acréscimo, colunas: `ts	fase	decisao	porque	evidencia	resultado`. Uma linha por decisão, evidência como ponteiro (comando, arquivo:linha). Erro ganha linha nova, nunca edição. `fase=inicio` a cada execução. No fim, confira o registro contra a realidade.

## 4. Pausar

Só quando pedido ou antes de uma compactação de contexto ("continue" e "vou dormir" não são pausa). Pare numa fronteira segura, sem ação irreversível pela metade, e escreva `retomada.md` com o modelo `docs/modelos/retomada.md`: objetivo e predicado, feito e verificado × feito e não verificado, saída de `git status`, próximo passo, armadilhas.

## 5. Retomar

Leia `retomada.md`, o fim do `decisoes.tsv`, `git log` e o diff. Não refaça o que está verificado. Um "passou" da execução anterior não é prova para aquilo de que o próximo passo depende: reexecute.

## 6. Resposta final

O predicado e seu estado (com o comando); iterações que entraram e as descartadas; o caminho do registro; decisões pendentes, cada uma com o necessário para decidir só pela resposta.
