# Comparador de preço — PS5 Slim

Monitora o preço do **PlayStation 5 Slim** (digital ou com leitor, 825 GB ou 1 TB; aceita anúncios sem "slim" no título) em lojas brasileiras e
manda um push no celular pelo [ntfy](https://ntfy.sh) quando algum anúncio válido fica **abaixo de R$ 4.000**.
Roda sozinho no GitHub Actions a cada hora.

- Lojas: Kabum (API pública), Amazon e Havan (Playwright), Mercado Livre, Magazine Luiza e Casas Bahia
  (tentadas, mas costumam bloquear robôs). Loja 100 não foi incluída: não existe como loja online acessível.
- Anúncios abaixo de R$ 2.000 e títulos de usados, acessórios, jogos ou outras gerações são ignorados
  (regras e palavras-chave em `config.py`).
- `estado.json` guarda o último preço avisado por anúncio: só avisa de novo se o preço cair mais ou se o
  anúncio voltar para baixo do limite depois de ter subido.

## 1. Configurar o secret no GitHub

1. Escolha um nome de tópico difícil de adivinhar (ex.: `ps5-hbn-a1b2c3d4`). Quem souber o nome lê as mensagens.
2. No repositório: **Settings → Secrets and variables → Actions → New repository secret**.
3. Nome `NTFY_TOPIC`, valor = o tópico.

O workflow (`.github/workflows/monitor.yml`) roda a cada hora e também pode ser disparado em
**Actions → Monitor PS5 Slim → Run workflow** (marque *teste* para receber uma notificação de teste).

## 2. Receber no celular

1. Instale o app **ntfy** ([Android](https://play.google.com/store/apps/details?id=io.heckel.ntfy) ou
   [iPhone](https://apps.apple.com/app/ntfy/id1625396347)).
2. Toque em **+** (Subscribe to topic), digite o mesmo tópico do secret e confirme (servidor padrão `ntfy.sh`).
3. Permita notificações para o app.

## 3. Rodar localmente

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/playwright install chromium
export NTFY_TOPIC=seu-topico
.venv/bin/python main.py --teste   # mostra o que achou em cada loja e envia notificação de teste
.venv/bin/python main.py           # execução normal (avisa ofertas e atualiza estado.json)
```

## Estrutura

```
config.py         preços-limite, termos de busca e palavras-chave
filtros.py        validação do título e conversão de preço
estado.py         regras anti-spam (estado.json)
notificador.py    envio pelo ntfy
lojas/            um módulo por loja, todos com buscar() -> list[Anuncio]
main.py           orquestra; uma loja com erro não derruba as outras
```

## Limitações

- Os seletores HTML mudam sem aviso; quando uma loja quebrar, o log e o resumo do Actions mostram qual.
- Mercado Livre, Magazine Luiza e Casas Bahia bloqueiam acesso automatizado (verificação anti-robô / HTTP 403).
- Amazon e Havan podem bloquear os IPs do GitHub Actions de vez em quando.
- Como "slim" não é exigido, um PS5 antigo anunciado sem "fat" nem o código CFI-1xxx no título pode passar.
