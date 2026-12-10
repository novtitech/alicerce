# Auditoria de segurança de 2026-12-10

Auditoria de ponta a ponta feita antes da primeira versão pública. Todos os achados Altos e Médios corrigíveis no código saíram na [v0.2.0](../CHANGELOG.md); o que depende de configuração da organização está em [Pendências](#pendências).

- **Escopo:** este repositório (hooks, ferramenta `alicerce.py`, ação `verificar`, workflows reutilizáveis e modelos), a `claude-code-action` no SHA fixado (v1.0.296), as configurações do repositório e as da organização no GitHub.
- **Método:** skill [`auditando-seguranca`](../plugins/alicerce/skills/auditando-seguranca/SKILL.md).
  - Primeiro a superfície de ataque foi mapeada. Depois três auditores revisaram, em paralelo, os hooks, a ferramenta e o CI.
  - Cada achado Alto foi validado de forma independente: reproduzido ou conferido no código da action.
  - Cada correção veio com um teste que reproduz o achado e falha na versão anterior.

## Veredito na data da auditoria

O workflow de revisão por IA não garantia o que a [ADR 0005](decisoes/0005-ia-no-ci-sem-segredo-junto-de-codigo.md) prometia (achados A1 a A3). Os hooks e a ferramenta tinham lacunas reais. Eles são rede de proteção contra erro do agente, não fronteira de segurança ([SECURITY.md](../SECURITY.md)), e foram corrigidos com a mesma prioridade.

Nenhum segredo vazou. Este repositório não tem secrets de Actions, e o `ci.yml` dele não usa a revisão por IA. Os achados de CI afetariam quem adotasse os modelos.

## Altos

| # | Onde | Achado | Estado |
|---|---|---|---|
| A1 | revisão por IA | `--allowedTools` não era lista fechada. A action usa `--permission-mode auto` por padrão, e nesse modo um comando fora da lista roda se o classificador aprovar, no job que tem a chave da API | corrigido em #4: modo `default` e ambiente dos subprocessos limpo |
| A2 | revisão por IA | A própria allowlist abria caminho de exfiltração: `gh pr comment --body-file /proc/self/environ`, `Read` sem restrição de caminho e `git diff --no-index` | corrigido em #4: allowlist estreita (comentário só com o relatório, leitura só no workspace) |
| A3 | revisão e assistente | "Só comenta" era falso. Sem `github_token`, a action troca OIDC por um token do app com `contents: write` | corrigido em #4: token do job, sem `id-token`, commit e push negados |
| A4 | `alicerce.py segredos` | Base inexistente resultava em "nenhum segredo" e exit 0 | corrigido em #8: exit 2 |
| A5 | `alicerce.py segredos` | Uma linha adicionada começando com `++ ` era lida como cabeçalho e anulava a varredura do resto do arquivo | corrigido em #8: diff lido por hunk |
| A6 | `guarda_bash` | Escrita em `.env` pelo shell (`>>`, `tee`, `truncate`) contornava o guarda de escrita | corrigido em #8 |
| A7 | `guarda_bash` | Sintaxe composta e invólucros não eram analisados: `bash -lc`, `sudo`, `timeout`, `xargs`, subshell, `$(...)`, `eval` | corrigido em #8 |
| A8 | `guarda_bash` | Continuação de linha com `\` dividia o comando: `git push \⏎ --force` passava | corrigido em #8 |
| A9 | `guarda_bash` | Corpo de heredoc era sempre tratado como dado, mesmo quando alimentava `bash`, `ssh` ou `psql` | corrigido em #8 |

## Médios

| # | Achado | Estado |
|---|---|---|
| M1 | A ferramenta rodava a partir do checkout do PR, no job que tem a chave | corrigido em #4: pack baixado por SHA, fora do workspace |
| M2 | Referências do PR podiam virar instrução do revisor | corrigido em #4: `--plugin-dir` fora do workspace, sem hooks |
| M3 | O exemplo de `ferramentas_extras` executava scripts do PR no job que tem a chave | mitigado em #4: exemplo removido e risco documentado na ADR 0005 |
| M4 | Modelos citavam o alicerce por tag mutável; não havia ruleset de tags | corrigido em #4: modelos por SHA, mais o ruleset `proteger-tags` |
| M5 | CODEOWNERS sem efeito: o time `@novtitech/mantenedores` não existe | **aberto**, ver [Pendências](#pendências) |
| M6 | `settings.json` do modelo permitia `rg --pre`, `git --output` e `git diff --no-index` | corrigido em #4 |
| M7 | Marketplace do modelo sem `ref`: hooks vinham sempre da `main` | corrigido em #4: `ref` com SHA |
| M8 | Em push, a varredura de segredos não analisava nada | corrigido em #8: base é o commit anterior |
| M9 | `--base` aceitava opção do git (`--base=--output=<arquivo>` gravava arquivo) | corrigido em #8 |
| M10 | Nome de arquivo não ASCII escapava da varredura e do roteamento | corrigido em #8 |
| M11 | O instalador escrevia através de links simbólicos | corrigido em #8 |
| M12 | `estado` filtrava a pasta de estado por prefixo | corrigido em #8 |
| M13 | Formatos de segredo comuns não eram detectados (`DB_PASSWORD=`, JSON/YAML, `ASIA`, GitLab, npm, Slack, credencial em URL, PGP) | corrigido em #8 |
| M14 | `coletar.sh` tomava "sem acesso" por "sem proteção de branch" | corrigido em #8 |
| M15 | Portão de parada contornado por commit: árvore limpa contava como verificada | corrigido em #8: HEAD da sessão e HEAD no carimbo |
| M16 | O agente podia editar `alicerce.toml` e desligar o portão sem confirmação | corrigido em #4 e #8: confirmação no settings e nos guardas |
| M17 | Apagar em massa sem `rm`: `find -delete`, `xargs rm`, `shred` | corrigido em #8: pede confirmação |
| M18 | Leitura de segredo por outros meios (`python -c`, globs, `~/.aws`, `export -p`, `/proc/self/environ`) | corrigido em #8 |
| M19 | Segredo gravado pelo shell não era varrido | corrigido em #8 |
| M20 | `pos_edicao`: nome de arquivo com `{arquivo}` entre aspas permitia injeção | corrigido em #8: formatador sem shell |

## Baixos

Corrigidos:
- **Em #8, nos hooks:** `git commit -nm`, `core.hooksPath` e `HUSKY=0`; `push --all` e refspec com curinga; `gh -R ... pr merge` e `gh api -XDELETE`; pasta "descartável" que casava qualquer componente do caminho; symlink para `.env` na escrita; listas de protegidos diferentes entre os guardas; comando gigante (agora pede confirmação); entrada com tipo inesperado.
- **Em #8, na ferramenta:** tipos do TOML não validados; carimbo calculado depois das etapas; `alicerce-ok` aceito fora de comentário; arquivo não UTF-8 pulado; `validar-pack` com link externo e `hooks.json` malformado; lock inválido; número de linha errado.
- **Em #4, no CI:** `Write(...)`, que nunca casa, trocado por `Edit(...)`; caminhos de segredo no deny do modelo; Dependabot com `cooldown`; comentário de versão das actions completo; alerta CodeQL `actions/untrusted-checkout`.

Mitigado: em #8, uma regex do projeto (`[[padroes]]`) não roda em linhas com mais de 2000 caracteres, o que limita ReDoS.

Abertos: três alertas zizmor `self-repository` no `ci.yml`, que sugerem a sintaxe `$/` em vez de `./`. É estilo, sem risco.

## Configurações do GitHub

| Item | Na auditoria | Hoje |
|---|---|---|
| Secret scanning e push protection | desligados | ligados |
| Dependency graph | desligado | ligado; a revisão de dependências roda |
| Ruleset de tags `v*` | não existia | `proteger-tags`: criar, mover e apagar só por administrador |
| Merge commit e rebase | ligados | desligados (só squash) |
| Apagar branch após o merge | desligado | ligado |
| Time `@novtitech/mantenedores` | não existe | **pendente** |
| 2FA obrigatório na organização | desligado | **pendente** |
| Exigir SHA nas actions | desligado | **pendente** (todas já estão fixadas) |
| Dependabot security updates | desligado | **pendente** |
| Aprovação de workflows de fork | só no primeiro PR de quem nunca contribuiu | **pendente**: considerar para todos os contribuidores externos |

## O que já estava correto

- Todo `subprocess` usa lista de argumentos. As exceções são as etapas do `alicerce.toml`, que rodam com shell por desenho.
- Actions de terceiros fixadas por SHA e conferidas contra as tags.
- `persist-credentials: false` em todos os checkouts e `permissions: {}` no topo dos workflows.
- Os workflows não usam `pull_request_target`, `workflow_run`, cache nem artefatos de PR, e não interpolam dado do atacante em `run:`.
- Forks e Dependabot ficam fora do job com segredo.
- A action restaura `.claude/`, `CLAUDE.md` e `AGENTS.md` da base antes de rodar.
- Os casos centrais dos guardas já funcionavam: push forçado, `rm -rf /`, `cat .env`, `curl | sh`, `gh pr merge` e caminho normalizado na escrita. Entrada malformada não trava a pessoa.

## Pendências

São ações de administração da organização, sem mudança de código:

1. Criar o time `@novtitech/mantenedores` com acesso de escrita, ou trocar o CODEOWNERS por usuários. Depois, exigir revisão de code owner no ruleset `proteger-main`, quando houver mais de um mantenedor.
2. Exigir 2FA na organização.
3. Exigir SHA nas actions (Settings → Actions → General).
4. Ligar os Dependabot security updates.
5. Exigir aprovação de workflows para todos os contribuidores externos.
