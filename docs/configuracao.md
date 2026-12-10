# Referência do alicerce.toml

O `alicerce.toml` fica na raiz do projeto. Tudo é opcional; o que faltar usa o padrão abaixo. Valide com `python3 .alicerce/alicerce.py doutor`.

## [projeto]

| Chave | Padrão | Uso |
|---|---|---|
| `nome` | `""` | exibição |
| `idioma` | `"pt-BR"` | idioma de commits, docs e relatórios |
| `branch_principal` | `"main"` | base padrão para revisão e PR |
| `branches_protegidas` | `["main", "master", "develop"]` | o guarda de Bash bloqueia commit e push direto nelas |
| `app_de_referencia` | `""` | onde um achado pode ser reproduzido rodando (nível 5) |

## [etapas]

Mapa `nome = "comando"`. Os comandos rodam com `shell=True` na raiz do projeto. Nomes livres; os perfis usam `formatar`, `lint`, `tipos`, `testes`, `seguranca`.

```toml
[etapas]
formatar = "npm run format:check"
lint = "npm run lint -- --max-warnings=0"
tipos = "npm run typecheck"
testes = "npm test"
seguranca = "npm audit --omit=dev --audit-level=high"
integracao = "docker compose -f compose.test.yml run --rm testes"
```

Etapa citada num conjunto mas sem comando **falha** (não vira verde por omissão).

## [portao]

| Chave | Padrão | Uso |
|---|---|---|
| `rapido` | `[]` | etapas do pre-commit (segundos) |
| `completo` | `[]` (= todas as etapas) | etapas de "pronto" e do CI; só o completo grava o carimbo |
| `ao_parar` | `"avisar"` | `desligado`, `avisar` (mensagem à pessoa) ou `exigir` (devolve ao agente uma vez) |

## [formatadores]

Extensão → comando rodado depois de cada edição do agente. `{arquivo}` é substituído pelo caminho (já entre aspas).

```toml
[formatadores]
".py" = "ruff format --quiet {arquivo}"
".ts" = "npx --no-install prettier --write {arquivo}"
```

## [guardas]

| Chave | Padrão | Uso |
|---|---|---|
| `modo_bash` | `"negar"` | `perguntar` rebaixa as negações do guarda de Bash para confirmação |
| `caminhos_protegidos` | `.env`, `.env.*`, `*.pem`, `*.key` (em qualquer pasta) | o guarda de escrita nega edição |
| `excecoes_protegidas` | `.env.example`, `.env.sample`, `.env.template` | liberados |
| `descartaveis` | `target`, `node_modules`, `dist`, `build`, `.next`, `coverage`, `__pycache__`, caches… | únicas pastas que `rm -r` apaga sem perguntar |
| `hosts_producao` | `[]` | ssh/scp para estes hosts pede confirmação |

Regras extras de comando:

```toml
[[guardas.comandos]]
regex = "kubectl\\s+(delete|drain)"
motivo = "mudança destrutiva no cluster"
decisao = "negar"   # ou "perguntar"
```

## [segredos]

| Chave | Uso |
|---|---|
| `ignorar` | globs fora da varredura |
| `[[segredos.padroes]]` | `regex` e `descricao` extras (ex.: identificadores nacionais, chaves internas) |

A tabela padrão cobre chaves AWS (`AKIA`/`ASIA`), tokens do GitHub, GitLab, npm e Slack (inclusive webhooks), Stripe, Anthropic, Google, chaves `sk-`, chaves privadas (PEM, OpenSSH, PGP), credenciais em URL e valores literais atribuídos a nomes como `DB_PASSWORD`, `client_secret`, `"api_key":` ou `token:`. Falso positivo: comente a linha com `# alicerce-ok: <motivo>` (ou `//`, `--`, `/*`, `<!--`, conforme a linguagem) e explique no PR; o marcador solto no meio de um valor não vale.

Arquivos maiores que 5 MB e links simbólicos não são lidos; sem `--base`, a varredura vê só o que mudou em relação ao HEAD. Base que não existe (faltou `git fetch`) é erro, não "nenhum segredo".

## [[padroes]]

Erros mecânicos do projeto. Use só para o que já aconteceu duas vezes.

```toml
[[padroes]]
nome = "sem-eval"
arquivos = ["src/**/*.{ts,js}"]
exceto = ["src/legado/**"]
regex = "\\beval\\("
mensagem = "executar texto como código é injeção; use um parser."
modo = "bloqueio"          # aviso | bloqueio
escape = "alicerce-ok"     # marcador que libera a linha
```

`bloqueio` impede a escrita (PreToolUse); `aviso` devolve contexto ao agente depois da edição (PostToolUse). Os dois olham só o texto novo.

## [revisao]

| Chave | Padrão | Uso |
|---|---|---|
| `checklist` | `.alicerce/revisao.md` | checklist da linguagem lido pelo `revisor-codigo` |
| `sempre` | `["revisor-codigo"]` | revisores de qualquer diff não vazio |
| `[[revisao.rotas]]` | `[]` | `arquivos`, `exceto`, `revisores` |

```bash
python3 .alicerce/alicerce.py rotear --base origin/main
```

## Globs

`*` não atravessa `/`; `**/` casa zero ou mais pastas; `{a,b}` alterna; `?` é um caractere. Caminhos são relativos à raiz, com `/`.
