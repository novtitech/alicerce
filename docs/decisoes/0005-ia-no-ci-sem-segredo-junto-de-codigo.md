# 0005. IA no CI sem segredo junto de código não confiável

**Status:** aceita

## Contexto

Um workflow de revisão por IA rodava a suíte de testes do PR no mesmo job que tinha a chave da API. Código do PR pode ler variáveis de ambiente e exfiltrar a chave; texto do PR pode tentar instruir o agente.

## Decisão

O job com `ANTHROPIC_API_KEY` não executa código do PR e o agente não alcança segredos. Cada garantia tem um mecanismo, e `testes/test_workflows.py` falha se algum deles sumir:

| Garantia | Mecanismo |
|---|---|
| A allowlist é lista fechada | modo de permissão `default` (input `settings` e `--permission-mode`). No modo `auto`, padrão da `claude-code-action`, um classificador pode liberar chamadas fora da lista: não é barreira |
| Nada do PR roda | sem comandos de build, teste, `git` ou `python` na allowlist; ferramenta, agentes e skills vêm do pack fixado, fora do workspace, como plugin sem hooks; `alicerce.toml` e `.alicerce/` vêm da branch base; o roteamento é calculado antes do agente |
| O agente não lê segredos | `CLAUDE_CODE_SUBPROCESS_ENV_SCRUB=1`; `Read` só do workspace e do diretório do pack; `gh pr comment` só com `--body-file relatorio-revisao.md` |
| Só comenta | `github_token: ${{ github.token }}` com as permissões do job (sem esse input a action troca OIDC por um token com `contents: write`); sem `id-token`; wrappers de git negados no assistente |
| Pack imutável | `versao_alicerce` exige SHA de 40 caracteres; os modelos citam o alicerce por SHA, preenchido pelo instalador |
| Escopo | só PRs de branches do próprio repositório; assistente só para OWNER, MEMBER ou COLLABORATOR; `concurrency` e `--max-turns` |

Os testes rodam no workflow de qualidade, sem segredo, e o revisor lê o resultado por `gh pr checks`.

### Revisão de 2026-12-10

A primeira versão confiava na allowlist sem fixar o modo de permissão, deixava a action pegar um token com escrita, liberava `Read` e `git diff` sem restrição de caminho, rodava `.alicerce/alicerce.py` do checkout do PR e copiava agentes para dentro do workspace. Uma auditoria encontrou os cinco pontos; a tabela acima é a correção.

## Alternativas

- Rodar testes no job da IA, com mais cuidado: não há cuidado suficiente com código não confiável e segredo no mesmo processo.
- Sem IA no CI: abre mão de revisão consistente em todo PR.

## Consequências

- A revisão no CI não chega ao nível 4 sozinha; achados que precisariam de execução vão para "Não provado".
- Uma ferramenta extra na allowlist (`ferramentas_extras`) roda no job com a chave: nunca libere comando que leia configuração ou scripts do checkout.
- A barreira depende do comportamento da `claude-code-action` na versão fixada; atualizar a action exige reler a documentação de segurança dela.
- PRs de fork não recebem revisão automática.
