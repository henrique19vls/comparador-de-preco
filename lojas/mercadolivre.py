"""Mercado Livre: a API pública de busca exige token desde 2025; usa a listagem HTML (só novos)."""
from bs4 import BeautifulSoup

import config

from filtros import converter_preco
from lojas.base import Anuncio, obter_html, produtos_jsonld

NOME = "Mercado Livre"
# _ITEM*CONDITION_2230284 = só produtos novos
URL = "https://lista.mercadolivre.com.br/{}_ITEM*CONDITION_2230284_NoIndex_True"
SELETOR = "li.ui-search-layout__item, div.poly-card"


def buscar() -> list[Anuncio]:
    html = obter_html(URL.format(config.BUSCAS[0].replace(" ", "-")), SELETOR)
    anuncios = []
    for card in BeautifulSoup(html, "html.parser").select(SELETOR):
        link = card.select_one("a.poly-component__title, h2 a, a.ui-search-link")
        inteiro = card.select_one(".poly-price__current .andes-money-amount__fraction, .andes-money-amount__fraction")
        if not (link and inteiro):
            continue
        centavos = card.select_one(".poly-price__current .andes-money-amount__cents")
        preco = converter_preco(inteiro.get_text() + ("," + centavos.get_text() if centavos else ""))
        url = link.get("href", "").split("#")[0]
        anuncios.append(Anuncio(NOME, link.get_text(" ", strip=True), preco, url, url.split("?")[0]))
    if not anuncios:
        anuncios = [Anuncio(NOME, p["titulo"], converter_preco(p["preco"]), p["link"], p["link"])
                    for p in produtos_jsonld(html)]
    return [a for a in anuncios if a.preco is not None]
