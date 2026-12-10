---
name: escrevendo-microcopy
description: Escreve ou revisa os textos de interface (botões, rótulos, mensagens de erro, estados vazios, confirmações, notificações) seguindo um glossário do produto, com a ação no início, o próximo passo explícito e o tom do produto, e mantém o glossário em docs/design/GLOSSARIO.md. Use ao criar ou alterar uma tela, ao revisar textos de um fluxo e quando a mesma coisa aparece com nomes diferentes. Não use para documentação técnica (use o agente revisor-documentacao).
argument-hint: "<tela, fluxo ou lista de textos>"
---

# Escrevendo microcopy

## Glossário primeiro

`docs/design/GLOSSARIO.md` tem uma linha por termo: **termo usado**, termos proibidos, definição curta. Uma coisa tem um nome só em todo o produto. Termo novo entra no glossário antes de entrar na tela. Se o projeto tem internacionalização, o glossário tem uma coluna por idioma e os textos vão para os arquivos de tradução, nunca fixos no código.

## Regras

| Elemento | Regra | Exemplo |
|---|---|---|
| Botão | verbo + objeto; diz o que acontece | "Salvar pedido", não "OK" |
| Destrutivo | nomeia o objeto e a consequência | "Excluir 3 arquivos? Não dá para desfazer." |
| Erro | o que aconteceu + o que fazer; sem culpar; sem código técnico na frente | "Não conseguimos salvar. Verifique a conexão e tente de novo." |
| Vazio | por que está vazio + próximo passo | "Nenhum pedido ainda. Crie o primeiro." |
| Sucesso | passado, curto, sem exclamação | "Pedido enviado" |
| Rótulo | substantivo, sem dois-pontos, sem MAIÚSCULAS | "E-mail" |
| Ajuda | só o que a pessoa não deduz | formato esperado, limite |
| Carregando | o que está acontecendo, se demorar | "Gerando relatório…" |

Gerais: frase curta, voz ativa, sem jargão técnico, sem "por favor" em excesso, números e datas no formato do usuário. Mensagem que aparece para todos não expõe dado interno (id, stack trace, nome de tabela).

## Revisão

Para cada texto: atual → proposto → regra aplicada. Termos fora do glossário são achados. Divergência com o design aprovado é pergunta para a pessoa (agente `designer-produto`), não troca silenciosa.

## Imposição

Termos proibidos que voltam viram `[[padroes]]` sobre os arquivos de texto ou tradução (modo `aviso`).
