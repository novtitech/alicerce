---
name: preparando-release
description: Prepara uma release SemVer (versão calculada a partir dos commits, changelog no formato Keep a Changelog, gate, auditoria de dependências e PR de release), deixando a publicação para um humano. Use quando a pessoa pede para preparar, cortar ou montar uma versão nova.
disable-model-invocation: true
argument-hint: "[versão; vazio = calcular]"
---

# Preparando uma release

Esta skill **prepara**. Publicar (tag, release no GitHub, publicação em registro de pacotes, deploy) é decisão humana e fica fora dela.

```
- [ ] 1. Branch de integração atualizada e CI verde
- [ ] 2. Versão escolhida pela tabela
- [ ] 3. Branch release/<versão>
- [ ] 4. Versão atualizada nos manifestos
- [ ] 5. CHANGELOG
- [ ] 6. Gate completo + checagem de compatibilidade da stack (se houver)
- [ ] 7. auditor-dependencias sem Crítica
- [ ] 8. PR de release com o changelog no corpo
```

## Versão

```bash
git log "$(git describe --tags --abbrev=0 2>/dev/null || git rev-list --max-parents=0 HEAD)"..HEAD --format='%s'
```

| Commits desde a última tag | Versão |
|---|---|
| algum com `!` ou `BREAKING CHANGE` | major (minor enquanto estiver em 0.x) |
| algum `feat` | minor |
| só `fix`, `perf`, `docs`, `refactor`, `test`, `build`, `ci`, `chore` | patch |

## Changelog

Keep a Changelog. Seções nesta ordem, só as que tiverem itens: **Segurança**, **Incompatível** (com nota de migração), **Adicionado**, **Corrigido**, **Desempenho**, **Documentação**. Cada item cita o PR. Escreva para quem usa, não para quem fez.

## Depois do merge (lembre a pessoa)

Criar a tag e a release, publicar o pacote ou a imagem, e trazer a branch principal de volta para a de integração (se o projeto usa duas).
