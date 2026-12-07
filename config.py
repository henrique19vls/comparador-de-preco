"""Configuração do comparador de preço.

Tudo o que você precisa mudar para acompanhar outro produto, outro preço ou outras
lojas está aqui. Os textos são comparados sem acento e sem diferenciar maiúsculas.
"""

# ------------------------------------------------------------------ produto
PRODUTO = "PS5 Slim"  # nome usado nas notificações

# Termos pesquisados em cada loja
BUSCAS = ["playstation 5 slim", "console playstation 5"]

# ------------------------------------------------------------------ preço (R$)
PRECO_MAXIMO = 4000.00  # notifica quando o preço for MENOR que isto
PRECO_MINIMO = 2000.00  # abaixo disto o anúncio é ignorado (acessório, jogo ou anúncio falso)

# ------------------------------------------------------------------ filtro de título
# Grafias equivalentes, unificadas antes de comparar títulos
SINONIMOS = {"playstation 5": "ps5", "playstation5": "ps5"}

# O título precisa ter PELO MENOS UM destes termos...
PALAVRAS_PRODUTO = ["ps5", "playstation 5", "playstation5"]
# ...e TODOS estes (vazio: aceita PS5 com ou sem "slim" no título; hoje só o Slim é vendido novo)
PALAVRAS_OBRIGATORIAS = []

# Exclusões sempre aplicadas (estado do produto, outras gerações, acessórios)
PALAVRAS_EXCLUIDAS = [
    "usado", "usada", "seminovo", "semi-novo", "semi novo", "recondicionado", "refurbished",
    "vitrine", "mostruario", "defeito", "retirada de pecas", "peca", "pecas",
    "ps4", "ps3", "ps2", "playstation 4", "playstation 3", "playstation 2", "pro",
    "fat",
    "capa", "suporte", "tampa", "tampas", "skin", "adesivo", "cooler", "ventoinha", "base",
    "carregador", "fonte", "cabo", "drive", "unidade de disco", "hd externo", "ssd",
    "headset", "fone", "volante", "portal", "psvr", "gift card", "cartao",
    "oculos", "realidade virtual", "vr", "vr2",
    "para ps5", "para playstation", "para console", "compativel",
]

# Expressões regulares sobre o título normalizado: PS5 antigo (modelos CFI-10xx a CFI-12xx)
# e "open box" (inclusive grafias como "Open Boxx")
REGEX_EXCLUIDOS = [r" cfi ?1[0-2]\d\d", r" open ?box"]

# Palavras que indicam acessório/jogo avulso. São excluídas, EXCETO quando o título
# parece ser do produto em si: contém um destes sinais (ex.: "PS5 825GB + DualSense").
SINAIS_DO_PRODUTO = ["console", "825gb", "825 gb", "1tb", "1 tb"]
PALAVRAS_EXCLUIDAS_SEM_SINAL = ["controle", "controles", "dualsense", "jogo", "jogos", "game", "games"]

# ------------------------------------------------------------------ lojas
# Nomes (como aparecem no resumo) das lojas que não devem ser consultadas.
# Ex.: ["Mercado Livre", "Magazine Luiza", "Casas Bahia"] para pular as que costumam bloquear.
LOJAS_DESATIVADAS = []

# Anúncios repetidos: mesma loja de origem + (mesmo ID, ou título parecido + mesmo preço)
SEMELHANCA_TITULO = 0.8  # fração das palavras do título mais curto presentes no outro
TOLERANCIA_PRECO = 1.00  # R$; diferença máxima para considerar "mesmo preço"

# Educação com as lojas
PAUSA_ENTRE_REQUISICOES = 3.0  # segundos
TIMEOUT = 30  # segundos
USER_AGENT = (
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
)

# ------------------------------------------------------------------ notificação
NTFY_SERVIDOR = "https://ntfy.sh"  # o tópico vem da variável de ambiente NTFY_TOPIC
MAX_NOTIFICACOES_POR_EXECUCAO = 5
ARQUIVO_ESTADO = "estado.json"
