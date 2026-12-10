---
name: planejando-testes
description: Planeja os testes de uma iniciativa ou audita os de um módulo por risco, cobrindo a matriz comportamento × camada, as falhas silenciosas obrigatórias, os fluxos críticos de e2e, os dados de teste e o que entra no gate. Use ao começar uma funcionalidade com spec, ao revisar a cobertura de um módulo, antes de uma release ou quando a pessoa pergunta o que falta testar.
argument-hint: "<spec, módulo ou funcionalidade>"
---

# Planejando testes

Pergunta-guia: **que falha chegaria ao usuário sem que nenhum teste ficasse vermelho?** Para estratégia de projeto inteiro, delegue ao agente `especialista-qa`.

## 1. Liste comportamentos

Da spec ou do código: cada caso de uso com sucesso, erro e bordas. Inclua o que o usuário **não** pode fazer.

## 2. Matriz

| Comportamento | Camada | Teste (nome descreve o comportamento) | Existe? | Prioridade |
|---|---|---|---|---|

Camada: unitário (lógica pura) · integração com dependência real em container · contrato · componente · e2e (só fluxo crítico) · carga (com orçamento).

## 3. Falhas silenciosas obrigatórias

Marque as que se aplicam e garanta um teste para cada uma:

- [ ] Autorização negativa por papel (tabela de casos)
- [ ] Isolamento entre donos/tenants com dois donos reais
- [ ] Idempotência: mesma requisição N vezes em paralelo → 1 efeito (com barreira, sem `sleep`)
- [ ] Dependência externa fora do ar não derruba o fluxo principal
- [ ] Nada de segredo ou dado pessoal no log de um fluxo completo
- [ ] Paginação e ordenação estáveis
- [ ] Data e hora em fuso diferente do servidor
- [ ] Trilha de auditoria só por acréscimo (o UPDATE falha)
- [ ] Migração de ida e volta
- [ ] Exclusão de conta remove ou anonimiza o dado novo
- [ ] Estados de tela: carregando, vazio, erro, sem permissão

## 4. Dados e ambiente

Builders em vez de fixture gigante; segredos de teste gerados aleatoriamente; dublês determinísticos para serviços externos e IA; banco efêmero por execução; integração que falha (não pula) quando o serviço exigido falta no CI.

## 5. Gate

Diga em que etapa do `alicerce.toml` cada teste novo roda e se algum precisa de job próprio (e2e por filtro de caminhos, carga agendada).
