# Comparador de preço

Monitora o preço de um produto em várias lojas brasileiras e manda um **push no celular** (pelo
[ntfy](https://ntfy.sh), grátis e sem cadastro) quando algum anúncio fica abaixo do preço que você definiu.
Roda sozinho no **GitHub Actions a cada 30 minutos**, sem servidor e sem custo.

Vem configurado para o **PlayStation 5 Slim abaixo de R$ 4.000**, mas dá para acompanhar qualquer
produto mudando só o [`config.py`](config.py).

```
Loja: Carrefour
Vendedor: terceiro (bk store)
Console Sony Playstation 5 Digital Slim 1tb – Branco + Jogos Returnal E Ratchet & Clank
Preço: R$ 3.899,00
https://www.carrefour.com.br/produto/...
```

## Como funciona

1. Pesquisa o produto em cada loja: API pública quando existe, senão a página de busca
   (requests + BeautifulSoup) e, se a loja bloquear, um navegador headless (Playwright).
2. Filtra pelo título: descarta usados, acessórios, jogos avulsos, outras gerações e preços
   abaixo do mínimo (provável anúncio falso).
3. Descarta anúncios repetidos: mesma loja de origem e mesmo produto (mesmo ID, ou título muito
   parecido + mesmo preço). Fica o link direto da loja, nunca o do comparador.
4. Avisa no celular o que estiver abaixo do preço-alvo. O [`estado.json`](estado.json) guarda o
   último preço avisado de cada anúncio: só avisa de novo se o preço cair mais ou se o anúncio
   voltar para baixo do limite depois de ter subido, nunca duas vezes pela mesma oferta.
5. Uma loja que falha ou bloqueia não derruba as outras; o resumo de cada execução (aba
   **Actions**) mostra quais funcionaram.

## Lojas

| Loja | Método | Situação |
|---|---|---|
| Kabum | API pública de catálogo | funciona |
| Amazon | página de busca (Playwright se bloquear) | funciona |
| Havan | página de busca (Playwright) | funciona |
| Americanas (inclui Shoptime) | busca da própria página (Playwright) | funciona |
| Fast Shop | busca da própria página (Playwright) | funciona |
| Carrefour | página de busca | funciona |
| Terabyte | página de busca | funciona |
| Zoom (comparador) | página de busca | funciona; informa a loja de origem da oferta |
| Pichau | página de busca (Playwright) | funciona localmente; costuma bloquear o GitHub Actions |
| Mercado Livre | página de busca | bloqueia (verificação anti-robô); a API exige token |
| Magazine Luiza | página de busca | bloqueia (HTTP 403) |
| Casas Bahia | página de busca | bloqueia (HTTP 403) |

Submarino saiu do ar e Shoptime redireciona para a Americanas. "Loja 100" não existe como loja online.
Nos marketplaces (Kabum, Amazon, Americanas, Fast Shop, Carrefour) a notificação diz se quem vende é a
própria loja ou um terceiro.

## Usar no seu GitHub (sem instalar nada)

1. **Copie o projeto**: botão **Fork** (ou **Use this template**) no topo desta página.
2. **Escolha um tópico do ntfy** difícil de adivinhar, por exemplo `precos-fulano-k3x9q2m7`.
   Quem souber o nome do tópico consegue ler as mensagens, então não use algo óbvio.
3. **Crie o secret**: no seu repositório, **Settings → Secrets and variables → Actions →
   New repository secret**, com nome `NTFY_TOPIC` e o tópico como valor.
4. **Ative o Actions**: na aba **Actions**, clique em *I understand my workflows, go ahead and enable
   them* (forks vêm com os workflows desligados).
5. **Zere o estado**: edite o [`estado.json`](estado.json) e deixe só `{}`, para não herdar os
   avisos de outra pessoa.
6. **Teste**: **Actions → Monitor de preço → Run workflow**, marque *teste* e confirme. Em ~4 minutos
   chega uma notificação de teste com o resumo das lojas.

Daí em diante o monitor roda sozinho a cada 30 minutos. Em repositório **público** os minutos do
GitHub Actions são ilimitados; em repositório privado a cota gratuita (2.000 min/mês) só comporta
uma execução a cada 2 horas, mais ou menos (ajuste o `cron` em
[`.github/workflows/monitor.yml`](.github/workflows/monitor.yml)).

## Receber no celular

1. Instale o app **ntfy**: [Android](https://play.google.com/store/apps/details?id=io.heckel.ntfy) ou
   [iPhone](https://apps.apple.com/app/ntfy/id1625396347).
2. Toque em **+**, digite o mesmo tópico do secret e confirme (servidor padrão `ntfy.sh`).
3. Permita as notificações do app. No iPhone, abra o app uma vez para começar a receber.

Também dá para acompanhar pelo navegador em `https://ntfy.sh/<seu-tópico>`.

## Acompanhar outro produto

Tudo fica no [`config.py`](config.py):

| Variável | Para que serve |
|---|---|
| `PRODUTO` | nome que aparece nas notificações |
| `BUSCAS` | termos pesquisados em cada loja |
| `PRECO_MAXIMO` | avisa quando o preço for **menor** que isto |
| `PRECO_MINIMO` | ignora anúncios mais baratos que isto (acessórios, anúncios falsos) |
| `PALAVRAS_PRODUTO` | o título precisa ter pelo menos uma destas |
| `PALAVRAS_OBRIGATORIAS` | o título precisa ter todas estas |
| `PALAVRAS_EXCLUIDAS`, `REGEX_EXCLUIDOS` | descartam o anúncio |
| `SINAIS_DO_PRODUTO`, `PALAVRAS_EXCLUIDAS_SEM_SINAL` | "controle", "jogo" etc. só descartam se o título não tiver um sinal do produto (ex.: "console", "1TB") |
| `SINONIMOS` | grafias equivalentes ("playstation 5" = "ps5") |
| `LOJAS_DESATIVADAS` | lojas a pular, pelo nome da tabela acima |

Depois de mudar os filtros, rode os testes (`pytest`) e ajuste os exemplos de
[`tests/test_filtros.py`](tests/test_filtros.py) para o seu produto.

## Rodar no seu computador

Requer Python 3.11 ou mais novo.

```bash
git clone https://github.com/<seu-usuario>/comparador-de-preco.git
cd comparador-de-preco
python3 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements-dev.txt
playwright install chromium
cp .env.example .env               # e coloque seu tópico em NTFY_TOPIC

python main.py --teste   # mostra o que achou em cada loja e envia uma notificação de teste
python main.py           # execução normal: avisa ofertas e atualiza estado.json
pytest                   # testes dos filtros, dos repetidos e do anti-spam
```

## Estrutura

```
config.py          produto, preços, palavras-chave e lojas desativadas
main.py            orquestra a execução; uma loja com erro não derruba as outras
filtros.py         filtro de título, conversão de preço e anúncios repetidos
estado.py          regras anti-spam (estado.json)
notificador.py     envio pelo ntfy
lojas/             um módulo por loja
  base.py          modelo Anuncio, HTTP educado (pausa entre requisições) e Playwright
  faststore.py     código comum das lojas VTEX FastStore (Americanas, Fast Shop)
tests/             testes automatizados (rodam a cada push, workflow "Testes")
.github/workflows/ monitor.yml (a cada 30 min) e testes.yml
```

## Adicionar uma loja

Crie `lojas/minhaloja.py` com:

```python
from lojas.base import Anuncio, obter_html

NOME = "Minha Loja"

def buscar() -> list[Anuncio]:
    # devolva todos os anúncios da busca; main.py aplica os filtros e descarta repetidos
    ...
```

e inclua o módulo na lista `LOJAS` em [`lojas/__init__.py`](lojas/__init__.py). Em marketplaces,
preencha `vendedor` e `terceiro` no `Anuncio`; se a busca não mostrar o vendedor, implemente
`vendedor(anuncio) -> (nome, terceiro)`, que só é chamada para anúncios que vão ser notificados.
`obter_html(url, seletor)` tenta requests primeiro e cai para o Playwright se a loja bloquear.

## Limitações

- Os sites mudam sem aviso; quando uma loja quebrar, o resumo da execução mostra qual. Normalmente
  basta ajustar o seletor no módulo dela.
- Algumas lojas bloqueiam acesso automatizado (tabela acima), e as que funcionam podem bloquear os
  IPs do GitHub Actions de vez em quando.
- O agendamento do GitHub pode atrasar de 5 a 30 minutos em horários de pico.
- O filtro é por palavras no título: confira a oferta antes de comprar.
- O Zoom informa a loja de origem, mas não o vendedor; nesse caso o link é do Zoom.

## Licença

[MIT](LICENSE): use, modifique e distribua à vontade, mantendo o aviso de copyright.
