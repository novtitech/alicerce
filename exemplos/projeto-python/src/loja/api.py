"""Fronteira chamada pelo cliente. O cliente é não confiável."""
from __future__ import annotations

from decimal import Decimal

from src.loja.autorizacao import Ator, pode_ver_pedido
from src.loja.dominio import ErroDeDominio, Item, calcular_total


class Loja:
    def __init__(self) -> None:
        self._pedidos: dict[str, dict] = {}
        self._por_chave: dict[tuple[str, str], str] = {}

    def criar_pedido(self, ator: Ator, chave_idempotencia: str, dados: dict) -> dict:
        """`dados` traz itens e desconto pedido; qualquer total enviado pelo cliente é ignorado."""
        existente = self._por_chave.get((ator.cliente_id, chave_idempotencia))
        if existente:
            return self._pedidos[existente]
        itens = [Item(str(i["produto"]), int(i["quantidade"])) for i in dados.get("itens", [])]
        total = calcular_total(itens, Decimal(str(dados.get("desconto", "0"))))
        pedido_id = f"p{len(self._pedidos) + 1}"
        pedido = {"id": pedido_id, "cliente": ator.cliente_id, "total": str(total)}
        self._pedidos[pedido_id] = pedido
        self._por_chave[(ator.cliente_id, chave_idempotencia)] = pedido_id
        return pedido

    def ver_pedido(self, ator: Ator, pedido_id: str) -> dict:
        pedido = self._pedidos.get(pedido_id)
        # Mesma resposta para "não existe" e "não é seu": não revela a existência de pedidos alheios.
        if pedido is None or not pode_ver_pedido(ator, pedido["cliente"]):
            raise ErroDeDominio("PEDIDO-404", "Pedido não encontrado.")
        return pedido
