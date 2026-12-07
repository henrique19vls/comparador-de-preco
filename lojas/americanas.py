"""Americanas. Submarino saiu do ar e Shoptime redireciona para a Americanas, então
os três compartilham este módulo (mesmo catálogo e mesmos anúncios)."""
from lojas import faststore

NOME = "Americanas"


def buscar():
    return faststore.buscar(NOME, "https://www.americanas.com.br", ("americanas",))
