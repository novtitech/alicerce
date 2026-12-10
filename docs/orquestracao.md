# Orquestração de agentes

## Sumário

- [Modelo](#modelo)
- [Pipeline de funcionalidade](#pipeline-de-funcionalidade)
- [Pipeline de correção](#pipeline-de-correção)
- [Revisão: fan-out, fan-in e validação](#revisão-fan-out-fan-in-e-validação)
- [Execução autônoma](#execução-autônoma)
- [Ciclo de aprendizado](#ciclo-de-aprendizado)
- [Contrato de handoff](#contrato-de-handoff)
- [Escada de modelos e privilégio mínimo](#escada-de-modelos-e-privilégio-mínimo)
- [Pontos de parada humanos](#pontos-de-parada-humanos)

## Modelo

- **A sessão principal orquestra** (executando uma skill de orquestração). Especialistas são subagentes.
- **Subagente não chama subagente.** Sem recursão: o fluxo é sempre visível na sessão principal.
- **Roteamento determinístico:** quem revisa o quê sai de `alicerce.py rotear` (tabela no `alicerce.toml`), não de intuição. A sessão pode acrescentar um revisor justificando, nunca remover um exigido.
- **Paralelo quando independente:** revisores rodam juntos; unidades independentes rodam em worktrees separadas.
- **Contrato de saída comum:** todos os revisores usam o formato de achados, o que permite consolidar de forma mecânica.
- **Não confiar no "passou":** a sessão principal reexecuta a checagem de que o próximo passo depende.

```mermaid
flowchart LR
    O((Sessão principal<br/>skill orquestradora))
    O --> PL[planejador]
    O --> IM1[implementador<br/>worktree A]
    O --> IM2[implementador<br/>worktree B]
    O --> R1[revisor-codigo]
    O --> R2[auditor-seguranca]
    O --> R3[guardiao-arquitetura]
    O --> VA[validador-achados]
    R1 -. achados .-> O
    R2 -. achados .-> O
    R3 -. achados .-> O
    O -- achados deduplicados --> VA
    VA -. vereditos .-> O
```

## Pipeline de funcionalidade

Skill `orquestrando-feature`.

```mermaid
flowchart TD
    A[Pedido / issue] --> B[Triagem<br/>branch de trabalho, doutor]
    B --> C{Atravessa módulos,<br/>contrato, >1 PR?}
    C -- sim --> D[especificando]
    D --> E{Perguntas abertas?}
    E -- sim --> H[/Gate humano:<br/>pessoa decide Qn/]
    H --> F
    E -- não --> F
    C -- não --> F[planejador<br/>predicado, fato de segurança, unidades]
    F --> G{API pública ou<br/>convenção muda?}
    G -- sim, sem ADR --> ADR[registrando-decisao]
    ADR --> U
    G -- não --> U[Unidades<br/>implementador, teste primeiro]
    U -->|independentes| UP[em paralelo, worktrees]
    U -->|dependentes| US[em sequência]
    UP --> V[verificando-pronto]
    US --> V
    V --> R[avaliando-impacto ‖ revisores por rota]
    R --> VA[validador-achados]
    VA --> X{Achados confirmados?}
    X -- sim, ciclo ≤ 2 --> CO[Correção + gate] --> R
    X -- sim, ciclo > 2 --> HP[/Pessoa decide o que resta/]
    X -- não --> PR[preparando-pr<br/>rascunho com evidência]
```

O limite de dois ciclos de correção evita laço infinito. Depois dele, o que resta vai para a pessoa com uma recomendação por item.

## Pipeline de correção

Skill `orquestrando-correcao`.

```mermaid
flowchart LR
    S[Sintoma] --> RB[reproduzindo-bug<br/>teste falhando]
    RB -->|UNCONFIRMED / SKIPPED| P[/Devolve à pessoa<br/>o que falta/]
    RB -->|CONFIRMED| CR[Causa raiz<br/>em uma frase]
    CR --> FX[Correção mínima<br/>+ padrão, não só a instância]
    FX --> VP[verificando-pronto]
    VP --> RV[revisor-codigo ‖ engenheiro-testes ‖ rota]
    RV --> REC{2+ ocorrências<br/>da classe?}
    REC -- sim --> CRR[corrigindo-recorrencia<br/>vira checagem]
    REC -- não --> PR[preparando-pr]
    CRR --> PR
```

## Revisão: fan-out, fan-in e validação

Skill `revisando-pr`, a mesma localmente e no CI.

```mermaid
sequenceDiagram
    participant O as Orquestrador
    participant T as alicerce.py rotear
    participant R as Revisores (paralelo)
    participant I as avaliando-impacto
    participant V as validador-achados
    O->>T: arquivos do diff
    T-->>O: revisor → arquivos
    par
      O->>R: escopo + formato de achados
      O->>I: contrato consumido fora do diff
    end
    R-->>O: achados (Crítica/Alta no nível 3 + repro proposta)
    I-->>O: fato de segurança + riscos
    O->>O: deduplica por causa
    O->>V: Crítica, Alta, Média
    V->>V: worktree temporária, executa repro
    V-->>O: Confirmado / Plausível / Refutado + nível
    O->>O: relatório: veredito, provas, não provado, descartados
```

Destino de cada achado depois da validação:

| Situação | Destino |
|---|---|
| Refutado | descartado (contado no relatório) |
| Nível exigido atingido | tabela do relatório; Crítica bloqueia |
| Crítica/Alta não refutada, abaixo do nível | "Não provado": o autor responde antes do merge |
| Média/Baixa abaixo do nível 2 | descartado |

## Execução autônoma

Skill `executando-autonomo`: predicado verificável, iterações pequenas com manter-ou-desfazer, registro TSV só por acréscimo, arquivo de retomada.

```mermaid
stateDiagram-v2
    [*] --> Enquadrar
    Enquadrar --> Iterar: predicado + freios
    Iterar --> Conferir: menor mudança justificada
    Conferir --> Iterar: manter ou desfazer
    Conferir --> Pronto: predicado verdadeiro
    Iterar --> Escalar: irreversível, decisão de produto, beco sem saída
    Iterar --> Pausar: pedido ou compactação
    Pausar --> Retomar: retomada.md + decisoes.tsv
    Retomar --> Iterar: reexecuta o que o próximo passo exige
    Escalar --> [*]
    Pronto --> [*]
```

## Ciclo de aprendizado

```mermaid
flowchart LR
    E[Erro, correção da pessoa,<br/>achado repetido] --> AS[aprendendo-com-a-sessao]
    AS -->|2+ ocorrências| CR[corrigindo-recorrencia]
    CR --> M[Checagem que falha:<br/>tipo, lint, padrão, teste, hook]
    M --> TI[docs/governanca/imposicao.md]
    AS -->|julgamento| RG[regra / skill / ADR / runbook / memória]
    TI --> CU[curador-conhecimento<br/>confere que o mecanismo roda]
    RG --> CU
    CU --> E
```

## Contrato de handoff

Pedido: objetivo · escopo · fora de escopo · contexto que o agente não tem · contratos · modo (análise ou escrita) · formato de saída · quando parar e devolver.
Resposta: resultado · evidência (comandos desta sessão) · mudanças feitas · não verificado · decisões pendentes · próximo passo.

Texto completo em `plugins/alicerce/referencias/contrato-de-handoff.md`.

## Escada de modelos e privilégio mínimo

| Agente | Modelo | Ferramentas |
|---|---|---|
| `planejador`, `auditor-seguranca`, `guardiao-arquitetura` | opus | leitura |
| `revisor-codigo`, `guardiao-servidor`, `guardiao-estrutura`, `auditor-dependencias`, `revisor-documentacao`, `validador-achados`, `especialista-qa` | sonnet | leitura (o validador escreve só na worktree temporária) |
| `implementador`, `engenheiro-testes`, `sre-operacao`, `engenheiro-performance`, `designer-produto`, `curador-conhecimento` | sonnet | leitura e escrita |

Para trocar, copie o agente para `.claude/agents/` do projeto e edite o frontmatter: a versão do projeto tem precedência sobre a do plugin.

## Pontos de parada humanos

| Momento | Quem decide |
|---|---|
| Perguntas abertas da spec | a pessoa, antes de codar |
| Mudança de API pública, convenção ou configuração | ADR aprovada |
| Mais de uma abordagem razoável | a pessoa, com a recomendação do agente |
| Depois de 2 ciclos de correção | a pessoa |
| Commit, push, PR, comentário público | pedido explícito |
| Merge, aprovação, release, deploy, migração compartilhada, apagar dados | sempre humano |
