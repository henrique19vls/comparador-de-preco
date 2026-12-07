"""Terabyte: página de busca renderizada no servidor (requests)."""
from urllib.parse import quote_plus

from bs4 import BeautifulSoup

import config
from filtros import converter_preco
from lojas.base import Anuncio, obter_html

NOME = "Terabyte"
SELETOR = ".product-item__box"


def buscar() -> list[Anuncio]:
    anuncios = []
    for termo in config.BUSCAS:
        html = obter_html(f"https://www.terabyteshop.com.br/busca?str={quote_plus(termo)}", SELETOR)
        for card in BeautifulSoup(html, "html.parser").select(SELETOR):
            link = card.select_one("a.product-item__name")
            preco = card.select_one(".product-item__new-price span")  # preço à vista no Pix
            if not (link and preco):
                continue  # sem preço = indisponível
            href = link["href"]
            id_ = href.split("/produto/")[-1].split("/")[0]
            anuncios.append(Anuncio(NOME, link.get("title") or link.get_text(" ", strip=True),
                                    converter_preco(preco.get_text()), "https://www.terabyteshop.com.br" + href, id_))
    return [a for a in anuncios if a.preco is not None]
