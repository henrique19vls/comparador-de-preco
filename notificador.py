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


def avisar_oferta(anuncio):
    enviar(
        f"PS5 Slim por {formatar_preco(anuncio.preco)} na {anuncio.loja}",
        f"Loja: {anuncio.loja}\n{anuncio.titulo}\nPreço: {formatar_preco(anuncio.preco)}\n{anuncio.link}",
        link=anuncio.link, prioridade=5, tags=["video_game", "moneybag"],
    )
