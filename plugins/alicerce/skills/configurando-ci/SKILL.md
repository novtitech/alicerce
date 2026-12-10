---
name: configurando-ci
description: Configura o CI do projeto com os workflows reutilizáveis do alicerce, cobrindo gate único, varredura de segredos, regras de PR, segurança (dependency review, CodeQL, zizmor, Scorecard) e revisão por IA com separação entre código não confiável e segredos, além de orientar a proteção de branch. Use quando a pessoa quer criar ou revisar o CI, ligar a revisão automática de PR por IA ou endurecer os workflows.
disable-model-invocation: true
---

# Configurando o CI

Os modelos ficam em `.github/workflows/` do projeto depois de `alicerce.py instalar --github`. Eles chamam os workflows reutilizáveis e a ação composta do repositório do alicerce, fixados pelo SHA do pack (o instalador preenche `__ALICERCE_SHA__`).

## Workflows

| Arquivo | O que faz | Exigido na proteção? |
|---|---|---|
| `qualidade.yml` | prepara a toolchain da stack e roda a ação `verificar` (o mesmo gate da máquina local) e `segredos` | sim |
| `pr-regras.yml` | título em Conventional Commits e origem da branch | sim |
| `seguranca.yml` | dependency review, CodeQL, zizmor; semanal para advisories | sim (exceto o agendado) |
| `revisao-ia.yml` | revisão do PR pela skill `revisando-pr` e assistente `@claude` | não (só comenta) |
| `scorecard.yml` | OpenSSF Scorecard semanal | não |

## Passos

1. Ajuste em `qualidade.yml` o passo de preparação da toolchain (o perfil já traz um exemplo).
2. Confira que as referências `uses:` do alicerce estão num SHA de 40 caracteres (nunca tag ou `@main`) e que não sobrou `__ALICERCE_SHA__`.
3. `ANTHROPIC_API_KEY` em *Settings → Secrets* só se a pessoa quiser a revisão por IA. Sem a chave, o job termina sem fazer nada.
4. Proteção da branch principal (decisão humana; descreva, não aplique): PR obrigatório, aprovação de CODEOWNER para `.claude/`, `.github/`, `AGENTS.md`, `CLAUDE.md`, `alicerce.toml`; checks exigidos com **os nomes exatos dos jobs** (renomear job exige atualizar a proteção); sem force push.
5. Rode o `zizmor` localmente se disponível (`zizmor .github/workflows`).

## Modelo de segurança da revisão por IA

- O job com o segredo **não executa código do PR**: só lê o diff e usa `gh`, com modo de permissão `default` (no modo `auto`, padrão da action, a allowlist não é barreira). Testes e build rodam em `qualidade.yml`, sem segredo, e a revisão lê o resultado (`gh pr checks`).
- Token do job (`github_token`), sem escrita no código; ambiente dos subprocessos limpo; leitura só do workspace.
- `ferramentas_extras` roda no job com a chave: nunca libere `npm run`, `make`, testes ou qualquer comando que leia scripts do checkout.
- Só roda para PRs de branches do próprio repositório (forks não recebem segredos e o conteúdo deles poderia tentar injetar instruções).
- O assistente `@claude` só responde a quem tem `author_association` OWNER, MEMBER ou COLLABORATOR, não tem token com escrita e tem allowlist fechada; a action restaura `.claude/`, `CLAUDE.md` e `AGENTS.md` da base antes de rodar.
- `concurrency` por PR evita execuções duplicadas; `--max-turns` limita o custo.
- A IA comenta; nunca aprova, nunca pede mudanças formalmente, nunca faz merge.
