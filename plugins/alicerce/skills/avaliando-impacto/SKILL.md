---
name: avaliando-impacto
description: Avalia o que uma mudança pode quebrar fora do diff, achando o fato de que a segurança da mudança depende e provando-o executando código, em vez de listar chamadores. Use antes de mesclar mudança em contrato público, formato de dados, configuração, esquema de banco, fila, evento, permissão, rota ou dependência, e quando um plano tem uma mudança que parece arriscada.
---

# Avaliando impacto

> Adaptada do `blast-radius` do pstack (MIT, Copyright (c) 2026 Lauren Tan). Veja `THIRD_PARTY_NOTICES.md` do pack.

Listar quem chama não é o trabalho: o grep faz isso em segundos. O trabalho é **achar a quebra que o grep não mostra e provar, executando código, que a mudança é segura.** Um texto de análise convincente não prova nada.

## 1. Leia a mudança

Símbolos adicionados, alterados e removidos, inclusive o que o diff não diz: valor padrão novo, ordem de execução diferente, erro que deixa de acontecer, campo que passa a ser opcional.

## 2. Ache o fato de segurança

Quase toda mudança que parece arriscada é segura por causa de **um fato** ("nenhum consumidor lê o campo removido", "a fila é drenada antes do deploy", "o valor padrão novo é igual ao efetivo antigo"). Escreva esse fato numa frase. Se ele valer, a maior parte dos riscos cai de uma vez. Gaste o tempo aqui, não numa lista longa de talvez.

## 3. Olhe onde o grep para

| Superfície | O que procurar |
|---|---|
| Formatos consumidos por máquina | JSON de saída, eventos, mensagens de fila lidas por consumidor antigo durante o deploy |
| Validação permissiva | campo removido descartado em silêncio por quem valida com "ignorar desconhecidos" |
| Esquema e migrações | DROP/RENAME com dados, todos os bancos suportados, ordem migração × deploy |
| Configuração | variável nova sem valor no ambiente de produção; padrão que mudou |
| Permissões e escopos | escopo renomeado com tokens já emitidos; política de acesso global |
| Roteamento | gateway, proxy, rotas declaradas fora do código |
| Código gerado ou registrado | macros, injeção de dependência, registro por nome, reflexão |
| Fachadas e reexports | o símbolo é exposto com outro nome |
| Dependências | leia o fonte da versão fixada no lockfile, não a documentação da mais nova |
| Execução | concorrência, cancelamento, sistemas operacionais diferentes |
| Texto | telas, mensagens e documentos que citam o que saiu |

## 4. Classifique

Para cada risco: como quebra, `arquivo:linha` real, chance e custo reais. Uma busca que não encontra nada também é resposta: cite o comando. **Nunca invente chamador, campo ou API.**

## 5. Prove o fato

No nível mais alto barato (de preferência 4: teste ou script que exercita o caminho real), numa worktree se a árvore não for sua (receita em `.alicerce/referencias/formato-de-achados.md`).

## Saída

```markdown
## Impacto: <mudança>
**O que muda:** …
**Fato de segurança:** <frase> · nível <n> · <comando e saída> | não provado
| Como quebra | Local | Chance | Custo | Como conferir |
|---|---|---|---|---|
**Descartados:** <riscos considerados e por que caíram>
**Antes de mesclar:** <o teste ou reprodução mais barato que pega o bug real>
```
