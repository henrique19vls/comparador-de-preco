import pytest

from filtros import converter_preco, deduplicar, titulo_valido
from lojas.base import Anuncio


@pytest.mark.parametrize("titulo, esperado", [
    ("PlayStation®5 Slim Digital 825GB – Pacote ASTRO BOT e Gran Turismo 7", True),
    ("Console Playstation 5 Slim Disk + Controle DualSense lacrado", True),
    ("Console Playstation 5 Sony Slim Digital 825Gb com Jogos Astro Bot e Gran Turismo 7", True),
    ("Playstation 5 Digital 825gb + Dualsense + Gran Turismo 7 E Astro Bot", True),
    ("Sony PlayStation 5 Edição Digital 825GB 1 Controle", True),
    ("PS5 CFI-2014 825GB", True),
    ("PlayStation®5 Pro", False),
    ("PS5 Fat CFI-1214A", False),
    ("Console PS5 CFI-1114 com leitor", False),
    ("Controle Sem Fio Sony DualSense, PlayStation 5", False),
    ("Jogo Grand Theft Auto VI Playstation 5", False),
    ("Tampa para Console PlayStation 5 Slim", False),
    ("Leitor Drive De Disco Console Ps5 Playstation 5 Slim", False),
    ("Óculos de Realidade Virtual Sony Playstation 5 VR2", False),
    ("Console Playstation 5 Slim + Returnal, 1TB - Open Boxx", False),
    ("PS5 Slim usado com 2 controles", False),
    ("Sony Playstation 3 Super Slim 500gb", False),
])
def test_titulo_valido(titulo, esperado):
    assert titulo_valido(titulo) == esperado


@pytest.mark.parametrize("texto, valor", [
    ("R$ 5.058,89", 5058.89), ("4.599", 4599.0), ("3899.9", 3899.9), (4461.03, 4461.03), ("", None),
])
def test_converter_preco(texto, valor):
    assert converter_preco(texto) == valor


def test_titulo_decodifica_entidades_html():
    assert Anuncio("X", "Ratchet &amp;amp; Clank", 1, "l", "1").titulo == "Ratchet & Clank"


def test_deduplicar_prefere_link_direto_ao_comparador():
    direto = Anuncio("Amazon", "PlayStation 5 Slim Disk 1TB 1 Controle Branco Sony", 5319.90, "a", "X")
    zoom = Anuncio("Zoom", "Playstation 5 Slim 1TB", 5319.90, "z", "1", origem="Amazon", comparador=True)
    unicos, descartados = deduplicar([zoom, direto])
    assert unicos == [direto]
    assert descartados == [(zoom, direto)]


def test_deduplicar_mantem_mesma_oferta_de_lojas_diferentes():
    zoom_magalu = Anuncio("Zoom", "Playstation 5 Slim 1TB", 4783.08, "z", "2", origem="Magazine Luiza", comparador=True)
    kabum = Anuncio("Kabum", "Playstation 5 Slim 1TB", 4783.08, "k", "9")
    unicos, _ = deduplicar([zoom_magalu, kabum])
    assert len(unicos) == 2


def test_deduplicar_titulo_parecido_e_mesmo_preco_na_mesma_loja():
    a = Anuncio("Americanas", "Console PlayStation 5 Edição Digital 825GB 1 Controle Branco Sony", 4654.05, "a", "1")
    b = Anuncio("Americanas", "Console PlayStation 5 Edição Digital 825GB Branco Sony", 4654.05, "b", "2")
    c = Anuncio("Americanas", "Console PlayStation 5 Edição Digital 825GB Branco Sony", 4999.00, "c", "3")
    unicos, _ = deduplicar([a, b, c])
    assert {u.id for u in unicos} == {"1", "3"}


def test_apelidos_de_loja():
    zoom = Anuncio("Zoom", "Playstation 5 Slim 1TB", 4461.03, "z", "1", origem="KaBuM!", comparador=True)
    kabum = Anuncio("Kabum", "Playstation 5 Slim Digital 1TB Bundle", 4461.03, "k", "9")
    assert len(deduplicar([zoom, kabum])[0]) == 1
