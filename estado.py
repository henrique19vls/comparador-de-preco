"""Controle anti-spam: último preço notificado por anúncio, em estado.json.

Regras: notifica um anúncio abaixo do limite se (a) nunca foi notificado,
(b) o preço caiu abaixo do último notificado, ou (c) ele havia subido acima
do limite e voltou a ficar abaixo. A mesma oferta vista por outro link (ex.: antes
pelo Zoom, agora direto na loja) conta como o mesmo anúncio, então não avisa de novo.
"""
import json
import os
from datetime import datetime, timezone

import config
from filtros import normalizar_loja, titulos_parecidos


def carregar() -> dict:
    if not os.path.exists(config.ARQUIVO_ESTADO):
        return {}
    with open(config.ARQUIVO_ESTADO, encoding="utf-8") as f:
        return json.load(f)


def salvar(estado: dict):
    with open(config.ARQUIVO_ESTADO, "w", encoding="utf-8") as f:
        json.dump(estado, f, ensure_ascii=False, indent=2, sort_keys=True)
        f.write("\n")


def _registros_do_mesmo_anuncio(estado: dict, anuncio) -> list[dict]:
    """Registros pela mesma chave ou da mesma loja de origem com título parecido
    (a mesma oferta vista por outro link, ex.: antes pelo Zoom e agora direto na loja)."""
    achados = []
    for chave, reg in estado.items():
        if chave == anuncio.chave or (
                normalizar_loja(reg.get("origem") or reg["loja"]) == normalizar_loja(anuncio.origem)
                and titulos_parecidos(reg["titulo"], anuncio.titulo)):
            achados.append(reg)
    return achados


def deve_notificar(estado: dict, anuncio) -> bool:
    if anuncio.preco >= config.PRECO_MAXIMO:
        return False
    avisados = [r for r in _registros_do_mesmo_anuncio(estado, anuncio) if r.get("abaixo_do_limite")]
    if not avisados:
        return True  # novo, ou voltou para baixo do limite depois de ter subido
    return anuncio.preco < min(r["ultimo_preco_notificado"] for r in avisados)


def registrar_notificacao(estado: dict, anuncio):
    estado[anuncio.chave] = {
        "loja": anuncio.loja,
        "origem": anuncio.origem,
        "titulo": anuncio.titulo,
        "link": anuncio.link,
        "ultimo_preco_notificado": anuncio.preco,
        "abaixo_do_limite": True,
        "notificado_em": datetime.now(timezone.utc).isoformat(timespec="seconds"),
    }


def atualizar_limite(estado: dict, anuncio):
    """Marca que o anúncio subiu acima do limite (para reavisar quando voltar a cair)."""
    if anuncio.preco >= config.PRECO_MAXIMO:
        for reg in _registros_do_mesmo_anuncio(estado, anuncio):
            reg["abaixo_do_limite"] = False
