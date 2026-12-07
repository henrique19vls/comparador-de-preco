"""Kabum: API pública de catálogo usada pelo próprio site."""
import config
from filtros import converter_preco
from lojas.base import Anuncio, LojaBloqueada, get

NOME = "Kabum"
API = "https://servicespub.prod.api.aws.grupokabum.com.br/catalog/v2/products"


def buscar() -> list[Anuncio]:
    anuncios = []
    for termo in config.BUSCAS:
        r = get(API, params={"query": termo, "page_size": 100, "page_number": 1})
        if r.status_code != 200:
            raise LojaBloqueada(f"API respondeu HTTP {r.status_code}")
        for item in r.json().get("data", []):
            a = item.get("attributes", {})
            if not a.get("available", True) or a.get("is_openbox"):
                continue  # indisponível ou "open box" (não é novo)
            # preço à vista (Pix) quando houver; senão o preço cheio
            preco = converter_preco(a.get("price_with_discount") or a.get("price"))
            if preco is None:
                continue
            terceiro = bool(a.get("is_marketplace"))
            vendedor = (a.get("marketplace") or {}).get("seller_name") if terceiro else "KaBuM!"
            anuncios.append(Anuncio(NOME, a.get("title", ""), preco,
                                    f"https://www.kabum.com.br/produto/{item['id']}", str(item["id"]),
                                    vendedor=vendedor, terceiro=terceiro))
    return anuncios
