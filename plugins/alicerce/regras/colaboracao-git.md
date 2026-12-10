# Colaboração e git

- Trabalhe sempre numa branch: `feat/`, `fix/`, `docs/`, `refactor/`, `perf/`, `test/`, `build/`, `ci/`, `chore/` a partir da branch de integração do projeto. Branches protegidas: `[projeto].branches_protegidas` no `alicerce.toml`.
- Commits em Conventional Commits, no imperativo e minúsculos, sem ponto final: `feat(pedidos): calcula frete por região`. Incompatível: `!` e rodapé `BREAKING CHANGE:`. Um commit, uma mudança lógica.
- Trabalho feito com IA leva o trailer `Co-Authored-By:` indicado pelo ambiente. Quem abre o PR responde pelo conteúdo.
- PR pequeno (idealmente < 400 linhas), em rascunho até a verificação, com o modelo preenchido. O título vira a mensagem do squash.
- Commit, push e PR só quando pedidos. Nunca: force push em branch compartilhada, `--no-verify`, rebase interativo, merge, aprovação.
- Ao revisar trabalho de outra pessoa, comente fatos verificáveis (`arquivo:linha`, comportamento, teste que falha), nunca a pessoa.
- Mudanças em governança (`.claude/`, `.github/`, `.alicerce/`, `AGENTS.md`, `CLAUDE.md`, `alicerce.toml`) passam por CODEOWNERS.
