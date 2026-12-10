"""Quem pode o quê. Autorização no caso de uso, com o ator vindo do token verificado."""
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Ator:
    cliente_id: str
    papel: str  # "cliente" | "atendente"


def pode_ver_pedido(ator: Ator, dono_do_pedido: str) -> bool:
    return ator.papel == "atendente" or ator.cliente_id == dono_do_pedido
