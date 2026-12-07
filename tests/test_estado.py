import estado as est
from lojas.base import Anuncio


def anuncio(preco, loja="Amazon", titulo="PlayStation 5 Slim Disk 1TB 1 Controle", id_="Q", **kw):
    return Anuncio(loja, titulo, preco, "link", id_, **kw)


def rodar(estado, a):
    """Simula uma execução para um anúncio; devolve True se notificou."""
    est.atualizar_limite(estado, a)
    if est.deve_notificar(estado, a):
        est.registrar_notificacao(estado, a)
        return True
    return False


def test_sequencia_de_precos():
    estado = {}
    sequencia = [(3900, True), (3900, False), (3950, False), (3800, True), (4100, False), (3990, True), (3990, False)]
    for preco, esperado in sequencia:
        assert rodar(estado, anuncio(preco)) == esperado, preco


def test_mesma_oferta_por_outro_link_nao_repete():
    estado = {}
    zoom = anuncio(3899.90, loja="Zoom", titulo="Playstation 5 Slim 1TB", id_="p9", origem="Amazon", comparador=True)
    assert rodar(estado, zoom)
    assert not rodar(estado, anuncio(3899.90))  # agora direto na Amazon, mesmo preço
    assert rodar(estado, anuncio(3799.90))  # caiu mais
    zoom.preco = 3799.90
    assert not rodar(estado, zoom)  # o Zoom de volta, no mesmo preço já avisado


def test_volta_a_avisar_depois_de_subir_mesmo_com_outro_link():
    estado = {}
    rodar(estado, anuncio(3899.90, loja="Zoom", titulo="Playstation 5 Slim 1TB", id_="p9", origem="Amazon", comparador=True))
    rodar(estado, anuncio(4100))  # subiu (visto direto na loja)
    assert rodar(estado, anuncio(3950))


def test_outra_loja_de_origem_e_outro_anuncio():
    estado = {}
    assert rodar(estado, anuncio(3799.90))
    assert rodar(estado, anuncio(3799.90, loja="Kabum", titulo="PlayStation 5 Slim Disk 1TB", id_="1"))
