"""Escreve episódios novos com IA gratuita (Gemini; Groq de reserva) quando a fila está baixa.
Fluxo: tema inédito → roteiro em JSON → validação do código → até 3 correções → revisão por nota (mínimo 85) → episodios/NNN-nome.
A IA não escreve pena nem artigo de lei: só escolhe a chave de config/leis.json. Uso: python -m dvh.gerar --minimo 6 --maximo 2"""
import argparse, json, os, re, sys, time, unicodedata, urllib.error, urllib.request
from pathlib import Path
from . import fila, validar as V
RAIZ = Path(__file__).resolve().parents[1]
MODELOS = [("gemini", os.environ.get("GEMINI_MODEL") or "gemini-3.8-flash"), ("gemini", "gemini-3.6-flash"), ("groq", os.environ.get("GROQ_MODEL") or "openai/gpt-oss-120b")]

def ia(texto, temp=.9):
    erro = "nenhuma chave de IA configurada (GEMINI_API_KEY ou GROQ_API_KEY)"
    for tipo, mod in MODELOS:
        k = os.environ.get("GEMINI_API_KEY" if tipo == "gemini" else "GROQ_API_KEY")
        if not k: continue
        if tipo == "gemini": url = f"https://generativelanguage.googleapis.com/v1beta/models/{mod}:generateContent"; corpo = {"contents": [{"role": "user", "parts": [{"text": texto}]}], "generationConfig": {"temperature": temp, "responseMimeType": "application/json", "maxOutputTokens": 24000}}; h = {"x-goog-api-key": k}
        else: url = "https://api.groq.com/openai/v1/chat/completions"; corpo = {"model": mod, "temperature": temp, "response_format": {"type": "json_object"}, "messages": [{"role": "user", "content": texto}]}; h = {"Authorization": "Bearer " + k}
        for tenta in range(2):
            try:
                r = json.load(urllib.request.urlopen(urllib.request.Request(url, json.dumps(corpo).encode(), {**h, "Content-Type": "application/json", "User-Agent": "delegacia-24h/1.0"}), timeout=240))
                t = "".join(p.get("text", "") for p in r["candidates"][0]["content"]["parts"] if not p.get("thought")) if tipo == "gemini" else r["choices"][0]["message"]["content"]
                return json.loads(re.sub(r"^```(json)?|```$", "", t.strip(), flags=re.M))
            except urllib.error.HTTPError as e: erro = f"{mod}: HTTP {e.code}"; print("aviso:", erro); time.sleep(20 if e.code in (429, 503) else 1); 
            except (KeyError, IndexError, ValueError, OSError) as e: erro = f"{mod}: {type(e).__name__}"; print("aviso:", erro); time.sleep(3)
    raise SystemExit("IA indisponível: " + erro)

def pedido(tema, feitos):
    leis = json.loads((RAIZ / "config/leis.json").read_text("utf-8")); ex = json.loads((RAIZ / "episodios/003-mae-troquei-de-numero/episodio.json").read_text("utf-8")); ex2 = json.loads((RAIZ / "episodios/007-funcionario-exemplar/episodio.json").read_text("utf-8"))
    return f"""Você é o roteirista do canal brasileiro @delegacia24h: histórias FICTÍCIAS de golpes e crimes do dia a dia, em animação 3D vertical, que ensinam o público a se proteger.
Escreva UM episódio novo sobre o tema: "{tema}". Responda somente com o JSON.

COMO É UMA BOA HISTÓRIA
- 1ª fala: o momento mais forte ou estranho, em até 18 palavras. Depois volta no tempo.
- Frases curtas, faladas, português brasileiro simples. Uma ideia visual por fala. De 12 a 18 cenas e 115 a 180 palavras somando todas as falas.
- Um detalhe concreto e inesperado resolve o caso (como um galo cantando na ligação, ou uma câmera que travava sempre na mesma hora). Humor seco e leve no fim é bem-vindo.
- A inspetora Helena investiga com pelo menos 2 procedimentos reais em linguagem simples: ocorrência, depoimento, imagens de câmera, extrato, dados da conta com ordem da Justiça.
- Mostre como RECONHECER o golpe, nunca um passo a passo que ensine a aplicar.
- Tudo inventado. Nenhum nome real de banco, aplicativo, loja, cidade, órgão, polícia ou pessoa. Diga "aplicativo de mensagens", "o banco", "o site". Sem violência gráfica, sem sexo, sem política, sem religião como vilã.
- Varie pele, idade e gênero; nunca associe perfil ao crime. "Preso" só se a história mostrar a prisão.
- NÃO escreva pena, anos de prisão nem artigo de lei: o sistema acrescenta. Também NÃO escreva "siga o canal" nem aviso de ficção.
- Números em algarismos: "R$ 1.900", "3 semanas", "18h10".

LEI: escolha uma chave: {json.dumps({k: v["quando"] for k, v in leis.items() if k[0] != "_"}, ensure_ascii=False)}

ELENCO: 2 a 4 pessoas (id = primeiro nome minúsculo sem acento). pele: {sorted(V.PELE)}; cabelo: {sorted(V.CAB)}; penteado: {sorted(V.PENT)} (capuz, cap e capacete usam "chapeu":"#cor"); extras: {sorted(V.EXTRA)}; roupa e calca "#rrggbb"; voz: pf_dora (mulher) ou pm_santa (homem). A helena já existe: use o id "helena", sem definir.

CENA: {{"t": fala, "voz": omitir para narrador ou id de quem fala em 1ª pessoa, "plano": {{...}}, "titulo": até 17 letras maiúsculas (opcional), "cor": {sorted(V.COR)}, "faixa": até 26 letras (opcional), "clima": {sorted(V.CLIMA)}, "som": opcional {sorted(V.SOM)}, "pausa": segundos antes da fala, de 0.16 a 0.5}}
PLANOS
- pessoa: quem, cenario, cara, pose, objeto (opcional), camera perto|medio, luz (opcional), treme:1 (susto). cara pode mudar no meio: "serio>choque" com "vira":0.5.
- dupla: quem, com, cenario, acao conversa|entrega|prende, cara, cara2, objeto (na entrega). Na prisão, quem="helena".
- celular (conversa na tela): nome até 16 letras, foto {sorted(V.FOTO)}, msgs de 1 a 4 {{"eu":0 ou 1,"txt": até 42 letras,"cor":"vermelho" opcional}}, luz "golpe" para tensão. eu=1 é a vítima.
- saldo: de, para (números), rotulo, linhas [["Pix enviado","- R$ 500"]].
- objeto (gigante, metáfora): objeto {sorted(V.GIG)}, fundo {sorted(V.FUNDO)}.
- rastro (caminho do dinheiro ou da pista): nos, 3 ou 4 nomes de até 11 letras.
- fachada: delegacia à noite.
cenario: {sorted(V.CEN)}; cara: {sorted(V.CARA)}; pose: {sorted(V.POSE)}; objeto na mão: {sorted(V.OBJ)}; luz: {sorted(V.LUZ)}.
Use pelo menos 5 tipos de plano e nunca dois iguais seguidos. "prende" funciona em esconderijo, frente, loja, sala, delegacia.

OUTROS CAMPOS: titulo (até 70 letras, curiosidade honesta), placa "" , presos [ids], dicas (2 ou 3; a última com "passos" de até 26 letras), pergunta (convida a comentar e a mandar o vídeo para alguém), capa (selo até 24 letras; 2 linhas de até 12 letras; cena com rosto expressivo), legenda (gancho, texto sem contar o final, dicas, pergunta; sem emojis), hashtags (5 a 10, sem #).

EXEMPLO 1: {json.dumps(ex, ensure_ascii=False)}

EXEMPLO 2: {json.dumps(ex2, ensure_ascii=False)}

JÁ FEITOS (não repetir enredo, nome de personagem nem reviravolta): {json.dumps(feitos, ensure_ascii=False)}"""

