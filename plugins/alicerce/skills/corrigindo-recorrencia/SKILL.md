---
name: corrigindo-recorrencia
description: Transforma um erro que se repete numa checagem que falha sozinha (arquitetura, tipo, lint, gate ou teste), provando que a checagem pega o erro real, atualizando a tabela de imposição e enxugando o texto que ela substitui. Use quando o mesmo erro aparece pela segunda vez, quando uma correção da pessoa repete uma anterior ou quando revisores acusam o mesmo padrão em PRs diferentes.
disable-model-invocation: true
argument-hint: "<descrição do erro recorrente>"
---

# Corrigindo recorrência

> Adaptada do `correct` e do `no-prose` do pstack (MIT, Copyright (c) 2026 Lauren Tan). Veja `THIRD_PARTY_NOTICES.md` do pack.

Quando um erro se repete, o problema é a falta da checagem, não o texto da regra. Degraus e regras de uso: `.alicerce/referencias/escada-de-imposicao.md`.

## 1. Nomeie a classe e junte as ocorrências

Pelo menos duas ocorrências reais (`git log -S`, `git log --grep`, comentários de revisão, correções da pessoa, achados repetidos de agentes). Com uma só, registre no relatório e pare. Se a checagem já existe e o erro passou, o problema é a checagem (furada ou contornada): conserte-a.

Para colher lições de uma sessão inteira, use a skill `aprendendo-com-a-sessao`; ela encaminha para cá os erros repetidos.

## 2. Escolha o degrau mais alto que funciona

Impossível (arquitetura/tipo) > detectado (lint, teste de contrato, gate, `[[padroes]]` do `alicerce.toml`, hook) > visível na revisão (checklist de agente, rota) > lembrado (texto). Explique por que o degrau acima não serviu. Se o padrão errado já é comum, use catraca (falha só no que a mudança acrescenta).

## 3. Prove que falha

Reintroduza o erro numa worktree e mostre a mensagem da checagem. Mostre que passa na árvore corrigida **com o mesmo comando que o CI roda**. A mensagem diz o conserto ("use X em vez de Y; ver <regra>").

## 4. Atualize e enxugue

- Linha nova ou alterada em `docs/governanca/imposicao.md` (Regra | Escrita em | Imposta por).
- Reduza o texto da regra a uma linha que aponta a checagem. Nunca apague regra de segurança ou operacional antes de a checagem existir e passar.
- `AGENTS.md` e `CLAUDE.md` são carregados em toda sessão: lá fica só o que vale sempre.

## 5. Entregue

Um commit por classe; skill `verificando-pronto`; peça aprovação antes de editar regras compartilhadas.

```markdown
| Classe | Ocorrências (evidência) | Degrau escolhido | Por que não um acima | Prova de que falha |
|---|---|---|---|---|
**Registradas sem checagem (1 ocorrência):** …
**Rejeitadas:** …
```
