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
    for de, para in config.SINONIMOS.items():
        t = t.replace(f" {de} ", f" {para} ")
    if not any(_contem(t, p) for p in config.PALAVRAS_PRODUTO):
        return False
    if not all(_contem(t, p) for p in config.PALAVRAS_OBRIGATORIAS):
        return False
    if any(_contem(t, p) for p in config.PALAVRAS_EXCLUIDAS):
        return False
    if any(re.search(r, t) for r in config.REGEX_EXCLUIDOS):
        return False
    if not any(_contem(t, p) for p in config.SINAIS_DO_PRODUTO) and any(_contem(t, p) for p in config.PALAVRAS_EXCLUIDAS_SEM_SINAL):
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


# ------------------------------------------------------------- anúncios repetidos
_APELIDOS_LOJA = {"magalu": "magazine luiza", "amazon com br": "amazon", "submarino": "americanas",
                  "shoptime": "americanas", "americanas com": "americanas", "kabum com br": "kabum"}
_PALAVRAS_NEUTRAS = {"console", "sony", "de", "da", "do", "com", "e", "o", "a", "the", "versao", "edicao", "edition"}


def normalizar_loja(nome: str) -> str:
    n = normalizar(nome).strip()
    return _APELIDOS_LOJA.get(n, n)


def _tokens(titulo: str) -> set[str]:
    t = normalizar(titulo)
    for de, para in config.SINONIMOS.items():
        t = t.replace(f" {de} ", f" {para} ")
    return set(t.split()) - _PALAVRAS_NEUTRAS


def titulos_parecidos(t1: str, t2: str) -> bool:
    """Títulos 'muito parecidos': quase todas as palavras do mais curto estão no mais longo."""
    a, b = _tokens(t1), _tokens(t2)
    if not a or not b:
        return False
    menor, maior = sorted((a, b), key=len)
    return len(menor & maior) / len(menor) >= config.SEMELHANCA_TITULO


def mesmo_anuncio(a, b) -> bool:
    """Mesma loja de origem e mesmo produto (mesmo ID, ou título muito parecido + mesmo preço)."""
    if normalizar_loja(a.origem) != normalizar_loja(b.origem):
        return False
    if a.loja == b.loja and a.id == b.id:
        return True
    return abs(a.preco - b.preco) <= config.TOLERANCIA_PRECO and titulos_parecidos(a.titulo, b.titulo)


def deduplicar(anuncios: list) -> tuple[list, list]:
    """Mantém um anúncio por produto, preferindo o link direto da loja ao do comparador.

    Retorna (únicos, [(descartado, mantido), ...])."""
    ordenados = sorted(anuncios, key=lambda a: (a.comparador, a.preco))
    unicos, descartados = [], []
    for a in ordenados:
        igual = next((u for u in unicos if mesmo_anuncio(a, u)), None)
        if igual is None:
            unicos.append(a)
        else:
            descartados.append((a, igual))
    return unicos, descartados
