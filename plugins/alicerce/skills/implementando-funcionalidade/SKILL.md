---
name: implementando-funcionalidade
description: Método em seis fases para implementar uma funcionalidade numa única sessão (entender, planejar, teste primeiro, implementar, revisar e verificar, documentar e entregar) sem pular para o código antes da hora. Use quando a pessoa pede para implementar algo de tamanho pequeno ou médio diretamente na sessão; para conduzir com vários agentes, use orquestrando-feature.
---

# Implementando uma funcionalidade

Siga as fases em ordem. **Não escreva código de produção antes da fase 3.**

## 1. Entender

Leia o pedido ou a issue, `AGENTS.md`, a spec (se existir) e o código mais próximo. Para buscas amplas, delegue a um subagente de exploração e peça só as conclusões. Se a mudança altera API pública, convenção ou formato de configuração e não há ADR, **pare** e proponha uma (skill `registrando-decisao`).

## 2. Planejar

Escreva: arquivos a mudar, contratos afetados (`docs/governanca/contratos.md`) e como conferir cada um, testes a escrever e o que **não** será feito. Peça confirmação quando houver mais de uma abordagem razoável, com a sua recomendação.

## 3. Teste primeiro

Escreva o teste do comportamento e veja-o falhar **pelo motivo certo**. Inclua o caminho de erro.

## 4. Implementar

A menor mudança que faz o teste passar. Sem código comentado, sem `TODO` sem issue, sem depuração esquecida. Regras do caminho em `.claude/rules/`.

## 5. Revisar e verificar

1. Skill `verificando-pronto`.
2. Skill `avaliando-impacto`, se toca contrato consumido fora do diff.
3. Revisores pertinentes em paralelo (`python3 .alicerce/alicerce.py rotear`).
4. Corrija os achados confirmados; registre no PR os que decidiu não corrigir e por quê.

## 6. Documentar e entregar

Documentação no mesmo commit; Conventional Commits; skill `preparando-pr` quando a pessoa pedir o PR.
