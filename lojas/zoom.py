"""Zoom (comparador): menor oferta de cada produto e a loja de origem ("Via Amazon").

Os links apontam para o Zoom; quando a mesma oferta aparece direto na loja,
o main.py descarta a do Zoom (ver deduplicar)."""
import re
from urllib.parse import quote

from bs4 import BeautifulSoup

import config
from filtros import converter_preco
from lojas.base import Anuncio, obter_html

NOME = "Zoom"
SELETOR = "[data-testid=product-card]"


def buscar() -> list[Anuncio]:
    anuncios = []
    for termo in config.BUSCAS:
        html = obter_html(f"https://www.zoom.com.br/search?q={quote(termo)}", SELETOR)
        for card in BeautifulSoup(html, "html.parser").select(SELETOR):
            titulo = card.select_one("[data-testid='product-card::name']")
            link = card.select_one("a[data-testid='product-card::card']")
            texto = card.get_text(" | ", strip=True)
            preco = re.search(r"R\$\s*[\d.]+,\d\d", texto)
            via = re.search(r"Via ([^|]+)", texto)
            if not (titulo and link and preco):
                continue
            id_ = (card.get("aria-labelledby") or "").split("::")[0].replace("product-card-", "") or link["href"].split("?")[0]
            anuncios.append(Anuncio(NOME, titulo.get_text(" ", strip=True), converter_preco(preco.group(0)),
                                    "https://www.zoom.com.br" + link["href"].split("?")[0], id_,
                                    origem=via.group(1).strip() if via else "", comparador=True))
    return [a for a in anuncios if a.preco is not None]
