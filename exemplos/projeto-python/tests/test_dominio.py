import unittest
from decimal import Decimal

from src.loja.dominio import ErroDeDominio, Item, calcular_total


class CalcularTotal(unittest.TestCase):
    def test_tabela_de_casos(self):
        casos = [
            ([Item("cafe", 1)], "0", "18.90"),
            ([Item("cafe", 2), Item("filtro", 1)], "0", "45.30"),
            ([Item("cafe", 1)], "0.10", "17.01"),
        ]
        for itens, desconto, esperado in casos:
            with self.subTest(itens=itens, desconto=desconto):
                self.assertEqual(calcular_total(itens, Decimal(desconto)), Decimal(esperado))

    def test_erros_tem_codigo_estavel(self):
        casos = [([], "0", "PEDIDO-001"), ([Item("cafe", 1)], "0.5", "PEDIDO-002"),
                 ([Item("x", 1)], "0", "PEDIDO-003"), ([Item("cafe", 0)], "0", "PEDIDO-004")]
        for itens, desconto, codigo in casos:
            with self.subTest(codigo=codigo), self.assertRaises(ErroDeDominio) as ctx:
                calcular_total(itens, Decimal(desconto))
            self.assertEqual(ctx.exception.codigo, codigo)
