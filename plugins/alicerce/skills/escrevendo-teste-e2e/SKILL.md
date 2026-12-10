---
name: escrevendo-teste-e2e
description: Escreve testes ponta a ponta dos fluxos críticos com ambiente isolado e descartável, provedores externos falsos, seletores estáveis, espera por condição e artefatos de diagnóstico, integrando-os ao CI por filtro de caminhos. Use quando a pessoa pede teste e2e, de navegador, de API ponta a ponta ou de fluxo crítico, ou quando um bug só aparece com o sistema inteiro rodando.
argument-hint: "<fluxo crítico>"
---

# Escrevendo teste e2e

E2E é caro e instável por natureza: reserve-o para os **fluxos críticos** (no máximo ~5: cadastro/login, a ação principal do produto, pagamento, o que gera receita ou risco legal). O resto é integração.

## Ambiente

- **Isolado e descartável:** stack própria (compose ou equivalente) com portas próprias, sem herdar o `.env` de quem roda; banco recriado a cada execução.
- **Código do checkout**, não imagens antigas.
- **Provedores externos falsos** (e-mail capturado localmente, mock do provedor de mensagens ou pagamentos), determinísticos e versionados no repositório.
- **Conta de teste** criada pelo próprio teste pelos caminhos do produto (não por SQL à mão, que produz estado que o produto nunca produz).

## Escrita

1. Um teste por fluxo, com nome que descreve o resultado para o usuário.
2. Seletores estáveis: papel e nome acessível, `data-testid` só quando necessário. Nada de seletor por classe de estilo.
3. **Espere a condição, nunca o tempo** (`expect(...).toBeVisible()`, poll com prazo).
4. Verifique o efeito real (o e-mail chegou ao capturador, o registro existe pela API), não só a tela.
5. Caminho de erro do fluxo crítico também (pagamento recusado, sessão expirada).

## Diagnóstico

Ao falhar: capturas de tela, vídeo ou trace, e logs dos serviços como artefato do CI. Sem segredos nos artefatos.

## CI

Job próprio, disparado por filtro de caminhos que tocam o fluxo, mais execução noturna completa. Instabilidade → skill `investigando-teste-instavel`, nunca retry automático sem investigação.
