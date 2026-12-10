# Contribuindo

Obrigado pelo interesse. Issues e PRs são bem-vindos; issues podem ser em inglês.

## Antes de abrir um PR

1. Abra uma issue para mudanças de comportamento (novo agente, nova skill, mudança de hook ou do `alicerce.toml`). Correções pequenas podem ir direto.
2. Trabalhe numa branch `tipo/descricao` (`feat/`, `fix/`, `docs/`, `chore/`).
3. Rode o gate do repositório:

   ```bash
   python3 plugins/alicerce/ferramentas/alicerce.py verificar
   ```

   Ele compila, roda os testes, valida os dois plugins e os links da documentação e, se houver `shellcheck`, os scripts shell.
4. Commits no formato Conventional Commits (`feat: ...`, `fix(hooks): ...`).
5. Mudança na ferramenta ou nos hooks vem com teste em `testes/`.
6. Mudança no `alicerce.toml` (chave nova, padrão novo) atualiza [docs/configuracao.md](docs/configuracao.md).
7. Decisão estruturante vem com ADR em [docs/decisoes/](docs/decisoes/).

## Escrevendo agentes e skills

Use a skill `criando-skill` ou siga o padrão existente:

- `description` em terceira pessoa, com "Use quando…" e "Não use para… (use X)".
- Agente: ferramentas mínimas, modelo pela escada (opus para julgamento, sonnet para trabalho focado, haiku para mecânico) e seção `## Saída`.
- Skill: `name` igual à pasta, corpo com menos de 500 linhas; detalhe em arquivos ao lado.
- Nada específico de uma stack no núcleo: stack entra pelo `alicerce.toml` e pelos perfis.
- Sem nomes de pessoas, clientes ou sistemas internos.

`validar-pack` confere a parte mecânica disso.

## Perfis

Um perfil novo (`plugins/alicerce/perfis/<stack>/`) traz `alicerce.toml` com as cinco etapas usuais e `revisao.md` com o checklist da linguagem. O teste `test_ferramenta` confere que todo perfil carrega.

## Revisão

Mudanças em `hooks/`, `ferramentas/`, `.github/` e `acoes/` pedem aprovação de um mantenedor ([CODEOWNERS](.github/CODEOWNERS)).
