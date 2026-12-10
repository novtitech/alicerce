# 0001. Distribuir como plugin; regras copiadas para o projeto

**Status:** aceita

## Contexto

Cada projeto mantinha cópias divergentes de agentes, skills e hooks. O Claude Code distribui agentes, skills e hooks por plugin e marketplace, com atualização centralizada. Regras (`.claude/rules/`) não são componente de plugin.

## Decisão

- Agentes, skills e hooks vão no plugin `alicerce` (e `alicerce-dominios`), publicados pelo marketplace deste repositório.
- Regras, referências, a ferramenta e os modelos são **copiados** para o projeto pelo instalador, com prefixo `alicerce-` nas regras e um lock de hashes.
- `atualizar` só sobrescreve o que o projeto não editou.

## Alternativas

- Tudo copiado: sem atualização centralizada; volta à divergência.
- Regras dentro de skills: carregam só quando a skill é chamada, não por caminho.
- Submódulo git: atrito alto e não integra com o `/plugin`.

## Consequências

- Duas formas de atualização (plugin e `atualizar`); documentadas em [adocao.md](../adocao.md).
- O projeto pode editar regras localmente sem perder a atualização das demais.
- A ferramenta versionada no projeto permite que CI e git hooks funcionem sem o plugin.
