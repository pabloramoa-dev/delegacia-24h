# Delegacia 24h

Produz e publica sozinho um episódio por dia no Instagram **@delegacia24h**: histórias **fictícias** de golpes e crimes do dia a dia, em animação 3D, para o público não cair neles. Tudo gratuito.

## Como funciona

| Quando (Brasília) | O que acontece | Workflow |
|---|---|---|
| 4h20 | Se houver menos de 6 episódios prontos, a IA escreve até 2 e abre um aviso com o texto | Escrever roteiros |
| 9h40 | Monta o próximo episódio da fila (40 a 60 min) e guarda em **Releases**; dá para assistir antes | 1. Produzir episódio |
| 19h | Publica o Reel, com capa e rótulo de IA, e também nos Stories | 2. Publicar episódio |
| 19h25 e 20h40 | Reservas: só agem se o das 19h não saiu | 2. Publicar episódio |

**Ligar ou desligar:** Settings → Secrets and variables → Actions → Variables → `AUTOMATION_ENABLED` (`true` ou `false`).

## Configuração

- Secrets: `IG_USER_ID`, `IG_ACCESS_TOKEN`, `GEMINI_API_KEY` e, de reserva, `GROQ_API_KEY`.
- Variables: `AUTOMATION_ENABLED`, `EXPECTED_IG_USERNAME` = `delegacia24h`. Opcionais: `STORIES_ENABLED`, `GEMINI_MODEL`, `GROQ_MODEL`, `META_GRAPH_VERSION`.
- cron-job.org: `POST https://api.github.com/repos/pabloramoa-dev/delegacia-24h/dispatches`, com o corpo `{"event_type":"produzir"}` às 9h40 e `{"event_type":"publicar"}` às 18h50.

## Testar sem publicar

Actions → 1. Produzir episódio → Run workflow. O vídeo, a capa e a legenda aparecem em Releases. Esse workflow nunca publica.

## Episódios

Cada pasta em `episodios/` é um episódio; a ordem é a do número. `episodio.json` tem a história; o diretor (`motor/diretor.js`) monta as cenas. O episódio 001 tem cenas próprias, feitas à mão. O que já saiu fica em `data/fila.json`.

O sistema acrescenta sozinho a pena, as dicas da inspetora Helena, o aviso de ficção e a última fala, sempre a mesma: "Siga o canal, para você não cair em novos golpes!".

```bash
bash motor/preparar.sh && pip install -r requirements.txt
python -m dvh.validar                               # confere os roteiros
bash produzir.sh episodios/002-casa-de-praia        # vídeo, capa e legenda em saida/
```

## Travas

- **Lei:** a pena nunca é escrita pela IA. Vem de `config/leis.json`, conferido no Código Penal em 27/12/2026.
- **Roteiro da IA:** validação automática (marcas, lugares reais, violência, tamanho, repetição) e nota mínima 85 na revisão.
- **Publicação:** só na conta @delegacia24h, uma vez por dia, sem repetir legenda. Se a Meta recusar o acesso, tudo para e um aviso é aberto.
- **Dados:** nada de procedimento real entra aqui. Todos os nomes e casos são inventados.
