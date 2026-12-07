"""Filtros de título e conversão de preço."""
import re
import unicodedata

import config


def normalizar(texto: str) -> str:
    texto = unicodedata.normalize("NFKD", texto).encode("ascii", "ignore").decode()
    texto = re.sub(r"[^a-z0-9]+", " ", texto.lower())
    return f" {texto.strip()} "


def _contem(titulo_norm: str, termo: str) -> bool:
    return normalizar(termo) in titulo_norm


def titulo_valido(titulo: str) -> bool:
    t = normalizar(titulo)
    t = t.replace("playstation5", "playstation 5")
    if not any(_contem(t, p) for p in config.PALAVRAS_CONSOLE):
        return False
    if not all(_contem(t, p) for p in config.PALAVRAS_OBRIGATORIAS):
        return False
    if any(_contem(t, p) for p in config.PALAVRAS_EXCLUIDAS):
        return False
    if any(re.search(r, t) for r in config.REGEX_EXCLUIDOS):
        return False
    if not any(_contem(t, p) for p in config.SINAIS_DE_CONSOLE) and any(_contem(t, p) for p in config.PALAVRAS_EXCLUIDAS_SEM_CONSOLE):
        return False
    return True


def preco_valido(preco: float | None) -> bool:
    return preco is not None and preco >= config.PRECO_MINIMO


def converter_preco(texto) -> float | None:
    """Converte 'R$ 3.899,90', '3899.9' ou 3899.9 em float."""
    if texto is None:
        return None
    if isinstance(texto, (int, float)):
        return float(texto)
    s = re.sub(r"[^0-9,.]", "", str(texto))
    if not s:
        return None
    if "," in s:  # formato brasileiro
        s = s.replace(".", "").replace(",", ".")
    elif s.count(".") > 1 or re.search(r"\.\d{3}$", s):
        s = s.replace(".", "")
    try:
        return float(s)
    except ValueError:
        return None
