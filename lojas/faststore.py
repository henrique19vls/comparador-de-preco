"""Lojas na plataforma VTEX FastStore (Americanas, Fast Shop): lê a busca GraphQL
que a própria página de resultados carrega no navegador."""
from urllib.parse import quote_plus

import config
from lojas.base import Anuncio, html_com_navegador


def buscar(nome: str, base_url: str, nomes_da_loja: tuple[str, ...]) -> list[Anuncio]:
    anuncios = []
    for termo in config.BUSCAS:
        _, respostas = html_com_navegador(f"{base_url}/s?q={quote_plus(termo)}",
                                          esperar_seletor="[data-fs-product-card]", capturar_json="ManyProducts")
        for resp in respostas:
            edges = (((resp.get("data") or {}).get("search") or {}).get("products") or {}).get("edges") or []
            for e in edges:
                a = _anuncio(nome, base_url, nomes_da_loja, e.get("node") or {})
                if a:
                    anuncios.append(a)
    return anuncios


def _anuncio(nome, base_url, nomes_da_loja, n):
    ofertas = [o for o in (n.get("offers") or {}).get("offers", [])
               if o.get("availability", "").endswith("InStock") and o.get("price")]
    if not ofertas:
        return None
    oferta = min(ofertas, key=lambda o: o["price"])
    seller_id = (oferta.get("seller") or {}).get("identifier")
    vendedores = {s.get("sellerId"): s.get("sellerName") for s in n.get("sellers") or []}
    if n.get("seller"):
        vendedores.setdefault(n["seller"].get("sellerId"), n["seller"].get("sellerName"))
    vendedor = vendedores.get(seller_id) or ("" if seller_id == "1" else seller_id)
    propria = seller_id == "1" or any(x in (vendedor or "").lower() for x in nomes_da_loja)
    caminho = n.get("link") or f"/{n.get('slug', '')}/p"
    return Anuncio(nome, n.get("name", ""), float(oferta["price"]), base_url + caminho, str(n.get("sku") or n.get("id")),
                   vendedor=vendedor or nome, terceiro=not propria)
