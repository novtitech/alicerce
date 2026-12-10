# Regras e o que as impõe

Regra que só existe em texto depende de alguém lembrar dela. Esta tabela mostra **o que falha sozinho** quando cada regra é quebrada. As linhas "só revisão" ou "só texto" são candidatas à skill `corrigindo-recorrencia` quando o erro se repetir. O `curador-conhecimento` confere que cada mecanismo citado existe e roda.

| Regra | Escrita em | Imposta por |
|---|---|---|
| Sem evidência não há "pronto" | `.claude/rules/alicerce-00-invariantes.md` (1) | hook de parada (`[portao].ao_parar`) + gate no CI |
| Segredos fora do código | `alicerce-00-invariantes.md` (3) | hooks `guarda_escrita` e `guarda_bash`; `deny` do settings; `alicerce.py segredos` no CI |
| Branches protegidas só por PR | `alicerce-colaboracao-git.md` | hook `guarda_bash`; proteção de branch |
| Conventional Commits | `alicerce-colaboracao-git.md` | git hook `commit-msg`; job "Título do PR" |
| Formatação e lint | perfil em `alicerce.toml` | hook `pos_edicao`; etapas `formatar` e `lint` do gate |
| O servidor impõe as regras | `alicerce-servidor-impoe-regras.md` | só revisão (`guardiao-servidor`) |
| Autorização negativa testada | `alicerce-testes.md` | só revisão (`engenheiro-testes`) |
| <regra do projeto> | <arquivo (item)> | <teste nomeado · lint · job de CI · hook · deny · CODEOWNERS · só revisão (agente) · só texto> |
