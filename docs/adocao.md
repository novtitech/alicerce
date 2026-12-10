# Adoção

## Níveis

Adote em degraus. Cada nível entrega valor sozinho.

| Nível | O que liga | Esforço |
|---|---|---|
| 0. Plugin | `/plugin install alicerce@alicerce`: agentes, skills e hooks de proteção (padrões seguros sem configuração) | minutos |
| 1. Gate | `alicerce.toml` com as etapas do projeto; `verificando-pronto` e hook de parada passam a valer | uma hora |
| 2. Governança | regras em `.claude/rules/`, `AGENTS.md`, tabelas de imposição e contratos, git hooks | meio dia |
| 3. CI | workflows de qualidade, regras de PR e segurança; proteção de branch | meio dia |
| 4. IA no CI | revisão de PR por IA e assistente `@claude` | uma hora, mais o custo da API |
| 5. Domínios | plugin `alicerce-dominios` para o que se aplica | conforme o caso |

## Passo a passo

### 1. Instale o plugin

```
/plugin marketplace add novtitech/alicerce
/plugin install alicerce@alicerce
```

Para o time inteiro, versione em `.claude/settings.json`. O modelo instalado já traz isso, com `"ref"` fixado no SHA do pack (exige Claude Code v2.1.324 ou mais novo; em versões anteriores, troque por uma tag protegida):

```json
{
  "extraKnownMarketplaces": { "alicerce": { "source": { "source": "github", "repo": "novtitech/alicerce" } } },
  "enabledPlugins": { "alicerce@alicerce": true }
}
```

### 2. Instale no projeto

```
/alicerce:adotando-alicerce <perfil>
```

ou, sem o Claude Code:

```bash
python3 <clone>/plugins/alicerce/ferramentas/alicerce.py instalar --destino . --perfil <perfil> --github --simular
python3 <clone>/plugins/alicerce/ferramentas/alicerce.py instalar --destino . --perfil <perfil> --github
```

O que é instalado:

| Destino | Conteúdo |
|---|---|
| `alicerce.toml` | contrato com a stack (do perfil) |
| `.alicerce/alicerce.py` | a ferramenta, versionada no projeto |
| `.alicerce/referencias/` | formato de achados, handoff, escada de imposição |
| `.alicerce/revisao.md` | checklist da linguagem para o `revisor-codigo` |
| `.alicerce/git-hooks/` | `pre-commit` (portão rápido) e `commit-msg` |
| `.alicerce/lock.json` | hashes do que foi instalado |
| `.claude/rules/alicerce-*.md` | as 13 regras |
| `.claude/settings.json`, `AGENTS.md`, `CLAUDE.md` | só se não existirem |
| `docs/governanca/` | imposição e contratos |
| `docs/modelos/` | spec, ADR, runbook, retomada |
| `.github/` (com `--github`) | workflows, PR template, issue templates, CODEOWNERS, dependabot |

Nada existente é sobrescrito. Arquivos preservados são listados para você mesclar à mão.

### 3. Ajuste o `alicerce.toml`

Troque os comandos do perfil pelos que o projeto já usa. Rode até ficar limpo:

```bash
python3 .alicerce/alicerce.py doutor
python3 .alicerce/alicerce.py verificar
```

Se o projeto já estava vermelho, decida com o time: corrigir antes, ou começar com um conjunto `completo` menor e crescer.

### 4. Ative os git hooks

```bash
git config core.hooksPath .alicerce/git-hooks
```

### 5. Preencha as tabelas

`docs/governanca/imposicao.md` com as regras que já existem e o que as impõe hoje (seja honesto: "só revisão" é resposta válida); `docs/governanca/contratos.md` com os contratos públicos.

### 6. CI

Skill `configurando-ci`. O instalador já fixa as referências ao alicerce pelo SHA do pack usado (HEAD do clone, ou `--sha`); para mudar de versão, rode `atualizar` a partir do clone na nova versão.

## Atualizando

```bash
python3 <clone-na-nova-versão>/plugins/alicerce/ferramentas/alicerce.py atualizar --destino . --perfil <perfil>
```

Atualiza o que você não editou (hash igual ao do lock) e preserva o que você editou. O plugin se atualiza pelo `/plugin`.

## Personalizando

| Quero… | Faça |
|---|---|
| mudar um agente (modelo, ferramentas, checklist) | copie para `.claude/agents/<nome>.md` e edite; a versão do projeto tem precedência |
| desligar uma regra | apague o arquivo `.claude/rules/alicerce-<nome>.md` (o `atualizar` não o recria se você também o tirar do lock) |
| proibir um padrão do projeto | `[[padroes]]` no `alicerce.toml` (aviso ou bloqueio) |
| mudar quem revisa o quê | `[[revisao.rotas]]` |
| afrouxar o guarda de Bash | `[guardas].modo_bash = "perguntar"` |
| bloquear um comando do projeto | `[[guardas.comandos]]` |
| criar skill do projeto | skill `criando-skill` |

## Desinstalando

`/plugin uninstall alicerce@alicerce`, apague `.alicerce/`, `.claude/rules/alicerce-*.md` e `alicerce.toml`, e reverta `core.hooksPath`.
