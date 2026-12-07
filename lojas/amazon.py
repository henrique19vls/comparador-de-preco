"""Amazon Brasil: página de busca (requests, com Playwright como reserva)."""
from urllib.parse import quote_plus

from bs4 import BeautifulSoup

import config
from filtros import converter_preco
from lojas.base import Anuncio, obter_html

NOME = "Amazon"
SELETOR = 'div[data-component-type="s-search-result"]'


def buscar() -> list[Anuncio]:
    anuncios = []
    for termo in config.BUSCAS:
        html = obter_html(f"https://www.amazon.com.br/s?k={quote_plus(termo)}&i=videogames", SELETOR)
        for card in BeautifulSoup(html, "html.parser").select(SELETOR):
            asin = card.get("data-asin")
            titulo = card.select_one("h2")
            preco = card.select_one(".a-price:not(.a-text-price) .a-offscreen")
            if not (asin and titulo and preco):
                continue  # sem preço = indisponível
            anuncios.append(Anuncio(NOME, titulo.get_text(" ", strip=True), converter_preco(preco.get_text()),
                                    f"https://www.amazon.com.br/dp/{asin}", asin))
    return [a for a in anuncios if a.preco is not None]


def vendedor(anuncio: Anuncio):
    """A busca não mostra o vendedor; consulta a página do produto."""
    sel = "#sellerProfileTriggerId, [offer-display-feature-name='desktop-merchant-info'] .offer-display-feature-text-message"
    el = BeautifulSoup(obter_html(anuncio.link, sel), "html.parser").select_one(sel)
    if not el:
        return None, None
    nome = el.get_text(" ", strip=True)
    return nome, "amazon" not in nome.lower()
