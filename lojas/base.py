"""Peças comuns às lojas: modelo de anúncio, HTTP educado e Playwright sob demanda."""
import html
import json
import logging
import time
from dataclasses import dataclass
from typing import Optional

import requests
from bs4 import BeautifulSoup

import config

log = logging.getLogger("monitor")


class LojaBloqueada(Exception):
    """A loja recusou o acesso (403, captcha, verificação anti-robô)."""


@dataclass
class Anuncio:
    loja: str
    titulo: str
    preco: float
    link: str
    id: str  # identificador estável dentro da loja (sku, asin, url)
    origem: str = ""  # loja onde a oferta está de fato (difere de `loja` em comparadores como o Zoom)
    comparador: bool = False  # link aponta para o comparador, não para a loja
    vendedor: Optional[str] = None  # nome do vendedor, nos marketplaces
    terceiro: Optional[bool] = None  # True = vendedor parceiro; False = a própria loja; None = não informado

    def __post_init__(self):
        self.origem = self.origem or self.loja
        self.titulo = html.unescape(html.unescape(self.titulo)).strip()  # algumas lojas escapam duas vezes ("&amp;amp;")

    @property
    def chave(self) -> str:
        return f"{self.loja}:{self.id}"


_sessao = requests.Session()
_sessao.headers.update({
    "User-Agent": config.USER_AGENT,
    "Accept-Language": "pt-BR,pt;q=0.9,en;q=0.5",
    "Accept": "text/html,application/xhtml+xml,application/json;q=0.9,*/*;q=0.8",
})
_ultima_requisicao = 0.0


def pausar():
    global _ultima_requisicao
    espera = config.PAUSA_ENTRE_REQUISICOES - (time.monotonic() - _ultima_requisicao)
    if espera > 0:
        time.sleep(espera)
    _ultima_requisicao = time.monotonic()


def get(url, **kwargs) -> requests.Response:
    pausar()
    r = _sessao.get(url, timeout=config.TIMEOUT, **kwargs)
    if "charset" not in r.headers.get("content-type", ""):
        r.encoding = "utf-8"  # sem charset o requests assume latin-1 e estraga os acentos
    return r


def parece_bloqueio(status: int, html: str, url_final: str = "") -> bool:
    baixo = html[:200000].lower()
    return (
        status in (403, 429, 503)
        or "captcha" in url_final.lower()
        or "account-verification" in url_final
        or "validatecaptcha" in baixo
        or "não é possível acessar a página" in baixo
        or "access denied" in baixo
    )


# ---------------------------------------------------------------- Playwright
_pw = None
_navegador = None


def html_com_navegador(url: str, esperar_seletor: str | None = None, capturar_json: str | None = None):
    """Abre a página num Chromium headless e devolve o HTML renderizado.

    Com `capturar_json`, devolve (html, respostas): os JSON que a própria página
    carregou de URLs contendo esse trecho (ex.: a busca GraphQL das lojas VTEX).
    """
    global _pw, _navegador
    from playwright.sync_api import sync_playwright, TimeoutError as PwTimeout

    if _navegador is None:
        _pw = sync_playwright().start()
        _navegador = _pw.chromium.launch(headless=True)
    pausar()
    ctx = _navegador.new_context(locale="pt-BR", user_agent=config.USER_AGENT,
                                 viewport={"width": 1366, "height": 900})
    capturadas = []
    try:
        pagina = ctx.new_page()
        if capturar_json:
            pagina.on("response", lambda r: capturadas.append(r) if capturar_json in r.url else None)
        resp = pagina.goto(url, wait_until="domcontentloaded", timeout=config.TIMEOUT * 2000)
        if esperar_seletor:
            for tentativa in range(2):  # às vezes a página vem sem produtos; recarrega uma vez
                try:
                    pagina.wait_for_selector(esperar_seletor, timeout=20000)
                    break
                except PwTimeout:
                    if tentativa == 0:
                        pausar()
                        resp = pagina.reload(wait_until="domcontentloaded", timeout=config.TIMEOUT * 2000) or resp
        else:
            pagina.wait_for_timeout(5000)
        html = pagina.content()
        if parece_bloqueio(resp.status if resp else 0, html, pagina.url):
            raise LojaBloqueada(f"bloqueado no navegador (HTTP {resp.status if resp else '?'}, {pagina.url[:80]})")
        if capturar_json is None:
            return html
        respostas = []
        for r in capturadas:
            try:
                respostas.append(r.json())
            except Exception:
                continue
        return html, respostas
    finally:
        ctx.close()


def fechar_navegador():
    global _pw, _navegador
    if _navegador is not None:
        _navegador.close()
        _pw.stop()
        _navegador = _pw = None


def obter_html(url: str, seletor: str, esperar_seletor: str | None = None) -> str:
    """requests + BeautifulSoup primeiro; se bloquear ou vier sem produtos, usa Playwright."""
    try:
        r = get(url)
        if not parece_bloqueio(r.status_code, r.text, r.url) and BeautifulSoup(r.text, "html.parser").select_one(seletor):
            return r.text
        log.info("  requests sem resultado (HTTP %s), tentando Playwright", r.status_code)
    except requests.RequestException as e:
        log.info("  requests falhou (%s), tentando Playwright", e)
    return html_com_navegador(url, esperar_seletor or seletor)


def texto_da_pagina(url: str) -> str:
    """Texto visível de uma página de produto (requests; Playwright se bloquear)."""
    try:
        r = get(url)
        if not parece_bloqueio(r.status_code, r.text, r.url):
            return BeautifulSoup(r.text, "html.parser").get_text("\n", strip=True)
    except requests.RequestException:
        pass
    return BeautifulSoup(html_com_navegador(url), "html.parser").get_text("\n", strip=True)


def produtos_jsonld(html: str) -> list[dict]:
    """Extrai produtos de blocos <script type="application/ld+json"> (fallback genérico)."""
    saida = []

    def visitar(o):
        if isinstance(o, list):
            for x in o:
                visitar(x)
        elif isinstance(o, dict):
            if o.get("@type") == "Product":
                ofertas = o.get("offers") or {}
                if isinstance(ofertas, list):
                    ofertas = ofertas[0] if ofertas else {}
                preco = ofertas.get("price") or ofertas.get("lowPrice")
                saida.append({"titulo": o.get("name", ""), "preco": preco,
                              "link": o.get("url") or ofertas.get("url", "")})
            for v in o.values():
                if isinstance(v, (list, dict)):
                    visitar(v)

    for s in BeautifulSoup(html, "html.parser").select('script[type="application/ld+json"]'):
        try:
            visitar(json.loads(s.string or ""))
        except (json.JSONDecodeError, TypeError):
            continue
    return saida
