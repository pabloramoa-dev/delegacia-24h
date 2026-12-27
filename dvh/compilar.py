"""episodio.json (roteiro) → build/<id>/ com roteiro.json, cenas.json e episodio.js, prontos para o motor.
Uso: python -m dvh.compilar episodios/002-aluguel   (imprime a pasta de trabalho)
Acrescenta sozinho: pena (de config/leis.json), dicas da inspetora, pergunta, aviso de ficção e a frase fixa do canal."""
import json, shutil, sys
from pathlib import Path
from .fala import falar
RAIZ = Path(__file__).resolve().parents[1]
LEIS = json.loads((RAIZ / "config/leis.json").read_text("utf-8"))
SIGA = "Siga o canal, para você não cair em novos golpes!"
FICCAO = "Esta história é uma obra de ficção."
COR = {"branco": "", "vermelho": "\\c&H5A4AFF&", "amarelo": "\\c&H33D6FF&", "verde": "\\c&H7BE05A&"}

def tamanho(t):  # Anton: ~0,43 da altura por letra; cabe em 960 px
    maior = max(len(x) for x in t.split("\\N")); return int(max(92, min(200 if "\\N" not in t else 150, 960 / (maior * .43))))

def pena(lei):
    d = LEIS[lei]
    return dict(t=d.get("fala") or f"{d['nome']}: de {d['min']} a {d['max']} {d['unidade']} de {d['regime']}.", titulo=d.get("titulo") or f"{d['min']} A {d['max']} {d['unidade'].upper()}", faixa=d["artigo"])

def cenas_finais(ep):
    p = pena(ep["lei"]); F = []; presos = [x for x in ep.get("presos", []) if x in ep["elenco"]][:2]
    F.append(dict(p, cor="amarelo", clima="investigacao", pausa=.25, plano=dict(tipo="cela", presos=presos) if presos else dict(tipo="pessoa", quem="helena", cenario="delegacia", pose="fala")))
    poses = ["fala", "aponta", "fala"]
    for i, d in enumerate(ep["dicas"]): F.append(dict(t=d["t"], voz="helena", titulo=d.get("titulo"), cor=d.get("cor", "amarelo"), clima="misterio", pausa=.35 if i == 0 else .16, passos=d.get("passos"), plano=dict(tipo="pessoa", quem="helena", cenario="delegacia", pose=poses[i % 3], camera="medio" if d.get("passos") else "perto", lado="esq" if i % 2 else "dir")))
    F.append(dict(t=ep["pergunta"]["t"], titulo=ep["pergunta"].get("titulo", "JÁ ACONTECEU\\NCOM VOCÊ?"), cor="amarelo", clima="misterio", pausa=.3, plano=ep["pergunta"]["plano"]))
    F.append(dict(t=FICCAO, clima="misterio", pausa=.2, aviso=1, plano=dict(tipo="fachada", calma=1)))
    F.append(dict(t=SIGA, voz="helena", titulo="SIGA O CANAL", cor="amarelo", faixa2="NÃO CAIA EM NOVOS GOLPES", clima="misterio", pausa=.3, som="notificacao", plano=dict(tipo="pessoa", quem="helena", cenario="delegacia", pose="aponta")))
    return F

