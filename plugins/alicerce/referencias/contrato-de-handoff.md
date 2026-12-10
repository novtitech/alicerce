# Contrato de handoff entre agentes

> Toda delegação (sessão principal → subagente, ou skill orquestradora → especialista) segue este contrato. Ele existe porque o subagente só sabe o que está no pedido e a sessão principal só vê o que volta: as duas passagens perdem detalhe, e nenhum lado sabe o que o outro deixou de fora.

## O que o pedido leva (entrada)

Um pedido de delegação sempre tem estes blocos, nesta ordem:

```markdown
**Objetivo:** <uma frase com o resultado esperado>
**Escopo:** <arquivos, diff (`git diff <base>...HEAD`), módulo ou pergunta exata>
**Fora de escopo:** <o que não deve ser tocado nem revisado>
**Contexto que você não tem:** <decisões já tomadas, spec, issue, restrições, o que já foi descartado>
**Contratos:** <linhas de docs/governanca/contratos.md que a mudança toca, ou "nenhum">
**Modo:** análise (só leitura) | escrita (pode editar <onde>)
**Formato de saída:** .alicerce/referencias/formato-de-achados.md | <formato próprio do agente>
**Pare e devolva se:** <condições em que o agente deve voltar em vez de decidir>
```

Regras:
- Não entregue sua hipótese como fato. Se você suspeita de algo, diga "hipótese a verificar".
- Não repita o conteúdo das regras: aponte o arquivo.
- Um subagente não chama outro subagente. Quem orquestra é a sessão principal (ou a skill que ela executa).

## O que a resposta traz (saída)

Todo agente termina com estes blocos, além do formato específico dele:

```markdown
**Resultado:** <uma frase: o que foi feito ou concluído>
**Evidência:** <comandos executados nesta sessão e o trecho relevante da saída, ou arquivo:linha>
**Mudanças feitas:** <arquivos alterados, ou "nenhuma (modo análise)">
**Não verificado:** <o que ficou de fora e por quê>
**Decisões pendentes:** <o que precisa de humano ou de outro agente, cada uma com o necessário para decidir>
**Próximo passo sugerido:** <um passo concreto, com o agente ou a skill indicada>
```

## Como a sessão principal usa a resposta

1. **Não confie no "passou" do subagente** para aquilo de que o próximo passo depende: reexecute o comando crítico ou peça a evidência.
2. **Achados de revisores vão para o `validador-achados`** antes de virar ação (ver formato de achados).
3. **Decisões pendentes sobem para a pessoa** com recomendação e o motivo, nunca como "o que você prefere?" sem contexto.
4. **Mudanças feitas são conferidas no diff**: o que não estava no escopo é desfeito ou justificado.

## Escada de modelos

| Tipo de trabalho | Modelo | Por quê |
|---|---|---|
| Julgamento amplo: segurança, arquitetura, planejamento, domínio regulado | `opus` | erro custa caro e exige ligar muitos pontos |
| Revisão focada, implementação de unidade, testes, validação de achados | `sonnet` | bom custo por qualidade em tarefa delimitada |
| Tarefa mecânica: coletar dados, formatar relatório, varrer arquivos | `haiku` | barato e rápido |

O projeto pode trocar o modelo de qualquer agente copiando o arquivo para `.claude/agents/` e editando o frontmatter.

## Privilégio mínimo

| Papel | Ferramentas |
|---|---|
| Revisor e auditor | `Read, Grep, Glob, Bash` (Bash só para leitura e para rodar checagens) |
| Validador | o mesmo, e escreve **só** na worktree temporária |
| Implementador e engenheiro de testes | `Read, Grep, Glob, Bash, Edit, Write` |
| Especialista que consulta fonte externa | os de revisor e `WebFetch, WebSearch` |
| Planejador | `Read, Grep, Glob, Bash` (não edita: entrega o plano) |

"Somente leitura" escrito no prompt não impede nada; a lista de ferramentas impede. Os hooks do alicerce bloqueiam o resto (push forçado, segredos, destrutivos) para qualquer agente.
