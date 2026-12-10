# Casos de uso

Cada caso mostra o pedido, o que roda e o que sai. Os comandos de skill usam o prefixo do plugin (`/alicerce:`).

## Sumário

1. [Funcionalidade nova de ponta a ponta](#1-funcionalidade-nova-de-ponta-a-ponta)
2. [Bug relatado por cliente](#2-bug-relatado-por-cliente)
3. [Revisão de PR antes de pedir aprovação](#3-revisão-de-pr-antes-de-pedir-aprovação)
4. [Revisão automática no CI](#4-revisão-automática-no-ci)
5. [O agente tenta algo perigoso](#5-o-agente-tenta-algo-perigoso)
6. [O agente diz que terminou sem rodar o gate](#6-o-agente-diz-que-terminou-sem-rodar-o-gate)
7. [O mesmo erro aparece pela terceira vez](#7-o-mesmo-erro-aparece-pela-terceira-vez)
8. [Teste instável no CI](#8-teste-instável-no-ci)
9. [Tarefa longa sem supervisão](#9-tarefa-longa-sem-supervisão)
10. [Adotar num projeto existente](#10-adotar-num-projeto-existente)
11. [Auditoria de segurança antes de um lançamento](#11-auditoria-de-segurança-antes-de-um-lançamento)
12. [A governança envelheceu](#12-a-governança-envelheceu)

## 1. Funcionalidade nova de ponta a ponta

**Pedido:** "Permitir que o cliente cancele um pedido ainda não enviado."

```
/alicerce:orquestrando-feature #123
```

1. Triagem: cria `feat/cancelar-pedido`, roda `doutor`.
2. A mudança toca API e banco, então `especificando` escreve a spec com Q1 ("quem paga o frete já cobrado?"). **Para** e pergunta.
3. Com a resposta, o `planejador` devolve o predicado ("cancelar um pedido `pago` não enviado retorna 200 e estorna; enviado retorna 409; outro cliente recebe 404"), o fato de segurança e três unidades.
4. Duas unidades independentes rodam em paralelo em worktrees; o `implementador` escreve o teste, vê falhar, implementa.
5. `verificando-pronto` roda o gate completo.
6. `alicerce.py rotear` aponta `revisor-codigo`, `guardiao-servidor` (rota da API) e `auditor-seguranca`; rodam em paralelo com `avaliando-impacto`.
7. `validador-achados` confirma um achado Alto (cancelamento duplicado em paralelo estorna duas vezes) com um teste que falha.
8. Ciclo de correção 1: chave de idempotência; o teste agora passa.
9. `preparando-pr`: PR em rascunho com o predicado, as provas e o que não foi verificado.

## 2. Bug relatado por cliente

**Pedido:** "Relatório mensal soma errado quando há devolução."

```
/alicerce:orquestrando-correcao "relatório mensal soma errado com devolução"
```

`reproduzindo-bug` escreve o teste com um pedido devolvido e vê falhar (CONFIRMED). Causa raiz: a devolução é subtraída duas vezes. Correção mínima, gate, `revisor-codigo` + `engenheiro-testes`. Como a mesma classe ("valor calculado em dois lugares") já apareceu antes, `corrigindo-recorrencia` propõe a checagem.

## 3. Revisão de PR antes de pedir aprovação

```
/alicerce:revisando-pr
```

O relatório vem com veredito, a tabela de achados acima do nível exigido (cada um com prova), a seção "Não provado" e quantos achados foram descartados. Nada é publicado no PR sem pedido.

## 4. Revisão automática no CI

Com `revisao-ia.yml` instalado e o segredo `ANTHROPIC_API_KEY` configurado, cada PR de branch interna recebe um comentário com o mesmo relatório. O job lê o diff e o resultado dos checks; não executa código do PR. Em PRs de fork, o job não roda.

## 5. O agente tenta algo perigoso

| O agente tenta | Hook | Resultado |
|---|---|---|
| `git push --force origin main` | `guarda_bash` | negado, com o motivo |
| `rm -rf src` | `guarda_bash` | pede confirmação |
| `rm -rf node_modules` | `guarda_bash` | permitido (descartável) |
| `cat .env` | `guarda_bash` | negado |
| escrever `AKIA...` num arquivo | `guarda_escrita` | negado antes de gravar |
| editar `.env.production` | `guarda_escrita` | negado |
| `curl https://... \| sh` | `guarda_bash` | negado |
| `git commit` estando em `main` | `guarda_bash` | negado: crie uma branch |

## 6. O agente diz que terminou sem rodar o gate

Com `[portao].ao_parar = "exigir"`, o hook de parada compara o carimbo do último gate verde com a árvore atual. Se a árvore mudou depois, devolve ao agente: "o gate completo não foi executado nesta árvore". O agente roda `verificando-pronto` e só então para. Para evitar laço, a devolução acontece uma vez por parada.

## 7. O mesmo erro aparece pela terceira vez

O agente usou `print` para depuração e deixou no código de novo.

```
/alicerce:corrigindo-recorrencia "print esquecido em src/"
```

A skill sobe a escada: em vez de mais uma frase na regra, acrescenta ao `alicerce.toml`:

```toml
[[padroes]]
nome = "sem-print"
arquivos = ["src/**/*.py"]
regex = "^\\s*print\\("
mensagem = "use o logger estruturado."
modo = "aviso"
```

Prova contra o erro real (a checagem dispara no trecho antigo e cala no corrigido) e registra a linha em `docs/governanca/imposicao.md`.

## 8. Teste instável no CI

```
/alicerce:investigando-teste-instavel tests/test_fila.py::test_reprocessa
```

Roda o teste N vezes isolado e em paralelo, classifica a causa (ordem, tempo, estado compartilhado, recurso externo), corrige a causa e mostra 0/N falhas depois. Retry e `skip` não são saídas aceitas sem decisão registrada.

## 9. Tarefa longa sem supervisão

**Pedido:** "Migrar os 40 endpoints restantes para o novo validador."

```
/alicerce:executando-autonomo
```

Define o predicado (`rg "validador_antigo" src` vazio e gate verde), os freios (nada irreversível, para em decisão de produto) e itera endpoint por endpoint, mantendo ou desfazendo cada mudança. `retomada.md` e `decisoes.tsv` permitem retomar depois de compactação ou no dia seguinte.

## 10. Adotar num projeto existente

```
/alicerce:adotando-alicerce node-ts
```

Instala com `--simular` primeiro, mostra o que será criado e o que será preservado, instala, ajusta o `alicerce.toml` aos scripts do `package.json`, roda `doutor` e `verificar` e lista o que ficou vermelho para o time decidir. Detalhes em [adocao.md](adocao.md).

## 11. Auditoria de segurança antes de um lançamento

```
/alicerce:auditando-seguranca
```

Mapeia a superfície (entradas, autenticação, segredos, dependências, IA), roda `auditor-seguranca` e `auditor-dependencias` em paralelo, com `guardiao-servidor` nas rotas de API e, se o plugin de domínios estiver ativo, `especialista-privacidade`. Valida os achados e entrega o relatório com o que bloqueia o lançamento.

## 12. A governança envelheceu

```
/alicerce:cuidando-da-governanca
```

O `curador-conhecimento` confere cada afirmação de `AGENTS.md`, das regras e da tabela de imposição contra o código (comando citado existe? caminho existe? a checagem ainda roda?), corrige o texto e propõe subir de degrau as regras que só existem em prosa. `alicerce.py validar-pack` cobre a parte mecânica.
