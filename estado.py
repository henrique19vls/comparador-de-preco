"""Controle anti-spam: último preço notificado por anúncio, em estado.json.

Regras: notifica um anúncio abaixo do limite se (a) nunca foi notificado,
(b) o preço caiu abaixo do último notificado, ou (c) ele havia subido acima
do limite e voltou a ficar abaixo.
"""
import json
import os
from datetime import datetime, timezone

import config


def carregar() -> dict:
    if not os.path.exists(config.ARQUIVO_ESTADO):
        return {}
    with open(config.ARQUIVO_ESTADO, encoding="utf-8") as f:
        return json.load(f)


def salvar(estado: dict):
    with open(config.ARQUIVO_ESTADO, "w", encoding="utf-8") as f:
        json.dump(estado, f, ensure_ascii=False, indent=2, sort_keys=True)
        f.write("\n")


def deve_notificar(estado: dict, anuncio) -> bool:
    if anuncio.preco >= config.PRECO_MAXIMO:
        return False
    anterior = estado.get(anuncio.chave)
    if anterior is None or not anterior.get("abaixo_do_limite"):
        return True
    return anuncio.preco < anterior["ultimo_preco_notificado"]


def registrar_notificacao(estado: dict, anuncio):
    estado[anuncio.chave] = {
        "loja": anuncio.loja,
        "titulo": anuncio.titulo,
        "link": anuncio.link,
        "ultimo_preco_notificado": anuncio.preco,
        "abaixo_do_limite": True,
        "notificado_em": datetime.now(timezone.utc).isoformat(timespec="seconds"),
    }


def atualizar_limite(estado: dict, anuncio):
    """Marca que o anúncio subiu acima do limite (para reavisar quando voltar a cair)."""
    anterior = estado.get(anuncio.chave)
    if anterior and anterior.get("abaixo_do_limite") and anuncio.preco >= config.PRECO_MAXIMO:
        anterior["abaixo_do_limite"] = False
