# Arquitetura

## Sumário

- [Camadas](#camadas)
- [O contrato com a stack: alicerce.toml](#o-contrato-com-a-stack-alicercetoml)
- [Fontes únicas](#fontes-únicas)
- [Hooks](#hooks)
- [A ferramenta alicerce.py](#a-ferramenta-alicercepy)
- [Distribuição](#distribuição)
- [Estrutura do repositório](#estrutura-do-repositório)

## Camadas

Cada camada tem um papel que as outras não cumprem. Juntas, formam defesa em profundidade: o que a regra não convence, o hook bloqueia; o que o hook não vê, o revisor pega; o que escapa da sessão, o CI pega.

| Camada | Papel | Onde vive | Quando age |
|---|---|---|---|
| `AGENTS.md` / `CLAUDE.md` | mapa, comandos, regras que valem sempre | raiz do projeto | toda sessão |
| Regras | convenções que o agente segue enquanto escreve | `.claude/rules/alicerce-*.md` (com `paths:`) | quando um arquivo do caminho é tocado |
| Hooks | bloqueios que não dependem de memória | plugin `alicerce` | em cada chamada de ferramenta |
| Agentes | revisões e especialidades em contexto isolado | plugin `alicerce` | por delegação |
| Skills | fluxos repetíveis de ponta a ponta | plugin `alicerce` | por pedido (`/alicerce:<skill>`) ou pela descrição |
| Gate | prova executável de "pronto" | `alicerce.toml` + `.alicerce/alicerce.py` | antes de pronto, no pre-commit, no CI |
| CI | auditoria que ninguém pula | `.github/workflows/` | em cada PR |

```mermaid
flowchart TB
    P[Pedido da pessoa] --> S{Skill}
    S -->|delegação com contrato de handoff| AG[Agentes]
    S --> E[Edição]
    E -->|PreToolUse| HB[guarda_bash / guarda_escrita]
    HB -->|negar ou perguntar| E
    E -->|PostToolUse| HP[pos_edicao: formatar + padrões]
    AG -->|achados no formato comum| V[validador-achados]
    V --> S
    S --> GT[alicerce.py verificar]
    GT -->|carimbo| ST[Stop: portao_ao_parar]
    GT --> PR[PR]
    PR --> CI[CI: mesmo gate + segurança + revisão por IA]
```

## O contrato com a stack: alicerce.toml

O alicerce não sabe nada da sua stack além do que está no `alicerce.toml`:

- `[etapas]`: os comandos de formatação, lint, tipos, testes e segurança que o projeto **já usa**;
- `[portao]`: quais etapas formam o portão rápido (pre-commit) e o completo (pronto e CI), e o que fazer ao parar;
- `[formatadores]`: o formatador por extensão, rodado depois de cada edição do agente;
- `[[padroes]]`: erros mecânicos do projeto, em modo aviso ou bloqueio;
- `[[revisao.rotas]]`: qual revisor olha quais caminhos;
- `[guardas]` e `[segredos]`: ajustes dos hooks.

Referência completa em [configuracao.md](configuracao.md). Os perfis (`python`, `node-ts`, `rust`, `go`, `generico`) são pontos de partida, não dependências.

## Fontes únicas

Três arquivos são referência para todos os agentes e skills; ninguém repete o conteúdo deles, só aponta:

| Arquivo | Define |
|---|---|
| `.alicerce/referencias/formato-de-achados.md` | severidade, confiança, escala de evidência (1–5), nível exigido, destino de cada achado, receita da worktree de reprodução |
| `.alicerce/referencias/contrato-de-handoff.md` | o que um pedido de delegação leva, o que a resposta traz, escada de modelos, privilégio mínimo |
| `.alicerce/referencias/escada-de-imposicao.md` | onde uma regra deve morar para falhar sozinha |

E duas tabelas são do projeto:

| Arquivo | Define |
|---|---|
| `docs/governanca/imposicao.md` | cada regra e **o que a impõe** (teste, lint, hook, CI ou "só revisão") |
| `docs/governanca/contratos.md` | contratos públicos, o que os impõe e como conferir |

## Hooks

| Hook | Evento | O que faz |
|---|---|---|
| `guarda_bash.py` | PreToolUse (Bash) | analisa **comandos**, não texto: shlex por comando simples, sem invólucros (`sudo`, `env`, `timeout`, `xargs`...), entrando em `bash -c`, `eval`, `$(...)`, subshell, `ssh` remoto e heredoc que alimenta shell (heredoc de dados é ignorado). Nega: push forçado, `--all` ou com curinga, push/commit em branch protegida, `--no-verify`/`-n`/`core.hooksPath`/`HUSKY=0`, leitura e escrita de segredos (qualquer comando, glob, redirecionamento), despejo de ambiente, `curl \| sh`, `gh pr merge`, `gh api -X DELETE`. Pergunta: `reset --hard`, `clean -f`, `checkout -- .`, `branch -D`, `rm -r` fora de pastas descartáveis, `find -delete`, `shred`, escrita em arquivo de governança, SQL destrutivo, volumes do Docker, hosts de produção, comando gigante |
| `guarda_escrita.py` | PreToolUse (Edit/Write) | barra **antes de gravar**: caminhos protegidos (symlink resolvido), segredos no texto novo, `[[padroes]]` em modo bloqueio; pede confirmação em `alicerce.toml`, `.alicerce/` e `.claude/settings*.json` |
| `pos_edicao.py` | PostToolUse (Edit/Write) | roda o formatador da extensão **sem shell** (só dentro do projeto) e devolve avisos de `[[padroes]]` em modo aviso (só sobre o texto novo) |
| `inicio_sessao.py` | SessionStart | branch, mudanças, estado do gate, aviso de branch protegida e de configuração ausente (contados do disco); registra o HEAD do início da sessão |
| `portao_ao_parar.py` | Stop | se há mudanças, ou commits da sessão, não verificados pelo gate: avisa ou devolve ao agente (`ao_parar = "exigir"`); `stop_hook_active` evita laço |

Todos falham abertos (entrada ilegível não trava o trabalho), saem cedo quando não se aplicam e dizem o caminho seguro na mensagem. Cada regra tem teste em `testes/test_hooks.py`.

## A ferramenta alicerce.py

Um arquivo, só biblioteca padrão, usado pelos hooks, pelas skills, pelo git hook e pelo CI:

| Subcomando | Uso |
|---|---|
| `verificar` | roda as etapas do gate, acumula falhas, grava o carimbo de verificação |
| `estado` | diz se o último gate verde ainda vale para a árvore atual |
| `rotear` | diz quais revisores chamar para o diff (determinístico, auditável) |
| `segredos` | varre segredos nas linhas acrescentadas (mesma tabela do hook) |
| `validar-pack` | confere skills, agentes, regras, links, `[[referências]]` e hooks |
| `doutor` | confere configuração e ferramentas |
| `instalar` / `atualizar` | instala no projeto com lock de hashes: arquivo editado pela pessoa nunca é sobrescrito |

## Distribuição

O repositório é um **marketplace** com dois plugins:

- `alicerce`: o núcleo, autocontido (agentes, skills, hooks, ferramenta, regras, modelos, perfis);
- `alicerce-dominios`: opcional, com agentes e skills de domínios recorrentes.

As regras não são componente de plugin no Claude Code; por isso a instalação as copia para `.claude/rules/` do projeto, com o prefixo `alicerce-` e registro no lock.

## Estrutura do repositório

```
alicerce/
├── .claude-plugin/marketplace.json
├── plugins/
│   ├── alicerce/
│   │   ├── .claude-plugin/plugin.json
│   │   ├── agents/            16 agentes
│   │   ├── skills/            29 skills
│   │   ├── hooks/             hooks.json + 5 hooks em Python
│   │   ├── ferramentas/       alicerce.py
│   │   ├── referencias/       formato de achados, handoff, escada de imposição
│   │   ├── regras/            13 regras agnósticas
│   │   ├── modelos/           AGENTS.md, settings, governança, docs, git hooks, GitHub
│   │   └── perfis/            generico, python, node-ts, rust, go
│   └── alicerce-dominios/     4 agentes, 5 skills
├── acoes/verificar/           ação composta do GitHub (gate único)
├── .github/workflows/         CI próprio + workflows reutilizáveis
├── exemplos/projeto-python/   projeto adotante, verificado no CI
├── testes/                    testes dos hooks e da ferramenta
└── docs/
```
