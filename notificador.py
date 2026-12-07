"""Envio de push pelo ntfy.sh (o tópico vem da variável de ambiente NTFY_TOPIC)."""
import os

import requests

import config


def _topico() -> str:
    topico = os.environ.get("NTFY_TOPIC", "").strip()
    if not topico:
        raise RuntimeError("variável de ambiente NTFY_TOPIC não definida")
    return topico


def enviar(titulo: str, mensagem: str, link: str | None = None, prioridade: int = 4, tags=None):
    corpo = {"topic": _topico(), "title": titulo, "message": mensagem,
             "priority": prioridade, "tags": tags or ["video_game"]}
    if link:
        corpo["click"] = link
        corpo["actions"] = [{"action": "view", "label": "Abrir anúncio", "url": link}]
    r = requests.post(config.NTFY_SERVIDOR, json=corpo, timeout=config.TIMEOUT)
    r.raise_for_status()


def formatar_preco(valor: float) -> str:
    return "R$ " + f"{valor:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


def descrever_loja(anuncio) -> str:
    if anuncio.comparador and anuncio.origem != anuncio.loja:
        return f"{anuncio.origem} (via {anuncio.loja})"
    return anuncio.loja


def descrever_vendedor(anuncio) -> str | None:
    if anuncio.terceiro is None:
        return "não informado pelo comparador" if anuncio.comparador else None
    if anuncio.terceiro:
        return f"terceiro ({anuncio.vendedor})" if anuncio.vendedor else "terceiro"
    return "a própria loja"


def avisar_oferta(anuncio):
    linhas = [f"Loja: {descrever_loja(anuncio)}"]
    vendedor = descrever_vendedor(anuncio)
    if vendedor:
        linhas.append(f"Vendedor: {vendedor}")
    linhas += [anuncio.titulo, f"Preço: {formatar_preco(anuncio.preco)}", anuncio.link]
    enviar(
        f"{config.PRODUTO} por {formatar_preco(anuncio.preco)} na {anuncio.origem}",
        "\n".join(linhas),
        link=anuncio.link, prioridade=5, tags=["video_game", "moneybag"],
    )
