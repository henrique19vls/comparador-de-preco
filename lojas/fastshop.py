"""Fast Shop (VTEX FastStore, com marketplace)."""
from lojas import faststore

NOME = "Fast Shop"


def buscar():
    return faststore.buscar(NOME, "https://site.fastshop.com.br", ("fast shop", "fastshop"))
