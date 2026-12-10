---
name: protegendo-dados-pessoais
description: Checklist prático de privacidade para quem implementa (minimização, logs, exclusão de conta, retenção, consentimento, terceiros, titular vulnerável e dado de teste), com os testes que provam cada item. Use ao criar campo, tabela, formulário, integração ou relatório que contenha dado pessoal, e antes de lançar funcionalidade que coleta dados. Para análise jurídica, chame o agente especialista-privacidade.
---

# Protegendo dados pessoais

Para cada dado pessoal novo:

- [ ] **Necessário** para a finalidade declarada? Se não, não colete.
- [ ] **Fora de log, erro, métrica e analytics** (tipo com representação mascarada; teste que captura o log de um fluxo e procura o dado).
- [ ] **Entra na exclusão de conta** (cascata, anonimização ou retenção legal explícita), com teste.
- [ ] **Retenção definida** e escrita, com a rotina que apaga ("indefinida" vale, se escrita e justificada).
- [ ] **Base legal** registrada; consentimento, quando for a base, com registro de quando e de quê.
- [ ] **Terceiros** que recebem o dado listados no aviso de privacidade.
- [ ] **Titular vulnerável** (criança, adolescente) tratado como caso padrão de teste, não exceção.
- [ ] **Acesso** pelo próprio titular (ver, corrigir, exportar, apagar) por um caminho que existe no produto.
- [ ] **Ambiente de teste sem dado real** (mascaramento reversível continua sendo dado pessoal); dados de teste fictícios e documentos de identidade inválidos por construção.
- [ ] **Identificadores nacionais** (CPF, CNPJ, SSN e similares) incluídos nos padrões de segredo do projeto (`[[segredos.padroes]]` no `alicerce.toml`) para que nunca entrem em código ou fixture.

Responda no formato: **norma → obrigação → onde o código cumpre (arquivo/função) → lacuna.**