def revisar(ep):
    r = ia(f"""Você é revisor exigente de um canal educativo. Avalie o roteiro FICTÍCIO abaixo de 0 a 100: gancho, clareza para quem só ouve, lógica (datas, valores e contas batem?), procedimento policial plausível no Brasil, dica correta, chave de lei adequada ao caso, português, ausência de marcas e pessoas reais, ausência de instrução para cometer crime. Seja duro: 85 é o mínimo para publicar.
Responda só JSON: {{"nota": número, "problemas": ["..."]}}
ROTEIRO: {json.dumps(ep, ensure_ascii=False)}""", .2)
    return int(r.get("nota", 0)), [str(x) for x in r.get("problemas", [])][:8]

def slug(s): return "-".join(re.findall(r"[a-z0-9]+", unicodedata.normalize("NFD", s.lower()).encode("ascii", "ignore").decode())[:4])

def criar(tema):
    T = V.todos(); num = max(int(p.split("-")[0]) for p in fila.pastas()) + 1; nome = f"{num:03d}-{slug(tema)}"; base = pedido(tema, [{"titulo": e["titulo"], "nomes": list(e["elenco"])} for e in T][-60:]); txt = base
    for t in range(4):
        ep = ia(txt, .9 if t == 0 else .5)
        if not isinstance(ep, dict): continue
        ep.update(id=nome, origem="ia", tema=tema)
        try: P = V.validar(ep, T)
        except Exception as e: P = [f"formato quebrado: {type(e).__name__} {e}"]
        nota = 0
        if not P:
            nota, P = revisar(ep)
            if nota >= 85: ep["nota"] = nota; d = RAIZ / "episodios" / nome; d.mkdir(parents=True); (d / "episodio.json").write_text(json.dumps(ep, ensure_ascii=False, indent=1), "utf-8"); print(f"CRIADO {nome} (nota {nota})"); return nome
        print(f"tentativa {t + 1}: nota {nota}; {len(P)} problema(s): {P[:6]}")
        txt = base + "\n\nSUA VERSÃO ANTERIOR:\n" + json.dumps(ep, ensure_ascii=False) + "\n\nCORRIJA ESTES PROBLEMAS e devolva o JSON completo:\n- " + "\n- ".join(P[:20])
    print("não aprovado:", tema); return None

def main():
    a = argparse.ArgumentParser(); a.add_argument("--minimo", type=int, default=6); a.add_argument("--maximo", type=int, default=2); a.add_argument("--tema"); a = a.parse_args()
    falta = max(0, a.minimo - len(fila.prontos())) if not a.tema else 1; print("prontos:", len(fila.prontos()), "faltam:", falta); usados = {e.get("tema") for e in V.todos()}; temas = [a.tema] if a.tema else [t for t in json.loads((RAIZ / "config/temas.json").read_text("utf-8")) if t not in usados]; novos = []
    if falta and not temas: sys.exit("acabaram os temas de config/temas.json: acrescente novos")
    for t in temas[:a.maximo * 2 + 1]:
        if len(novos) >= min(falta, a.maximo): break
        n = criar(t); novos += [n] if n else []
    fila.saida(novos=",".join(novos), prontos=len(fila.prontos()))
if __name__ == "__main__": main()
