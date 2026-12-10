---
name: auditando-seguranca
description: Faz uma auditoria de segurança completa do projeto ou de uma área, com inventário de superfícies, STRIDE por superfície, auditores em paralelo, cadeia de suprimentos, CI e repositório, validação dos achados e plano de correção. Use quando a pessoa pede auditoria de segurança, antes de lançar algo exposto à internet ou depois de mudanças grandes em autenticação, autorização ou isolamento de dados.
disable-model-invocation: true
argument-hint: "[área ou caminho; vazio = projeto inteiro]"
---

# Auditando segurança

Somente análise: **não corrija nada durante a auditoria.** Vulnerabilidade em código já publicado gera relatório **privado** (siga o `SECURITY.md`).

```
- [ ] 1. Inventário
- [ ] 2. STRIDE por superfície
- [ ] 3. auditor-seguranca por superfície, em paralelo
- [ ] 4. Cadeia de suprimentos
- [ ] 5. CI e repositório
- [ ] 6. Validação
- [ ] 7. Relatório e plano
```

## 1. Inventário

Superfícies (rotas, webhooks, CLIs, filas, jobs, painéis administrativos, recursos de IA com ferramentas), dados sensíveis (credenciais, dados pessoais, financeiros) e fronteiras de confiança (cliente ↔ servidor, serviço ↔ serviço, tenant ↔ tenant, usuário ↔ modelo de IA). Para mapear em projeto grande, delegue a um subagente de exploração e peça só a lista.

## 2. STRIDE

Uma linha por categoria aplicável em cada superfície (Spoofing, Tampering, Repudiation, Information disclosure, Denial of service, Elevation of privilege), com a mitigação existente ou a ausência dela, citando `arquivo:linha`.

## 3. Auditores em paralelo

Um `auditor-seguranca` por superfície (ou grupo pequeno de superfícies), numa única mensagem. Comece por isolamento entre donos/tenants e autorização: são a coluna vertebral.

## 4. Cadeia de suprimentos

`auditor-dependencias` sobre o projeto inteiro (não só o diff).

## 5. CI e repositório

Workflows (permissões, actions fixadas, interpolação de eventos, `pull_request_target`, segredos ao alcance de forks), proteção de branches, secret scanning, CODEOWNERS sobre governança. Skill `auditando-colaboracao` para os dados do GitHub.

## 6. Validação

Todos os achados Crítica/Alta/Média vão ao `validador-achados`.

## 7. Relatório

```markdown
## Auditoria de segurança: <escopo> — <data>
**Postura geral:** <3 a 5 frases>
| # | Severidade | OWASP / ASVS | Local | Achado | Vetor e impacto | Correção |
|---|---|---|---|---|---|---|
**STRIDE:** <tabela resumida>
**Plano:** Imediato (Crítica/Alta) · Curto prazo · Longo prazo (endurecimento, testes de propriedade, fuzzing)
**Não verificado:** …
```
