# Changelog

Formato baseado em [Keep a Changelog](https://keepachangelog.com/pt-BR/1.1.0/); versões seguem [SemVer](https://semver.org/lang/pt-BR/).

## [Não lançado]

### Adicionado

- Skills de design no núcleo, para web, mobile e desktop: `revisando-acessibilidade` (WCAG 2.2 AA), `escrevendo-microcopy` (glossário do produto) e `cuidando-do-sistema-de-design` (tokens e catraca de valores soltos).

### Alterado

- `conferindo-fidelidade-visual` passa do plugin `alicerce-dominios` para o núcleo e ganha captura por plataforma (navegador, golden, snapshot, emulador, janela).
- A regra `interface-e-estado` carrega também em arquivos de interface mobile e desktop (`.dart`, `.swift`, `.kt`, `res/layout`, `.xaml`, `.qml` e pastas de telas).
- O agente `designer-produto` aponta para as skills de design.

## [0.1.0]

Primeira versão pública.

### Adicionado

- Plugin `alicerce`: 16 agentes, 25 skills (6 de orquestração), 5 hooks de proteção e verificação, 13 regras, 3 referências.
- Plugin `alicerce-dominios`: 4 agentes e 6 skills para privacidade, multi-tenant, APIs, integrações externas, IA no produto e fidelidade visual.
- Ferramenta `alicerce.py`: `verificar`, `estado`, `rotear`, `segredos`, `validar-pack`, `doutor`, `instalar`, `atualizar`.
- Perfis `generico`, `python`, `node-ts`, `rust`, `go`.
- Modelos de projeto: `AGENTS.md`, `CLAUDE.md`, settings, governança, spec, ADR, runbook, retomada, git hooks e CI.
- Ação `acoes/verificar` e workflows reutilizáveis de revisão por IA, regras de PR e segurança.
- Projeto de exemplo em Python.
