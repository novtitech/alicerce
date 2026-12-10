# Changelog

Formato baseado em [Keep a Changelog](https://keepachangelog.com/pt-BR/1.1.0/); versões seguem [SemVer](https://semver.org/lang/pt-BR/).

## [Não lançado]

## [0.2.0] - 2026-12-10

### Ao atualizar

- `versao_alicerce` do workflow de revisão por IA passa a exigir um SHA de 40 caracteres; tag ou branch é recusada. `alicerce.py atualizar` grava o SHA nos workflows do projeto.
- `[formatadores]` roda sem shell: comando com pipe, `;`, `&&` ou `$VAR` precisa virar script.
- Fixar o marketplace por SHA (`ref` em `extraKnownMarketplaces`) exige Claude Code 2.1.324 ou mais novo.
- Editar `alicerce.toml`, `.alicerce/` ou `.claude/settings*.json` passa a pedir confirmação.

### Segurança

- Revisão por IA no CI: modo de permissão `default` (no `auto`, padrão da `claude-code-action`, a allowlist não é barreira), token do job sem escrita, ambiente dos subprocessos limpo, leitura restrita ao workspace, comentário só com o relatório, pack e ferramenta fora do workspace e sem hooks, configuração do projeto lida da base. `versao_alicerce` passa a exigir SHA.
- Modelos de workflow citam o alicerce por SHA, preenchido pelo instalador (`--sha` ou HEAD do clone do pack).
- `settings.json` do modelo: marketplace fixado por SHA, confirmação para editar `alicerce.toml` e `.alicerce/`, mais caminhos de segredo negados, `git --output`, `git diff --no-index`, `git blame --contents` e `rg --pre` negados.
- Dependabot com `cooldown` de 7 dias.
- `alicerce.py segredos` e `rotear`: base que não existe é erro (exit 2), não "nenhum segredo"; base que começa com `-` é recusada; o diff é lido por hunk (uma linha `++ ` não cancela mais a varredura) e com o número real da linha; nomes não ASCII e arquivos novos não UTF-8 entram; mais formatos de segredo (`ASIA`, GitLab, npm, webhook do Slack, PGP, credencial em URL, `DB_PASSWORD=`, JSON e YAML); o escape `alicerce-ok` só vale como comentário.
- Ação `verificar`: em push, a varredura de segredos compara com o commit anterior (antes via só o que não estava commitado).
- Instalador não escreve através de links simbólicos e grava por arquivo temporário; `lock.json` ilegível para com mensagem.
- `estado` não confunde `.alicerce/estado_x` com a pasta de estado; o carimbo não é gravado se a árvore mudou durante a verificação.
- Configuração com tipo errado volta ao padrão com aviso (antes podia desligar a varredura ou derrubar o hook de escrita); glob inválido não derruba.
- `validar-pack`: link para fora do repositório, link simbólico, arquivo não UTF-8 e `hooks.json` malformado viram erro do relatório.
- `coletar.sh`: decide pelo código de saída do `gh` (antes "sem acesso" virava "sem proteção") e lê rulesets.
- Guarda de Bash reescrito: analisa cada comando simples depois de tirar invólucros (`sudo`, `env`, `timeout`, `xargs`, `nice`...) e entra em `bash -c`, `eval`, `$(...)`, crases, subshells, comando remoto do `ssh` e heredoc que alimenta shell, `ssh` ou cliente SQL; junta linhas continuadas com `\`. Passa a barrar escrita em segredo pelo shell (`echo >> .env`, `tee`, `cp`), leitura por outros meios (`python -c "open('.env')"`, globs, `~/.ssh`, `~/.aws`), despejo de ambiente (`export -p`), `git commit -n` agrupado, `core.hooksPath`, `HUSKY=0`/`SKIP=`, `push --all` e refspec com curinga, `gh -R ... pr merge`, `gh api -XDELETE` e `gh auth status -t`; `find -delete`, `shred` e `rm` via `xargs` pedem confirmação; pasta descartável é decidida pelo último componente e nunca por caminho absoluto; comando acima de 100 000 caracteres pede confirmação.
- Guarda de escrita resolve link simbólico (um link para `.env` é barrado) e usa a mesma tabela de caminhos de segredo do guarda de Bash. Escrever em `alicerce.toml`, `.alicerce/` ou `.claude/settings*.json` pede confirmação, pela ferramenta de edição ou pelo shell. Arquivo terminado em `.example`, `.sample`, `.template`, `.dist` ou `.pub` não é segredo.
- Formatador do pós-edição roda sem shell: nome de arquivo não vira comando, nem com `{arquivo}` entre aspas; arquivo fora do projeto ou link simbólico não é formatado.
- Portão ao parar: commit feito na sessão sem verificação completa do HEAD atual não passa mais como "árvore limpa" (o carimbo registra o HEAD e o início da sessão também).
- Hooks aceitam entrada com tipo inesperado sem quebrar.

### Adicionado

- Skills de design no núcleo, para web, mobile e desktop: `revisando-acessibilidade` (WCAG 2.2 AA), `escrevendo-microcopy` (glossário do produto) e `cuidando-do-sistema-de-design` (tokens e catraca de valores soltos).

### Corrigido

- Regras de PR: o título dos PRs do Dependabot não é mais recusado.
- `doutor` não avisa sobre a branch quando roda no CI.

### Alterado

- `[formatadores]` roda sem shell: comando com pipe, `;`, `&&` ou `$VAR` precisa virar script. Os perfis do pack não mudam.
- Autoria do pack em `plugin.json`, no marketplace e no README.
- O gate do próprio repositório pode ser disparado à mão (`workflow_dispatch`).
- `conferindo-fidelidade-visual` passa do plugin `alicerce-dominios` para o núcleo e ganha captura por plataforma (navegador, golden, snapshot, emulador, janela).
- A regra `interface-e-estado` carrega também em arquivos de interface mobile e desktop (`.dart`, `.swift`, `.kt`, `res/layout`, `.xaml`, `.qml` e pastas de telas).
- O agente `designer-produto` aponta para as skills de design.

## [0.1.0] - 2026-12-10

Primeira versão pública.

### Adicionado

- Plugin `alicerce`: 16 agentes, 25 skills (6 de orquestração), 5 hooks de proteção e verificação, 13 regras, 3 referências.
- Plugin `alicerce-dominios`: 4 agentes e 6 skills para privacidade, multi-tenant, APIs, integrações externas, IA no produto e fidelidade visual.
- Ferramenta `alicerce.py`: `verificar`, `estado`, `rotear`, `segredos`, `validar-pack`, `doutor`, `instalar`, `atualizar`.
- Perfis `generico`, `python`, `node-ts`, `rust`, `go`.
- Modelos de projeto: `AGENTS.md`, `CLAUDE.md`, settings, governança, spec, ADR, runbook, retomada, git hooks e CI.
- Ação `acoes/verificar` e workflows reutilizáveis de revisão por IA, regras de PR e segurança.
- Projeto de exemplo em Python.
