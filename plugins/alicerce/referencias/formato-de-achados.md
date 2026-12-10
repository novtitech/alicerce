# Formato comum de achados

> Contrato de saída de todos os agentes revisores e auditores. Não é um agente: é o que permite à skill `revisando-pr` consolidar resultados de forma mecânica.
>
> A escala de evidência (níveis 1 a 5), o nível exigido e o destino de cada achado são adaptados do pstack (MIT, Copyright (c) 2026 Lauren Tan). Veja `THIRD_PARTY_NOTICES.md` na raiz do pack.

## Severidade

| Severidade | Significado | Ação |
|---|---|---|
| **Crítica** | Vulnerabilidade explorável, perda ou vazamento de dados, quebra de build/CI, contrato público quebrado sem migração | Bloqueia o merge (com a evidência exigida) |
| **Alta** | Bug provável em uso real, falha alcançável por entrada externa, comportamento novo sem teste | Corrigir antes do merge |
| **Média** | Fragilidade, desvio de regra escrita do projeto, documentação desatualizada | Corrigir neste PR ou abrir issue |
| **Baixa** | Melhoria opcional | Só mencionar se o autor pedir |

**Confiança** (0 a 100): quão certo você está de que o problema é real. Só reporte com confiança **≥ 80**. Antes de reportar, tente refutar o achado: leia o código ao redor, os chamadores e os testes.

## Evidência

Esta seção é a fonte única da regra de evidência. Skills e agentes apontam para cá em vez de repeti-la. Um achado convincente não vale nada sem prova, e cada achado declara até onde chegou:

| Nível | Nome | O que é |
|---|---|---|
| 1 | Afirmado | Só o texto do revisor |
| 2 | Apontado | `arquivo:linha` real, ou o fonte da dependência na versão fixada no lockfile |
| 3 | Demonstrado | Caminho de falha passo a passo, da entrada ao efeito, sem lacuna |
| 4 | Executado | Teste ou script que chama o código real e falha mostrando o comportamento errado |
| 5 | Reproduzido no app | Falha observada no app rodando (o app de referência do projeto ou um ambiente de QA) |

**Nível exigido:** Média e Baixa, nível 2. Crítica e Alta, nível 4. Vale o nível 3 quando executar é inviável (precisa de serviço externo, credencial real, hardware), dizendo o motivo.

**Quem executa:** revisores especialistas não editam arquivos. Eles reportam Crítica e Alta no nível 3 e **propõem** o teste de reprodução. O agente `validador-achados` executa, numa worktree temporária. Quem acusa não executa; quem executa não acusa.

**Ausência** (teste, documentação, validação) se prova com a busca que não encontra nada, citando o comando (nível 2). Procure pelo comportamento, não só pelo nome do símbolo.

**Não contam como prova:** "compila", "o typecheck passou", o relatório de outro agente, o horário de um arquivo. Se uma checagem passou fácil demais, desconfie primeiro do método de observação.

### Destino de cada achado depois da validação

| Situação | Destino |
|---|---|
| Refutado, de qualquer severidade | Descartado (contado por revisor no relatório) |
| Nível exigido atingido | Tabela do relatório; Crítica bloqueia o merge |
| Crítica ou Alta não refutada, abaixo do nível exigido | **Não provado**: não decide o veredito sozinho, mas o autor responde a cada um no PR antes do merge |
| Média ou Baixa abaixo do nível 2 | Descartado |

Os dois eixos são independentes: confiança mede a crença do revisor; evidência mede a prova. Uma Crítica com confiança 90 no nível 3 vira "Não provado" até alguém executar.

### Como executar sem mexer na árvore do autor

```bash
raiz=$(git rev-parse --show-toplevel)
wt=$(mktemp -d)/repro
git worktree add --detach "$wt" HEAD          # em PR: git fetch origin pull/<n>/head e use FETCH_HEAD
git -C "$raiz" diff HEAD | git -C "$wt" apply --allow-empty
# copie à mão os arquivos novos não rastreados, se o achado depender deles
# escreva o teste de reprodução em "$wt" e rode com o comando de teste do projeto:
( cd "$wt" && <comando de teste do alicerce.toml, filtrado para o teste novo> )
git -C "$raiz" worktree remove --force "$wt"
```

Cole no achado o comando e as linhas da saída que mostram a falha. Uma reexecução que **não** falha refuta o achado, a menos que você explique por que ela não exercitou o caminho certo.

## Não reporte

- O que o formatador, o linter, o compilador ou o typechecker já pegam.
- Problema pré-existente em linha que o diff não tocou, a não ser que o diff o torne alcançável.
- Preferência de estilo sem regra escrita em `.claude/rules/`, `AGENTS.md` ou `CONTRIBUTING.md`.
- Especulação sem caminho concreto de falha (nível 1).
- "Boas práticas" genéricas sem `arquivo:linha`.

## Saída

```markdown
## <nome do agente>: <escopo revisado>

| # | Severidade | Confiança | Evidência | Local | Achado | Sugestão |
|---|---|---|---|---|---|---|
| 1 | Alta | 90 | 3. Demonstrado | src/pedidos/total.ts:42 | Desconto aplicado duas vezes quando… | Calcular uma vez em… |

**Evidência do #1:** caminho de falha passo a passo (nível 3), ou o comando e a saída que mostram a falha (nível 4–5), ou a regra violada com `arquivo:linha` (nível 2).
**Reprodução proposta do #1:** nome e corpo curto do teste que deve falhar hoje.

**Sem achados em:** <áreas verificadas e limpas>
**Não verificado:** <o que ficou de fora e por quê>
```
