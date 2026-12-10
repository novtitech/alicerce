# loja-exemplo

Exemplo mínimo de uma API de pedidos que adota o alicerce. Serve para mostrar o gate, as rotas de revisão, os padrões mecânicos e os testes de falhas silenciosas.

## Mapa

| Pasta | O que vive lá |
|---|---|
| `src/loja/dominio.py` | regras puras: preço, total, desconto |
| `src/loja/autorizacao.py` | quem pode o quê |
| `src/loja/api.py` | casos de uso chamados pelo cliente (fronteira) |
| `tests/` | testes, incluindo autorização negativa, isolamento e idempotência |

## Comandos

```bash
python3 ../../plugins/alicerce/ferramentas/alicerce.py verificar   # num projeto real: python3 .alicerce/alicerce.py verificar
python3 -m unittest discover -s tests -t .
```

## Regras do projeto

1. O cliente envia itens e quantidades; o total é sempre recalculado no servidor (imposto pelo padrão `total-vem-do-servidor`).
2. Todo pedido pertence a um cliente; ninguém lê pedido de outro (imposto por `tests/test_api.py::test_nao_le_pedido_de_outro_cliente`).
3. Criar pedido é idempotente pela chave enviada pelo cliente (imposto por `tests/test_api.py::test_criar_pedido_e_idempotente`).
