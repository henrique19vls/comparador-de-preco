"""Comparador de preço: monitora um produto (configurado em config.py) em lojas brasileiras.

Uso:
    python main.py           # execução normal (notifica ofertas e atualiza estado.json)
    python main.py --teste   # mostra o que achou em cada loja e envia uma notificação de teste
"""
import argparse
import logging
import os
import sys

import config
import estado as est
import notificador
from filtros import deduplicar, preco_valido, titulo_valido
from lojas import LOJAS
from lojas.base import LojaBloqueada, fechar_navegador

log = logging.getLogger("monitor")
MODULOS = {loja.NOME: loja for loja in LOJAS}
ATIVAS = [loja for loja in LOJAS if loja.NOME not in config.LOJAS_DESATIVADAS]


def carregar_env(caminho=".env"):
    """Lê variáveis de um arquivo .env (se existir) sem sobrescrever as já definidas."""
    if not os.path.exists(caminho):
        return
    with open(caminho, encoding="utf-8") as f:
        for linha in f:
            linha = linha.strip()
            if linha and not linha.startswith("#") and "=" in linha:
                chave, valor = linha.split("=", 1)
                os.environ.setdefault(chave.strip(), valor.strip().strip('"').strip("'"))


def configurar_log():
    fmt = logging.Formatter("%(asctime)s %(levelname)s %(message)s", "%H:%M:%S")
    log.setLevel(logging.INFO)
    for h in (logging.StreamHandler(sys.stdout), logging.FileHandler("monitor.log", encoding="utf-8")):
        h.setFormatter(fmt)
        log.addHandler(h)


def coletar():
    """Consulta cada loja isoladamente e descarta repetidos. Retorna (anúncios válidos, resultado por loja)."""
    validos, resultado = [], {}
    for loja in ATIVAS:
        log.info("Consultando %s...", loja.NOME)
        try:
            brutos = loja.buscar()
        except LojaBloqueada as e:
            log.warning("%s: bloqueada (%s)", loja.NOME, e)
            resultado[loja.NOME] = {"ok": False, "erro": f"bloqueada: {e}"}
            continue
        except Exception as e:  # uma loja com problema não derruba as outras
            log.exception("%s: falhou", loja.NOME)
            resultado[loja.NOME] = {"ok": False, "erro": f"{type(e).__name__}: {e}"}
            continue

        unicos = {a.chave: a for a in brutos}
        if not unicos:  # uma busca real sempre traz algo: provável bloqueio ou página que mudou
            log.warning("%s: nenhum anúncio lido", loja.NOME)
            resultado[loja.NOME] = {"ok": False, "erro": "nenhum anúncio lido (bloqueio não detectado ou a página mudou)"}
            continue
        bons = [a for a in unicos.values() if titulo_valido(a.titulo) and preco_valido(a.preco)]
        validos += bons
        resultado[loja.NOME] = {"ok": True, "brutos": len(unicos), "antes": len(bons)}
        log.info("%s: %d anúncios lidos, %d válidos", loja.NOME, len(unicos), len(bons))

    validos, descartados = deduplicar(validos)
    for a, mantido in descartados:
        log.info("Repetido descartado: %s %s %s (igual a %s %s)", a.loja, notificador.formatar_preco(a.preco),
                 a.titulo[:50], mantido.loja, mantido.link)
    for nome, r in resultado.items():
        if r["ok"]:
            da_loja = sorted((a for a in validos if a.loja == nome), key=lambda a: a.preco)
            r.update(validos=len(da_loja), repetidos=r["antes"] - len(da_loja), anuncios=da_loja,
                     menor=da_loja[0] if da_loja else None)
    return validos, resultado


def completar_vendedor(anuncio):
    """Nos marketplaces cuja busca não informa o vendedor, consulta a página do produto."""
    modulo = MODULOS.get(anuncio.loja)
    if anuncio.terceiro is not None or not hasattr(modulo, "vendedor"):
        return
    try:
        anuncio.vendedor, anuncio.terceiro = modulo.vendedor(anuncio)
    except Exception as e:
        log.warning("%s: não deu para descobrir o vendedor (%s)", anuncio.loja, e)


