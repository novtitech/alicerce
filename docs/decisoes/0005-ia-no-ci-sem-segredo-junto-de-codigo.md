# 0005. IA no CI sem segredo junto de código não confiável

**Status:** aceita

## Contexto

Um workflow de revisão por IA rodava a suíte de testes do PR no mesmo job que tinha a chave da API. Código do PR pode ler variáveis de ambiente e exfiltrar a chave; texto do PR pode tentar instruir o agente.

## Decisão

- O job com `ANTHROPIC_API_KEY` não executa código do PR: a allowlist de ferramentas não tem build nem teste. Os testes rodam no workflow de qualidade, sem segredo, e o revisor lê o resultado pelos checks.
- Roda só para PRs de branches do próprio repositório.
- O assistente `@claude` responde só a OWNER, MEMBER ou COLLABORATOR e só comenta.
- Permissões mínimas por job, actions fixadas por SHA, `concurrency` e `--max-turns`.
- Agentes e skills vêm de uma versão fixada do alicerce.

## Alternativas

- Rodar testes no job da IA, com mais cuidado: não há cuidado suficiente com código não confiável e segredo no mesmo processo.
- Sem IA no CI: abre mão de revisão consistente em todo PR.

## Consequências

- A revisão no CI não chega ao nível 4 sozinha; achados que precisariam de execução vão para "Não provado".
- PRs de fork não recebem revisão automática.
