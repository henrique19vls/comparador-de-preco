"""Monitor de preço do PlayStation 5 Slim em lojas brasileiras.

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
from filtros import preco_valido, titulo_valido
from lojas import LOJAS
from lojas.base import LojaBloqueada, fechar_navegador

log = logging.getLogger("monitor")


def configurar_log():
    fmt = logging.Formatter("%(asctime)s %(levelname)s %(message)s", "%H:%M:%S")
    log.setLevel(logging.INFO)
    for h in (logging.StreamHandler(sys.stdout), logging.FileHandler("monitor.log", encoding="utf-8")):
        h.setFormatter(fmt)
        log.addHandler(h)


def coletar(detalhar: bool):
    """Consulta cada loja isoladamente. Retorna (anúncios válidos, resultado por loja)."""
    validos, resultado = [], {}
    for loja in LOJAS:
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
        bons = sorted((a for a in unicos.values() if titulo_valido(a.titulo) and preco_valido(a.preco)),
                      key=lambda a: a.preco)
        validos += bons
        resultado[loja.NOME] = {"ok": True, "brutos": len(unicos), "validos": len(bons),
                                "menor": bons[0] if bons else None}
        log.info("%s: %d anúncios lidos, %d válidos%s", loja.NOME, len(unicos), len(bons),
                 f", menor {notificador.formatar_preco(bons[0].preco)}" if bons else "")
        if detalhar:
            for a in bons:
                print(f"    {notificador.formatar_preco(a.preco):>13}  {a.titulo[:90]}\n{'':18}{a.link}")
    fechar_navegador()
    return validos, resultado


def resumo(resultado: dict) -> str:
    linhas = []
    for nome, r in resultado.items():
        if r["ok"]:
            menor = notificador.formatar_preco(r["menor"].preco) if r["menor"] else "-"
            linhas.append(f"OK    {nome}: {r['validos']} válidos (de {r['brutos']}), menor {menor}")
        else:
            linhas.append(f"FALHA {nome}: {r['erro'][:150]}")
    return "\n".join(linhas)


def escrever_resumo_actions(texto: str):
    caminho = os.environ.get("GITHUB_STEP_SUMMARY")
    if caminho:
        with open(caminho, "a", encoding="utf-8") as f:
            f.write("## Monitor PS5 Slim\n\n```\n" + texto + "\n```\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--teste", action="store_true", help="roda uma vez, detalha por loja e envia notificação de teste")
    args = parser.parse_args()
    configurar_log()

    validos, resultado = coletar(detalhar=args.teste)
    texto = resumo(resultado)
    print("\n===== Resumo por loja =====\n" + texto)
    escrever_resumo_actions(texto)
    menor = min(validos, key=lambda a: a.preco, default=None)

    if args.teste:
        msg = "Monitor do PS5 Slim funcionando.\n" + "\n".join(
            f"{n}: {'ok' if r['ok'] else 'falhou'}" for n, r in resultado.items())
        if menor:
            msg += f"\nMenor preço agora: {notificador.formatar_preco(menor.preco)} ({menor.loja})"
        notificador.enviar("Teste do monitor PS5 Slim", msg, link=menor.link if menor else None,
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