def resumo(resultado: dict) -> str:
    linhas = []
    for nome, r in resultado.items():
        if r["ok"]:
            menor = notificador.formatar_preco(r["menor"].preco) if r["menor"] else "-"
            rep = f", {r['repetidos']} repetido(s) descartado(s)" if r["repetidos"] else ""
            linhas.append(f"OK    {nome}: {r['validos']} válidos (de {r['brutos']} lidos{rep}), menor {menor}")
        else:
            linhas.append(f"FALHA {nome}: {r['erro'][:150]}")
    return "\n".join(linhas)


def detalhar(resultado: dict):
    for nome, r in resultado.items():
        if not r["ok"] or not r["anuncios"]:
            continue
        print(f"\n--- {nome}")
        for a in r["anuncios"]:
            extras = [x for x in (f"origem: {a.origem}" if a.comparador else None,
                                  f"vendedor: {notificador.descrever_vendedor(a)}" if notificador.descrever_vendedor(a) else None) if x]
            print(f"    {notificador.formatar_preco(a.preco):>13}  {a.titulo[:85]}"
                  + (f"  [{'; '.join(extras)}]" if extras else "") + f"\n{'':18}{a.link}")


def escrever_resumo_actions(texto: str):
    caminho = os.environ.get("GITHUB_STEP_SUMMARY")
    if caminho:
        with open(caminho, "a", encoding="utf-8") as f:
            f.write(f"## Monitor {config.PRODUTO}\n\n```\n" + texto + "\n```\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--teste", action="store_true", help="roda uma vez, detalha por loja e envia notificação de teste")
    args = parser.parse_args()
    carregar_env()
    configurar_log()
    try:
        executar(args.teste)
    finally:
        fechar_navegador()


def executar(teste: bool):
    validos, resultado = coletar()
    if teste:  # mostra o vendedor do menor preço de cada loja
        for r in resultado.values():
            if r["ok"] and r["menor"]:
                completar_vendedor(r["menor"])
        detalhar(resultado)
    texto = resumo(resultado)
    print("\n===== Resumo por loja =====\n" + texto)
    escrever_resumo_actions(texto)
    menor = min(validos, key=lambda a: a.preco, default=None)

    if teste:
        msg = f"Monitor do {config.PRODUTO} funcionando.\n" + "\n".join(
            f"{n}: {'ok' if r['ok'] else 'falhou'}" for n, r in resultado.items())
        if menor:
            msg += f"\nMenor preço agora: {notificador.formatar_preco(menor.preco)} ({notificador.descrever_loja(menor)})"
        notificador.enviar(f"Teste do monitor {config.PRODUTO}", msg, link=menor.link if menor else None,
                           prioridade=3, tags=["white_check_mark"])
        log.info("Notificação de teste enviada.")
        return

    estado = est.carregar()
    enviados = 0
    for a in validos:
        est.atualizar_limite(estado, a)
    for a in sorted(validos, key=lambda a: a.preco):
        if enviados >= config.MAX_NOTIFICACOES_POR_EXECUCAO:
            break
        if est.deve_notificar(estado, a):
            completar_vendedor(a)
            notificador.avisar_oferta(a)
            est.registrar_notificacao(estado, a)
            enviados += 1
            log.info("Notificado: %s %s %s", a.loja, notificador.formatar_preco(a.preco), a.titulo[:60])
    est.salvar(estado)
    log.info("%d notificação(ões) enviada(s). Limite: abaixo de %s.", enviados,
             notificador.formatar_preco(config.PRECO_MAXIMO))
    if not any(r["ok"] for r in resultado.values()):
        sys.exit("Nenhuma loja respondeu.")


if __name__ == "__main__":
    main()
