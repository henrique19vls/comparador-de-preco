"""Carrefour: página de busca renderizada no servidor (requests)."""
import re
from urllib.parse import quote

from bs4 import BeautifulSoup

import config
from filtros import converter_preco
from lojas.base import Anuncio, obter_html, texto_da_pagina

NOME = "Carrefour"
SELETOR = "a[data-testid=search-product-card]"


def buscar() -> list[Anuncio]:
    anuncios = []
    for termo in config.BUSCAS:
        html = obter_html(f"https://www.carrefour.com.br/busca/{quote(termo)}", SELETOR)
        for card in BeautifulSoup(html, "html.parser").select(SELETOR):
            titulo = card.select_one("h2")
            preco = next((s for s in card.select("span") if s.get_text(strip=True).startswith("R$")), None)
            if not (titulo and preco):
                continue
            url = "https://www.carrefour.com.br" + card["href"]
            anuncios.append(Anuncio(NOME, titulo.get_text(" ", strip=True), converter_preco(preco.get_text()),
                                    url, card["href"].rsplit("-", 1)[-1]))
    return [a for a in anuncios if a.preco is not None]


def vendedor(anuncio: Anuncio):
    """A busca não mostra o vendedor; a página do produto diz 'Vendido e entregue por X'."""
    m = re.search(r"Vendido (?:e entregue )?por:?\s*([^\n]+)", texto_da_pagina(anuncio.link))
    if not m:
        return None, None
    nome = m.group(1).strip()
    return nome, "carrefour" not in nome.lower()
