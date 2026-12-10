---
name: adotando-alicerce
description: Instala e configura o alicerce num projeto, detectando a stack, escolhendo o perfil, instalando regras, modelos e a ferramenta com lock, preenchendo os comandos do gate no alicerce.toml, ativando git hooks e montando a tabela de imposição inicial. Use quando a pessoa quer adotar o alicerce, configurar o gate, ou quando o hook de início de sessão avisa que falta o alicerce.toml.
disable-model-invocation: true
argument-hint: "[perfil: generico | python | node-ts | rust | go]"
---

# Adotando o alicerce

O diretório base desta skill aparece quando ela é carregada; a ferramenta fica em `<base>/../../ferramentas/alicerce.py`. Abaixo, `ALICERCE` é esse caminho.

## 1. Detectar a stack

Procure manifestos (`package.json`, `pyproject.toml`, `Cargo.toml`, `go.mod`, `pom.xml`, `build.gradle*`, `Gemfile`, `composer.json`) e scripts existentes (`Makefile`, `justfile`, `package.json#scripts`, `tox.ini`, `noxfile.py`, CI atual). Escolha o perfil mais próximo; monorepo com várias stacks usa `generico` e etapas compostas.

## 2. Simular e instalar

```bash
python3 "$ALICERCE" instalar --destino . --perfil <perfil> --github --simular
python3 "$ALICERCE" instalar --destino . --perfil <perfil> --github
```
Nada existente é sobrescrito. Se `CLAUDE.md`, `AGENTS.md`, `.claude/settings.json` ou workflows já existem, a instalação os preserva: **proponha** a mesclagem à pessoa, mostrando o diff.

## 3. Ajustar o `alicerce.toml`

- `[etapas]`: troque os comandos do perfil pelos que o projeto **já usa** (o script do `package.json`, o alvo do `Makefile`). Um só gate para dev e CI.
- `[portao]`: `rapido` (segundos, para o pre-commit) e `completo`.
- `[projeto].branches_protegidas` e `branch_principal`.
- `[[revisao.rotas]]`: caminhos reais do projeto para segurança, arquitetura, dependências e documentação.
- `[[padroes]]`: só para erros que **já** aconteceram duas vezes.
Rode `python3 .alicerce/alicerce.py doutor` até ficar limpo e `python3 .alicerce/alicerce.py verificar` até ficar verde (ou até a pessoa decidir o que fazer com o que já estava vermelho).

## 4. Git hooks

`git config core.hooksPath .alicerce/git-hooks` (pre-commit roda o portão rápido; commit-msg confere Conventional Commits). Confirme com a pessoa antes: muda o comportamento do git para todos neste clone.

## 5. Tabela de imposição e contratos

Preencha `docs/governanca/imposicao.md` com as regras que o projeto já tem e o que as impõe hoje, e `docs/governanca/contratos.md` com os contratos públicos. Seja honesto: "só revisão" é uma resposta válida.

## 6. `AGENTS.md`

Preencha o mapa do repositório, os comandos e as regras numeradas curtas. `CLAUDE.md` só importa o `AGENTS.md`.

## 7. CI

Skill `configurando-ci`.

## Entrega

Liste o que foi instalado, o que foi preservado e precisa de mesclagem manual, o estado do gate e os próximos passos. Não faça commit sem pedido.
