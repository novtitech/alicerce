# Escada de imposição

> Onde uma regra deve morar para que ela falhe sozinha quando for quebrada. Usada por `corrigindo-recorrencia`, `aprendendo-com-a-sessao`, `criando-skill` e pelo `curador-conhecimento`.
>
> "Nível mais alto que funciona" e o pior caso do colaborador são adaptados do pstack (MIT, Copyright (c) 2026 Lauren Tan). Veja `THIRD_PARTY_NOTICES.md`.

## O pior caso

O próximo colaborador é um agente que só vê os arquivos que abriu, copia o exemplo mais próximo e segue o caminho mais curto que compila. Texto em `CLAUDE.md`, regra ou skill não falha quando é ignorado. Lint, tipo, gate e teste falham.

## Os degraus

| Degrau | Mecanismo | Exemplos | Quando |
|---|---|---|---|
| 1. **Impossível** | Arquitetura e tipos | um único dono para cada estado; união discriminada em vez de booleanos; permissão de banco que recusa `UPDATE` na trilha de auditoria; apagar o jeito antigo que um agente copiaria | sempre que der |
| 2. **Detectado** | Lint, teste de contrato, gate do CI, hook | regra de lint com mensagem que nomeia o substituto; teste que falha se uma chave de configuração não tem documentação; padrão `[[padroes]]` no `alicerce.toml` | quando o degrau 1 não cabe |
| 3. **Visível na revisão** | Item de checklist de um agente revisor | linha no checklist de `revisor-codigo` ou na rota de `alicerce.toml` | quando exige julgamento caso a caso |
| 4. **Lembrado** | Texto: regra, skill, `AGENTS.md` | só para o que exige julgamento, com um exemplo do erro | último recurso |

Regras de uso:
- **A partir da segunda ocorrência** de um erro, suba o degrau. Com uma ocorrência só, registre e pare: checagem tem custo de manutenção.
- **Explique por que o degrau acima não serviu.**
- **Prove que a checagem falha**: reintroduza o erro (numa worktree) e mostre a mensagem; depois mostre que passa no código corrigido, com o mesmo comando que o CI roda. Checagem que nunca falhou não prova nada.
- **Se o padrão errado já é comum**, use catraca: a checagem falha só no que a mudança acrescenta (linha de base que só diminui).
- **Depois que o mecanismo existe, reduza o texto** a uma linha que aponta para ele. Nunca apague regra de segurança ou operacional antes de a checagem existir e passar.
- **Exceção legítima** fica na própria linha, com motivo (`alicerce-ok: <motivo>` ou o equivalente do linter, como `#[expect(..., reason)]`), para ser achada por busca.

## A tabela de imposição

Cada projeto mantém `docs/governanca/imposicao.md` com as colunas **Regra | Escrita em | Imposta por**. As linhas cuja coluna "Imposta por" diz "só revisão" ou "só texto" são as candidatas a subir de degrau. O `curador-conhecimento` confere periodicamente que cada mecanismo citado existe e roda.

## Invariante descreve o que existe

Invariante é promessa a código futuro: quem escrever o próximo módulo vai assumir que a plataforma cumpre o que ela diz, e não vai conferir. Antes de escrever uma invariante, verifique que o mecanismo dela roda. Se ainda não existe, a invariante diz isso ("não implementado; previsto em <issue>"). A promessa em falso é pior que a ausência, porque desliga a desconfiança.
