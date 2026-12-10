# Regras e o que as impõe

| Regra | Escrita em | Imposta por |
|---|---|---|
| Total recalculado no servidor | AGENTS.md (1) | padrão `total-vem-do-servidor` (bloqueio) + `test_total_ignora_valor_do_cliente` |
| Ninguém lê pedido de outro cliente | AGENTS.md (2) | `test_nao_le_pedido_de_outro_cliente` |
| Criar pedido é idempotente | AGENTS.md (3) | `test_criar_pedido_e_idempotente` |
| Sem `print` em `src/` | alicerce.toml | padrão `sem-print` (aviso) — candidato a lint quando o projeto adotar ruff |
