---
name: preparando-pr
description: Prepara commits em Conventional Commits e abre um pull request em rascunho com título padronizado e corpo estruturado (resumo, mudanças, como testar, riscos, verificação com comandos, achados e checklist). Use quando a pessoa pede para commitar, abrir PR ou entregar o trabalho, e ao fim das skills de orquestração.
disable-model-invocation: true
argument-hint: "[base]"
---

# Preparando o PR

## Antes

1. `git status`, `git diff --stat <base>...HEAD`, `git log --oneline <base>..HEAD`, `gh auth status`.
2. Confirme a base (`[projeto].branch_principal` do `alicerce.toml` ou a de integração do projeto) e que você **não** está numa branch protegida.
3. Skill `verificando-pronto`, se ainda não rodou depois da última mudança.

## Commits

`<tipo>(<escopo>): <resumo no imperativo, minúsculo, sem ponto>`. Tipos: `feat`, `fix`, `docs`, `refactor`, `perf`, `test`, `build`, `ci`, `chore`, `revert`. Incompatível: `!` depois do tipo e rodapé `BREAKING CHANGE:`. Um commit, uma mudança lógica. Trabalho de IA leva o trailer `Co-Authored-By:` que o ambiente indicar; a pessoa que abre o PR continua responsável pelo conteúdo.

Nunca: `--no-verify`, force push em branch compartilhada, segredo no corpo, rebase interativo.

## PR

`gh pr create --draft --base <base> --title "<título>" --body-file <arquivo>`, com o corpo no modelo `.github/pull_request_template.md` do projeto (instalado pelo alicerce):

- **Resumo:** 2 a 4 frases sobre o efeito, não a repetição do título.
- **Mudanças principais.**
- **Como testar:** passos verificáveis.
- **Riscos e impactos:** marque as superfícies sensíveis tocadas (dados, permissões, contratos, mensageria, migração, configuração).
- **Verificação:** o relato da `verificando-pronto`.
- **Achados da revisão:** confirmados e corrigidos; "Não provado" com resposta para cada um.
- **Fora de escopo e decisões pendentes.**

Ofereça anexar o plano da branch num bloco `<details>` só se a pessoa aprovar. Abra em rascunho por padrão; marcar como pronto, aprovar e fazer merge são decisões humanas.