def compilar(pasta, destino=None):
    pasta = Path(pasta); destino = Path(destino or RAIZ / "build" / pasta.name)
    if destino.exists(): shutil.rmtree(destino)
    destino.mkdir(parents=True)
    if (pasta / "roteiro.json").exists():  # episódio com cenas próprias, feito à mão
        for a in ("roteiro.json", "episodio.js"): shutil.copy(pasta / a, destino / a)
        return destino
    ep = json.loads((pasta / "episodio.json").read_text("utf-8")); R = dict(titulo=ep["titulo"], arquivo="video", capa={k: ep["capa"][k] for k in ("selo", "linhas")}, falas=[], cauda=1.1, planos=[], titulos=[], sons=[], trilha={})
    maior = max(len(x) for x in ep["capa"]["linhas"]); a = int(min(330, 900 / (maior * .43))); R["capa"].update(tam=[int(a * .92), a], cores=["branco", ep["capa"].get("cor", "amarelo")], y=1250)
    cenas = []; clima = "misterio"; vozes = {k: v.get("voz", "pm_santa") for k, v in ep["elenco"].items()}; vozes.update(helena="pf_dora", narrador="pm_alex")
    for i, c in enumerate(ep["cenas"] + cenas_finais(ep)):
        n = f"c{i:02d}"; quem = c.get("voz", "narrador"); f = dict(n=n, t=c["t"], fala=falar(c["t"]), voz=vozes[quem], v=c.get("v", 1.05)); f["pausa"] = c.get("pausa", .16); R["falas"].append(f); clima = c.get("clima", clima)
        pl = [c["plano"]] + ([c["plano2"]] if c.get("plano2") else [])
        for j, p in enumerate(pl):
            pid = n + "ab"[j]; p = dict(p, id=pid, fala=n); 
            if quem != "narrador": p["falando"] = quem
            cenas.append(p); q = dict(n=pid, fala=n, em=-.12 if j == 0 else 0)
            if j: q["frac"] = p.get("em", .5)
            R["planos"].append(q); R["trilha"][pid] = clima; S = R["sons"]; ti = p["tipo"]
            if ti == "celular":
                for k, m in enumerate(p["msgs"]): m.setdefault("em", round(k / len(p["msgs"]) * .8, 2)); S.append(dict(plano=pid, em=.12, rel=m["em"], s="notificacao" if not m.get("eu") and k == 0 else "pop"))
            if ti == "saldo": S += [dict(plano=pid, em=.3, s="contador", n=18), dict(plano=pid, em=.4, s="caixa")]
            if ti == "rastro": S += [dict(plano=pid, em=.4 + 1.2 * k, s="radar") for k in range(len(p["nos"]))]
            if ti == "fachada": S += [dict(plano=pid, em=0, s="chuva", n=3)] + ([] if p.get("calma") else [dict(plano=pid, em=0, s="trovao")])
            if ti == "cela": S.append(dict(plano=pid, em=0, s="grade"))
            if ti == "objeto": S.append(dict(plano=pid, em=0, s={"galo": "galo", "alarme": "sirene", "moto": "motor"}.get(p["objeto"], "whoosh"), n=2, g=.7))
            if ti == "dupla" and p.get("acao") == "prende": S += [dict(plano=pid, em=0, s="impacto"), dict(plano=pid, em=0, s="sirene", n=3)]
        ult = n + "ab"[len(pl) - 1] if c.get("titulo_em") == "plano2" else n + "a"
        if c.get("som"): R["sons"].append(dict(plano=ult, em=.15, s=c["som"], n=c.get("som_n", 3)))
        y = 215 if pl[-1 if ult[-1] == "b" else 0]["tipo"] in ("celular", "saldo") else 250
        if c.get("titulo"):
            t = c["titulo"].replace("\n", "\\N"); fs = tamanho(t); 
            if y == 215: fs = min(fs, 130); y = 150
            R["titulos"].append(dict(plano=ult, em=.25, estilo="titulo", y=y + (25 if "\\N" in t else 0), t=t, tags=f"\\fs{fs}{COR[c.get('cor', 'branco')]}"))
            if c.get("cor") == "vermelho" and not c.get("som"): R["sons"].append(dict(plano=ult, em=.25, s="impacto", g=.7))
        fx = c.get("faixa") or c.get("faixa2")
        if fx: R["titulos"].append(dict(plano=ult, em=.6 if c.get("titulo") else .25, estilo="faixa", y=(y + 170) if c.get("titulo") else y, t=fx))
        for k, x in enumerate(c.get("passos") or []): R["titulos"].append(dict(plano=ult, rel=(k + .6) / (len(c["passos"]) + .6), em=0, estilo="faixa", y=190 + 118 * k, t=f"{k + 1}. {x}")); R["sons"].append(dict(plano=ult, em=0, rel=(k + .6) / (len(c["passos"]) + .6), s="pop"))
        if c.get("aviso"): R["titulos"].append(dict(plano=ult, em=.1, estilo="legal", y=230, t="Esta história é uma obra de ficção.\\NQualquer semelhança com pessoas ou fatos\\Nreais é mera coincidência."))
    json.dump(R, open(destino / "roteiro.json", "w"), ensure_ascii=False, indent=1)
    json.dump(dict(elenco=ep["elenco"], placa=ep.get("placa"), capa=ep["capa"], cenas=cenas), open(destino / "cenas.json", "w"), ensure_ascii=False, indent=1)
    (destino / "episodio.js").write_text("import { dirige } from '../../motor/diretor.js';\nimport EP from './cenas.json';\nimport TL from './timeline.json';\ndirige(EP, TL);\n")
    return destino

def legenda(pasta):
    pasta = Path(pasta); L = pasta / "legenda.txt"
    if L.exists(): return L.read_text("utf-8").strip()
    ep = json.loads((pasta / "episodio.json").read_text("utf-8")); d = LEIS[ep["lei"]]; g = ep["legenda"]
    r = d.get("resumo") or f"{d['min']} a {d['max']} {d['unidade']} de {d['regime']}, e multa"
    passos = "\n".join(f"{i}. {x}" for i, x in enumerate(g["dicas"], 1)); tags = " ".join("#" + h.lstrip("#") for h in ep["hashtags"])
    return f"{g['gancho']}\n\n{g['texto']}\n\nComo se proteger:\n{passos}\n\n{d['nome']}: {r} ({d['legenda']}).\n\n{g['pergunta']}\n\nSiga o @delegacia24h para você não cair em novos golpes.\n\nEsta história é uma obra de ficção. Qualquer semelhança com pessoas ou fatos reais é mera coincidência. Vídeo feito com IA.\n\n{tags}"

if __name__ == "__main__":
    print(compilar(sys.argv[1]))
