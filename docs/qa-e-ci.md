# QA e CI

## Sumário

- [Princípios](#princípios)
- [Pirâmide](#pirâmide)
- [Falhas silenciosas obrigatórias](#falhas-silenciosas-obrigatórias)
- [Gate único](#gate-único)
- [Pipeline de CI](#pipeline-de-ci)
- [Revisão por IA no CI com segurança](#revisão-por-ia-no-ci-com-segurança)
- [Proteção de branch](#proteção-de-branch)
- [Como os agentes participam do QA](#como-os-agentes-participam-do-qa)

## Princípios

- Um teste só cobre um comportamento se **falharia sem a mudança**.
- **Sem evidência não há pronto**: o gate roda e a saída é lida, nesta sessão.
- Integração contra dependências reais em containers efêmeros; serviço exigido ausente no CI **falha**, não pula.
- Instabilidade se investiga; não se esconde com retry.
- Cobertura não é meta; falha silenciosa coberta é.

## Pirâmide

```mermaid
flowchart BT
    U[Unitário<br/>lógica pura, tabela de casos] --> I[Integração<br/>banco e fila reais em container]
    I --> C[Contrato<br/>formatos consumidos por outros]
    C --> CO[Componente]
    CO --> E[E2E<br/>≤ 5 fluxos críticos]
    E --> L[Carga e desempenho<br/>orçamento p50/p99]
```

Cada camada tem a ferramenta declarada no perfil do projeto; o alicerce não impõe framework de teste.

## Falhas silenciosas obrigatórias

Não quebram o build: aparecem como dado errado, vazamento ou dano. Por isso cada uma tem teste quando se aplica (skill `planejando-testes`):

| Falha | Teste |
|---|---|
| Quem não pode, consegue | autorização negativa por papel |
| Tenant B vê dado do A | dois tenants reais, todos os caminhos de entrada |
| Duplicidade | mesma requisição N vezes em paralelo → 1 efeito |
| Dependência externa fora derruba tudo | dublê fora do ar → fluxo principal segue, pendência visível |
| Segredo ou dado pessoal em log | captura o log de um fluxo e procura |
| Trilha editável | o UPDATE na trilha falha |
| Migração sem volta | ida e volta |
| Conta apagada deixa rastro | exclusão remove ou anonimiza o dado novo |

O [exemplo](../exemplos/projeto-python/tests/test_api.py) mostra três delas em código.

## Gate único

```mermaid
flowchart LR
    T[alicerce.toml<br/>etapas] --> F[alicerce.py verificar]
    F --> L[Máquina local<br/>skill verificando-pronto]
    F --> GH[git hook pre-commit<br/>conjunto rápido]
    F --> ST[Hook Stop<br/>carimbo da árvore]
    F --> CI[Ação verificar<br/>no CI]
```

"Duas listas que precisam concordar acabam discordando": o CI roda o mesmo comando que a máquina local, lendo as mesmas etapas. O gate acumula falhas (não para na primeira), relata cada etapa e grava um carimbo com a impressão digital da árvore; o hook de parada compara o carimbo com a árvore atual.

## Pipeline de CI

```mermaid
flowchart TB
    PR[Pull request] --> Q[qualidade.yml<br/>toolchain + ação verificar + segredos]
    PR --> RG[pr-regras.yml<br/>título + origem da branch]
    PR --> SG[seguranca.yml<br/>dependency review, CodeQL, zizmor]
    PR --> IA[revisao-ia.yml<br/>revisando-pr, só comenta]
    Q -->|verde| M{Merge<br/>decisão humana}
    RG --> M
    SG --> M
    IA -. comentário .-> M
    M --> B[Build e deploy<br/>só com o gate verde no mesmo commit]
    AG[Agendado semanal] --> SG
    AG --> SC[scorecard.yml]
```

| Workflow | Origem | Exigido |
|---|---|---|
| `qualidade.yml` | modelo do projeto, usa `acoes/verificar` | sim |
| `pr-regras.yml` | chama `reutilizavel-pr-regras.yml` | sim |
| `seguranca.yml` | chama `reutilizavel-seguranca.yml` | sim, exceto o agendado |
| `revisao-ia.yml` | chama `reutilizavel-revisao-ia.yml` | não |
| `scorecard.yml` | modelo do projeto | não |

Advisories novos não travam PRs que não mexem em dependências: o agendamento semanal avisa. Política de licenças e fontes bloqueia sempre.

## Revisão por IA no CI com segurança

```mermaid
flowchart LR
    subgraph sem segredo
      Q[qualidade.yml<br/>executa código do PR]
    end
    subgraph com ANTHROPIC_API_KEY
      R[Revisão por IA<br/>lê diff e gh pr checks<br/>não executa código]
    end
    Q -- resultado dos checks --> R
    R -- 1 comentário --> PR[(PR)]
```

- O job com a chave **não executa código do PR**: allowlist sem build, teste, `git` ou `python`, e **modo de permissão `default`**, sem o qual a allowlist não é lista fechada. Ferramenta, agentes e skills vêm do pack fixado por SHA, fora do workspace; `alicerce.toml` e `.alicerce/` vêm da base. Testes rodam no `qualidade.yml`, sem segredo.
- O agente não alcança segredos: ambiente dos subprocessos limpo, leitura restrita ao workspace, comentário só com o arquivo do relatório.
- O token é o do job (`github_token`), sem escrita no código.
- Só PRs de branches do próprio repositório; forks não recebem segredos.
- Assistente `@claude` só para OWNER, MEMBER ou COLLABORATOR, sobre a branch padrão, e só comenta.
- `concurrency` por PR e `--max-turns` limitam o custo.
- Sem a chave, os jobs terminam sem fazer nada.
- Agentes e skills vêm de um SHA do alicerce (tags podem ser movidas).
- Cada garantia tem mecanismo e teste: ver [ADR 0005](decisoes/0005-ia-no-ci-sem-segredo-junto-de-codigo.md).

## Proteção de branch

Decisão humana; o alicerce recomenda e a skill `auditando-colaboracao` confere:

- PR obrigatório, inclusive para administradores; sem force push.
- Checks exigidos com os nomes exatos dos jobs (`Gate`, `Título do PR`, `Origem da branch`, `Revisão de dependências`, `CodeQL (...)`, `zizmor`).
- Aprovação de CODEOWNER para `.claude/`, `.github/`, `.alicerce/`, `AGENTS.md`, `CLAUDE.md`, `alicerce.toml`, `docs/governanca/`.

## Como os agentes participam do QA

| Momento | Agente ou skill | Entrega |
|---|---|---|
| Planejamento | `planejando-testes`, `especialista-qa` | matriz comportamento × camada, falhas silenciosas |
| Implementação | `implementador` | teste primeiro, visto falhando |
| Bug | `reproduzindo-bug` | teste de regressão falhando antes da correção |
| Revisão | `engenheiro-testes` | lacunas com nota e tipo de teste |
| Validação | `validador-achados` | reprodução executada em worktree |
| Instabilidade | `investigando-teste-instavel` | causa e taxa 0/N depois |
| Fluxos críticos | `escrevendo-teste-e2e` | e2e isolado com provedores falsos |
| Recorrência | `corrigindo-recorrencia` | checagem provada contra o erro real |
| Pronto | `verificando-pronto` + hook Stop | gate verde nesta árvore |
