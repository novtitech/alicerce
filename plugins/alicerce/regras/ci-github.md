---
paths:
  - ".github/**"
---

# CI no GitHub

- `permissions: {}` (ou `contents: read`) no topo e permissões mínimas por job.
- Actions fixadas por SHA completo, com comentário da versão (`@<sha> # v4.2.0`). Nunca `@main`.
- `actions/checkout` com `persist-credentials: false`, salvo quando o job precisa fazer push.
- Nunca interpole `${{ github.event.* }}`, `${{ github.head_ref }}` ou entradas de usuário em `run:`: passe por `env:` e use a variável entre aspas.
- Evite `pull_request_target` e `workflow_run` com checkout do PR. Segredos nunca ao alcance de código de fork.
- Workflows de IA: só para PRs do próprio repositório e para quem tem permissão de escrita; o job com segredo não executa código do PR; allowlist com modo de permissão que a torne lista fechada (nunca `auto`); token do job, sem escrita; `--max-turns`.
- `concurrency` com `cancel-in-progress` em workflows de PR.
- Os nomes dos jobs são contrato com a proteção de branch: renomear exige atualizar a proteção.
- Um gate só: o CI roda `alicerce.py verificar` (ação `verificar`), não uma lista paralela de comandos.
- Comentário no YAML explica o porquê de toda exceção ou valor não óbvio.
