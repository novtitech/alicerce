---
paths:
  - "**/Dockerfile*"
  - "**/*compose*.y*ml"
  - "**/k8s/**"
  - "**/helm/**"
  - "**/terraform/**"
  - "**/*.tf"
  - "**/infra/**"
  - "**/deploy/**"
  - "**/.env.example"
  - "**/runbooks/**"
---

# Operação e observabilidade

- Produção só com pedido explícito; descreva o comando antes de executá-lo.
- Configuração declarativa e versionada; segredo só no ambiente; `.env.example` com cada variável comentada e segredos vazios; padrão seguro.
- Healthcheck em todo serviço; imagem com versão fixa (digest quando possível); nada de `latest` em produção.
- Imagem construída uma vez e promovida depois do gate verde no mesmo commit; tag imutável `sha-<commit>`.
- Fila com dead-letter; re-drive só por script versionado.
- Todo alerta aponta para um runbook; alerta sem ação é ruído. Runbook vai do passo mais barato ao mais caro, cada um com o sinal que o identifica.
- Logs estruturados com identificador de rastreio; métricas de saturação, erro e latência; nada de segredo ou dado pessoal.
- Backup que nunca foi restaurado não é backup. Backup antes de migração em produção.
- Nunca dado real em ambiente de teste.
- Corrija com arquitetura, não com timeout maior: operação longa vira job assíncrono ou streaming.
