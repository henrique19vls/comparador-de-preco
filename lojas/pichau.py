"""Pichau: a busca bloqueia requests (403), então usa Playwright."""
import re
from urllib.parse import quote

from bs4 import BeautifulSoup

import config
from filtros import converter_preco
from lojas.base import Anuncio, html_com_navegador

NOME = "Pichau"
SELETOR = "a[data-cy=list-product]"


def buscar() -> list[Anuncio]:
    anuncios = []
    for termo in config.BUSCAS:
        html = html_com_navegador(f"https://www.pichau.com.br/search?q={quote(termo)}", SELETOR)
        for card in BeautifulSoup(html, "html.parser").select(SELETOR):
            titulo = card.select_one("h2")
            texto = card.get_text(" | ", strip=True)
            m = re.search(r"R\$\s*([\d.,]+)\s*\|\s*À vista", texto)  # preço à vista no Pix
            if not (titulo and m):
                continue
            href = card["href"]
            anuncios.append(Anuncio(NOME, titulo.get_text(" ", strip=True), converter_preco(m.group(1)),
                                    "https://www.pichau.com.br" + href, href.strip("/")))
    return [a for a in anuncios if a.preco is not None]
