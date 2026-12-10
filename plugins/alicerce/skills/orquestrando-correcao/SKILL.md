---
name: orquestrando-correcao
description: Conduz a correção de um bug de ponta a ponta, reproduzindo com teste falhando antes de tocar no código, corrigindo a causa raiz, verificando, revisando a correção e checando se o erro é recorrente e merece subir de degrau. Use quando a pessoa reporta um bug, um teste quebrado em produção ou uma issue de defeito e quer a correção entregue.
disable-model-invocation: true
argument-hint: "<issue, sintoma ou teste falhando>"
---

# Orquestrando uma correção

```
reproduzir (teste falhando) → causa raiz → correção mínima → gate → revisão leve → recorrência? → PR
```

```
- [ ] 1. Reproduzido com teste falhando (ou classificado como não reproduzível)
- [ ] 2. Causa raiz em uma frase, com arquivo:linha
- [ ] 3. Correção mínima; o teste passa; o gate está verde
- [ ] 4. Revisão da correção validada
- [ ] 5. Recorrência avaliada
- [ ] 6. PR com evidência
```

## 1. Reproduzir

Skill `reproduzindo-bug`. Sem reprodução não há correção: se a classificação for UNCONFIRMED ou SKIPPED, pare e devolva à pessoa o relatório com o que falta (dados, acesso, ambiente).

Se o bug é de segurança em código publicado: não discuta em issue pública; siga o `SECURITY.md`.

## 2. Causa raiz

Escreva: "Quando `<entrada>`, o código faz `<errado>` porque `<causa>`", com `arquivo:linha`. Pergunte se o estado que disparou o sintoma é legítimo:
- legítimo → corrija onde quebrou;
- não deveria existir → corrija quem o produziu; um guard no ponto do sintoma só esconde o bug.

Depois de duas correções falhas com a mesma premissa, escreva a premissa numa frase e teste-a antes de tentar outra.

## 3. Corrigir

Menor mudança que faz o teste de reprodução passar pelo motivo certo. Corrija o padrão, não só a instância: procure (`rg`) outros lugares com a mesma causa e trate-os, ou registre-os. Skill `verificando-pronto`.

## 4. Revisão leve

Delegue em paralelo ao `revisor-codigo` e ao `engenheiro-testes` (modo análise), mais os revisores que `python3 .alicerce/alicerce.py rotear` indicar. Achados Crítica/Alta vão ao `validador-achados`.

## 5. Recorrência

Procure ocorrências anteriores da mesma classe de erro (`git log -S`, `git log --grep`, issues, comentários de revisão). Se houver duas ou mais, aplique a skill `corrigindo-recorrencia` (em PR separado se a checagem for grande). Com uma só, registre no PR e pare.

Proponha também o **sinal barato** que teria mostrado o problema mais cedo (log, métrica, alerta, asserção).

## 6. Entrega

Skill `preparando-pr` com tipo `fix`. O corpo traz: sintoma, causa raiz, teste que falhava (saída antes e depois), escopo da correção, recorrência e sinal proposto.
