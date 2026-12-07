"""Cada módulo de loja expõe NOME e buscar() -> list[Anuncio].

Opcional: vendedor(anuncio) -> (nome, terceiro), para marketplaces cuja busca não
informa o vendedor; só é chamado para anúncios que vão ser notificados.
"""
from lojas import (amazon, americanas, carrefour, casasbahia, fastshop, havan, kabum, magalu,
                   mercadolivre, pichau, terabyte, zoom)

# Loja 100 não foi incluída: não há loja online acessível com esse nome.
# Submarino e Shoptime: cobertos pelo módulo da Americanas (ver lojas/americanas.py).
# O Zoom (comparador) fica por último: suas ofertas repetidas são descartadas em favor das lojas.
LOJAS = [kabum, mercadolivre, magalu, casasbahia, amazon, havan,
         americanas, fastshop, carrefour, pichau, terabyte, zoom]
