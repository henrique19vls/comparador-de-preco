"""Havan: busca Magento cujos resultados são renderizados por JavaScript (Playwright)."""
from urllib.parse import quote_plus

from bs4 import BeautifulSoup

import config
from filtros import converter_preco
from lojas.base import Anuncio, html_com_navegador

NOME = "Havan"
SELETOR = "li.product-item"


def buscar() -> list[Anuncio]:
    anuncios = []
    for termo in config.BUSCAS:
        html = html_com_navegador(f"https://www.havan.com.br/catalogsearch/result/?q={quote_plus(termo)}", SELETOR)
        for card in BeautifulSoup(html, "html.parser").select(SELETOR):
            link = card.select_one("a.product-item-link")
            preco_el = card.select_one("[data-price-type=finalPrice][data-price-amount]") or card.select_one("[data-price-amount]")
            preco = converter_preco(preco_el.get("data-price-amount")) if preco_el else None
            if preco is None:
                el = card.select_one(".price")
                preco = converter_preco(el.get_text()) if el else None
            if not (link and preco):
                continue
            url = link.get("href", "")
            anuncios.append(Anuncio(NOME, link.get_text(" ", strip=True), preco, url, url))
    return anuncios
