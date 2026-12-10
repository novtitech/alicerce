"""Regras puras de pedido: sem I/O, testáveis por tabela."""
from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal

CATALOGO: dict[str, Decimal] = {"cafe": Decimal("18.90"), "filtro": Decimal("7.50")}
DESCONTO_MAXIMO = Decimal("0.10")


class ErroDeDominio(Exception):
    def __init__(self, codigo: str, mensagem: str):
        super().__init__(mensagem)
        self.codigo = codigo


@dataclass(frozen=True)
class Item:
    produto: str
    quantidade: int


def calcular_total(itens: list[Item], desconto_pedido: Decimal = Decimal("0")) -> Decimal:
    if not itens:
        raise ErroDeDominio("PEDIDO-001", "O pedido precisa de pelo menos um item.")
    if not Decimal("0") <= desconto_pedido <= DESCONTO_MAXIMO:
        raise ErroDeDominio("PEDIDO-002", f"Desconto deve estar entre 0 e {DESCONTO_MAXIMO:.0%}.")
    total = Decimal("0")
    for item in itens:
        if item.produto not in CATALOGO:
            raise ErroDeDominio("PEDIDO-003", f"Produto desconhecido: {item.produto}.")
        if item.quantidade <= 0:
            raise ErroDeDominio("PEDIDO-004", "Quantidade deve ser positiva.")
        total += CATALOGO[item.produto] * item.quantidade
    return (total * (1 - desconto_pedido)).quantize(Decimal("0.01"))
