# Changelog

Formato baseado em [Keep a Changelog](https://keepachangelog.com/pt-BR/1.1.0/); versões seguem [SemVer](https://semver.org/lang/pt-BR/).

## [Não lançado]

## [0.2.0] - 2026-12-10

Primeira versão pública. A tag `v0.1.0` marca um rascunho interno anterior à auditoria de segurança: use a 0.2.0.

### Conteúdo

- Plugin `alicerce`: 16 agentes, 29 skills (6 de orquestração e 4 de design), 5 hooks de proteção e verificação, 13 regras e 3 referências.
- Plugin `alicerce-dominios`: 4 agentes e 5 skills para privacidade, multi-tenant, APIs, integrações externas e IA no produto.
- Skills de design para web, mobile e desktop: `revisando-acessibilidade` (WCAG 2.2 AA), `escrevendo-microcopy`, `cuidando-do-sistema-de-design` e `conferindo-fidelidade-visual` (captura por plataforma).
- Ferramenta `alicerce.py`: `verificar`, `estado`, `rotear`, `segredos`, `validar-pack`, `doutor`, `instalar` e `atualizar`.
- Perfis `generico`, `python`, `node-ts`, `rust` e `go`.
- Modelos de projeto: `AGENTS.md`, `CLAUDE.md`, settings, governança, spec, ADR, runbook, retomada, git hooks e CI.
- Ação `acoes/verificar` e workflows reutilizáveis de revisão por IA, regras de PR e segurança.
- Projeto de exemplo em Python.

### Proteções

- **Guarda de Bash.** Analisa cada comando simples, sem os invólucros (`sudo`, `env`, `timeout`, `xargs`...), e entra em `bash -c`, `eval`, `$(...)`, subshell, comando remoto do `ssh` e heredoc que alimenta shell.
  - Nega: push forçado, `--all` ou com curinga; commit e push em branch protegida; pular hooks (`--no-verify`, `-n`, `core.hooksPath`, `HUSKY=0`); ler ou gravar segredo por qualquer comando; despejar o ambiente; `curl | sh`; `gh pr merge` e `gh api -X DELETE`.
  - Pede confirmação: `rm -r` fora das pastas descartáveis, `find -delete`, `shred`, `reset --hard`, SQL destrutivo, volumes do Docker e hosts de produção.
- **Guarda de escrita.**
  - Barra, antes de gravar, caminhos de segredo (symlink resolvido) e segredos no texto novo.
  - Pede confirmação em `alicerce.toml`, `.alicerce/` e `.claude/settings*.json`.
- **Formatador.** Roda sem shell e só dentro do projeto. Por isso, um comando com pipe ou `;` precisa virar script.
- **Portão ao parar.** Não deixa a sessão terminar com mudança, ou commit da sessão, que o gate completo não viu.
- **Varredura de segredos.** Lê o diff por hunk e trata base inexistente como erro, não como "nenhum segredo".
  - Detecta chaves AWS, GitHub, GitLab, npm, Slack, Stripe, Anthropic, Google, chaves privadas, credencial em URL e valores atribuídos a nomes como `DB_PASSWORD`.
  - O escape `alicerce-ok` só vale como comentário.
- **Revisão por IA no CI.** Modo de permissão `default` com allowlist e token sem escrita. O ambiente dos subprocessos é limpo. O pack, fixado por SHA, fica fora do workspace e sem hooks, e a configuração do projeto é lida da base do PR.
- **Instalação.**
  - Os workflows e o marketplace saem fixados por SHA; fixar o marketplace por SHA exige Claude Code 2.1.324 ou mais novo.
  - O instalador não escreve através de links simbólicos.
  - O Dependabot espera 7 dias antes de propor uma versão nova.
