"""Casas Bahia: página de busca (DOM com JSON-LD como reserva)."""
from bs4 import BeautifulSoup

import config

from filtros import converter_preco
from lojas.base import Anuncio, obter_html, produtos_jsonld

NOME = "Casas Bahia"
URL = "https://www.casasbahia.com.br/{}/b"
SELETOR = '[data-testid="product-card"], script[type="application/ld+json"]'


def buscar() -> list[Anuncio]:
    html = obter_html(URL.format(config.BUSCAS[0].replace(" ", "-")), SELETOR)
    anuncios = []
    for card in BeautifulSoup(html, "html.parser").select('[data-testid="product-card"]'):
        link = card.select_one("a[href]")
        titulo = card.select_one("h3, [data-testid='product-card-title']")
        preco = card.select_one("[data-testid='product-price-value'], [data-testid='product-card-price']")
        if link and titulo and preco:
            url = link["href"] if link["href"].startswith("http") else "https://www.casasbahia.com.br" + link["href"]
            anuncios.append(Anuncio(NOME, titulo.get_text(strip=True), converter_preco(preco.get_text()), url, url.split("?")[0]))
    if not anuncios:
        anuncios = [Anuncio(NOME, p["titulo"], converter_preco(p["preco"]), p["link"], p["link"])
                    for p in produtos_jsonld(html)]
    return [a for a in anuncios if a.preco is not None]
