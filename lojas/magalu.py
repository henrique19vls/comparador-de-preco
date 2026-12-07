"""Magazine Luiza: página de busca (dados do Next.js, com JSON-LD/DOM como reserva)."""
import json

from bs4 import BeautifulSoup

import config

from filtros import converter_preco
from lojas.base import Anuncio, obter_html, produtos_jsonld

NOME = "Magazine Luiza"
URL = "https://www.magazineluiza.com.br/busca/{}/"
SELETOR = '[data-testid="product-card-container"], script#__NEXT_DATA__'


def buscar() -> list[Anuncio]:
    html = obter_html(URL.format(config.BUSCAS[0].replace(" ", "+")), SELETOR)
    sopa = BeautifulSoup(html, "html.parser")
    anuncios = []
    dados = sopa.select_one("script#__NEXT_DATA__")
    if dados:
        try:
            produtos = json.loads(dados.string)["props"]["pageProps"]["data"]["search"]["products"]
        except (KeyError, TypeError, json.JSONDecodeError):
            produtos = []
        for p in produtos:
            preco = converter_preco((p.get("price") or {}).get("bestPrice") or (p.get("price") or {}).get("price"))
            url = "https://www.magazineluiza.com.br/" + p.get("path", "").lstrip("/")
            if preco and p.get("available", True):
                anuncios.append(Anuncio(NOME, p.get("title", ""), preco, url, str(p.get("id") or url)))
    if not anuncios:
        for card in sopa.select('[data-testid="product-card-container"]'):
            titulo = card.select_one('[data-testid="product-title"]')
            preco = card.select_one('[data-testid="price-value"]')
            href = card.get("href") or ""
            if titulo and preco:
                url = href if href.startswith("http") else "https://www.magazineluiza.com.br" + href
                anuncios.append(Anuncio(NOME, titulo.get_text(strip=True), converter_preco(preco.get_text()), url, url))
    if not anuncios:
        anuncios = [Anuncio(NOME, p["titulo"], converter_preco(p["preco"]), p["link"], p["link"])
                    for p in produtos_jsonld(html)]
    return [a for a in anuncios if a.preco is not None]
