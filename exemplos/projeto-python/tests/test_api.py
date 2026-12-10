"""Falhas silenciosas: cada teste aqui protege algo que não quebraria o build."""
import unittest

from src.loja.api import Loja
from src.loja.autorizacao import Ator
from src.loja.dominio import ErroDeDominio

ANA = Ator("ana", "cliente")
BRUNO = Ator("bruno", "cliente")
ATENDENTE = Ator("equipe", "atendente")
PEDIDO = {"itens": [{"produto": "cafe", "quantidade": 2}]}


class Api(unittest.TestCase):
    def setUp(self):
        self.loja = Loja()

    def test_total_ignora_valor_do_cliente(self):
        pedido = self.loja.criar_pedido(ANA, "k1", {**PEDIDO, "total": "0.01"})
        self.assertEqual(pedido["total"], "37.80")

    def test_nao_le_pedido_de_outro_cliente(self):
        pedido = self.loja.criar_pedido(ANA, "k1", PEDIDO)
        with self.assertRaises(ErroDeDominio) as ctx:
            self.loja.ver_pedido(BRUNO, pedido["id"])
        self.assertEqual(ctx.exception.codigo, "PEDIDO-404")
        self.assertEqual(self.loja.ver_pedido(ATENDENTE, pedido["id"]), pedido)

    def test_mesma_resposta_para_inexistente_e_alheio(self):
        pedido = self.loja.criar_pedido(ANA, "k1", PEDIDO)
        respostas = []
        for pedido_id in (pedido["id"], "nao-existe"):
            with self.assertRaises(ErroDeDominio) as ctx:
                self.loja.ver_pedido(BRUNO, pedido_id)
            respostas.append((ctx.exception.codigo, str(ctx.exception)))
        self.assertEqual(respostas[0], respostas[1])

    def test_criar_pedido_e_idempotente(self):
        primeiro = self.loja.criar_pedido(ANA, "k1", PEDIDO)
        segundo = self.loja.criar_pedido(ANA, "k1", PEDIDO)
        self.assertEqual(primeiro, segundo)
        self.assertEqual(len(self.loja._pedidos), 1)

    def test_chave_de_idempotencia_e_por_cliente(self):
        a = self.loja.criar_pedido(ANA, "k1", PEDIDO)
        b = self.loja.criar_pedido(BRUNO, "k1", PEDIDO)
        self.assertNotEqual(a["id"], b["id"])
