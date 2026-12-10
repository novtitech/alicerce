---
paths:
  - "**/test/**"
  - "**/tests/**"
  - "**/testes/**"
  - "**/__tests__/**"
  - "**/*_test.*"
  - "**/*.test.*"
  - "**/*.spec.*"
  - "**/test_*.py"
  - "**/conftest.py"
---

# Testes

- Um teste só cobre um comportamento se **falharia sem a mudança**. Bug corrigido ganha o teste que falhava antes.
- Teste primeiro; veja-o falhar pelo motivo certo. O valor esperado sai do requisito, não do código.
- Teste comportamento, não implementação. Nome descreve o comportamento (`recusa_pedido_de_quem_nao_e_dono`).
- Caminho de erro tanto quanto o de sucesso.
- Determinismo: sem rede real, sem `sleep` como sincronização, sem depender de ordem; relógio controlado; diretórios e portas temporários.
- Integração contra dependências reais em containers efêmeros; mock só para o que é externo. Serviço exigido ausente no CI **falha**, não pula.
- Dados por builder; segredos de teste gerados aleatoriamente; credencial real nunca em teste.
- Nunca: `skip`/`ignore` sem issue e prazo, asserção apagada para passar, retry automático para esconder instabilidade.
- Falhas silenciosas têm teste obrigatório quando se aplicam: autorização negativa, isolamento entre donos, idempotência, nada sensível em log, dependência externa fora do ar.
