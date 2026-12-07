"""Configuração do monitor de preço do PS5 Slim."""

# Regras de preço (R$)
PRECO_MAXIMO = 4000.00  # notifica quando o preço for MENOR que isto
PRECO_MINIMO = 2000.00  # abaixo disto o anúncio é ignorado (acessório, jogo ou anúncio falso)

# Termos de busca usados nas lojas
BUSCAS = ["playstation 5 slim", "ps5 slim"]

# O título precisa ter PELO MENOS UM destes termos...
PALAVRAS_CONSOLE = ["ps5", "playstation 5", "playstation5"]
# ...e TODOS estes
PALAVRAS_OBRIGATORIAS = ["slim"]

# Exclusões sempre aplicadas (estado do produto, outras gerações, acessórios)
PALAVRAS_EXCLUIDAS = [
    "usado", "usada", "seminovo", "semi-novo", "semi novo", "recondicionado", "refurbished",
    "vitrine", "mostruario", "defeito", "retirada de pecas", "peca", "pecas",
    "ps4", "ps3", "ps2", "playstation 4", "playstation 3", "playstation 2", "pro",
    "capa", "suporte", "tampa", "tampas", "skin", "adesivo", "cooler", "ventoinha", "base",
    "carregador", "fonte", "cabo", "drive", "unidade de disco", "hd externo", "ssd",
    "headset", "fone", "volante", "portal", "psvr", "gift card", "cartao",
    "para ps5", "para playstation", "para console", "compativel",
]

# Palavras que indicam acessório/jogo avulso. São excluídas, EXCETO quando o título
# contém "console" (ex.: "Console PS5 Slim + Controle DualSense" ou "com Jogos").
PALAVRAS_EXCLUIDAS_SEM_CONSOLE = ["controle", "controles", "dualsense", "jogo", "jogos", "game", "games"]

# Educação com as lojas
PAUSA_ENTRE_REQUISICOES = 3.0  # segundos
TIMEOUT = 30  # segundos
USER_AGENT = (
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
)

# Notificação
NTFY_SERVIDOR = "https://ntfy.sh"
MAX_NOTIFICACOES_POR_EXECUCAO = 5
ARQUIVO_ESTADO = "estado.json"
