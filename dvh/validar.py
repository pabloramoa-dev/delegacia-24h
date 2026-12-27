"""Confere um episodio.json antes de entrar na fila. Devolve a lista de problemas (vazia = aprovado).
Uso: python -m dvh.validar [episodios/xxx ...]   (sem argumento: todos)"""
import json, re, sys
from pathlib import Path
RAIZ = Path(__file__).resolve().parents[1]
LEIS = {k for k in json.loads((RAIZ / "config/leis.json").read_text("utf-8")) if k[0] != "_"}
CEN = {"atelie", "escritorio", "delegacia", "loja", "cozinha", "sala", "esconderijo", "central", "obra", "vila", "frente", "palco"}
CARA = {"feliz", "sorriso", "triste", "choque", "raiva", "malicia", "serio", "medo"}
POSE = {"parado", "fala", "mesa", "segura", "mostra", "telefone", "aponta", "pensa", "bracos", "rendido", "comemora", "abatido", "digita", "calado", "caminha"}
OBJ = {"cartao", "dinheiro", "caixa", "chave", "maquininha", "celular", "casa", "carro", "documento", "qrcode", "sacola", "alarme", "camera"}
GIG = OBJ | {"galo", "moto"}
LUZ = {"dia", "tarde", "noite", "triste", "golpe", "sirene"}; FUNDO = {"azul", "amarelo", "laranja", "roxo", "verde", "vermelho"}
CLIMA = {"misterio", "memoria", "golpe", "investigacao", "acao", "silencio"}; COR = {"branco", "vermelho", "amarelo", "verde"}
SOM = {"notificacao", "pop", "whoosh", "impacto", "caixa", "contador", "relogio", "coracao", "sirene", "chuva", "trovao", "radar", "desliga", "grade", "suspense", "toque", "galo", "espera", "tesoura", "teclas", "motor"}
PELE = {"clara", "media", "morena", "escura", "negra"}; CAB = {"preto", "castanho", "loiro", "ruivo", "grisalho", "branco"}
PENT = {"short", "social", "long", "bun", "curly", "rabo", "calvo", "capuz", "capacete", "cap"}
EXTRA = {"oculos", "escuros", "barba", "bigode", "gravata", "paleto", "corrente", "avental", "cracha", "headset", "forte"}
FOTO = {"cinza", "advogado", "mulher", "policia"}; VOZ = {"pm_santa", "pm_alex", "pf_dora"}
MARCAS = re.compile(r"\b(whats\s?app|instagram|facebook|telegram|tiktok|google|itaú|itau|bradesco|santander|nubank|caixa econômica|banco do brasil|inter|picpay|mercado (livre|pago)|olx|airbnb|booking|shopee|amazon|magalu|iphone|samsung|apple|correios|uber|ifood|serasa|inss|receita federal|polícia (civil|federal|militar)|porto real|resende|volta redonda|barra mansa)\b", re.I)
PESADO = re.compile(r"\b(sangue|facada|tiro na|estupr|esquartej|suic[ií]d|cad[aá]ver|decapit|tortur|abus(o|ou) sexual)\w*", re.I)

def validar(ep, outros=()):
    E = []; e = E.append
    for k in ("id", "titulo", "lei", "elenco", "cenas", "dicas", "pergunta", "capa", "legenda", "hashtags"):
        if k not in ep: e(f"falta o campo {k}")
    if E: return E
    if ep["lei"] not in LEIS: e(f"lei desconhecida: {ep['lei']}")
    el = ep["elenco"]; ids = set(el) | {"helena"}
    if "helena" in el or "narrador" in el: e("helena e narrador já existem; não definir no elenco")
    if not 2 <= len(el) <= 4: e("elenco precisa de 2 a 4 pessoas, além da Helena")
    for k, p in el.items():
        if not re.fullmatch(r"[a-z]{2,12}", k): e(f"id de personagem inválido: {k}")
        for c, S in (("pele", PELE), ("cabelo", CAB), ("penteado", PENT), ("voz", VOZ)):
            if p.get(c) not in S: e(f"{k}.{c} inválido: {p.get(c)}")
        for x in p.get("extras", []):
            if x not in EXTRA: e(f"{k}: extra inválido {x}")
        for c in ("roupa", "calca", "chapeu"):
            if c in p and not re.fullmatch(r"#[0-9a-fA-F]{6}", str(p[c])): e(f"{k}.{c} precisa ser cor #rrggbb")
    def um(v, S, n, obrig=False):
        if v is None and not obrig: return
        if v not in S: e(f"{n} inválido: {v}")
    def plano(p, n):
        t = p.get("tipo")
        if t not in {"pessoa", "dupla", "celular", "saldo", "objeto", "rastro", "fachada", "cela"}: return e(f"{n}: tipo inválido {t}")
        um(p.get("luz"), LUZ, n + ".luz"); um(p.get("fundo"), FUNDO, n + ".fundo")
        if t in ("pessoa", "dupla"):
            um(p.get("quem"), ids, n + ".quem", 1); um(p.get("cenario"), CEN, n + ".cenario", 1); um(p.get("pose"), POSE, n + ".pose"); um(p.get("objeto"), OBJ, n + ".objeto"); um(p.get("camera"), {"perto", "medio", "aberto"}, n + ".camera")
            for c in str(p.get("cara", "serio")).split(">") + str(p.get("cara2", "serio")).split(">"): um(c, CARA, n + ".cara")
        if t == "dupla":
            um(p.get("com"), ids, n + ".com", 1); um(p.get("acao"), {"conversa", "entrega", "prende"}, n + ".acao")
            if p.get("com") == p.get("quem"): e(f"{n}: dupla com a mesma pessoa")
            if p.get("acao") == "prende" and p.get("quem") != "helena": e(f"{n}: quem prende é a helena")
        if t == "celular":
            um(p.get("foto", "cinza"), FOTO, n + ".foto"); m = p.get("msgs") or []
            if not p.get("nome") or len(p["nome"]) > 16: e(f"{n}: nome do contato com até 16 letras")
            if not 1 <= len(m) <= 4: e(f"{n}: de 1 a 4 mensagens")
            for x in m:
                if not x.get("txt") or len(x["txt"]) > 42: e(f"{n}: mensagem com até 42 letras: {x.get('txt')}")
                um(x.get("cor"), {"vermelho", "verde", "azul"}, n + ".cor")
        if t == "saldo":
            if not all(isinstance(p.get(k), (int, float)) and 0 <= p[k] <= 9_999_999 for k in ("de", "para")): e(f"{n}: de/para numéricos")
            if len(p.get("linhas") or []) > 4 or any(len(l) != 2 for l in p.get("linhas") or []): e(f"{n}: até 4 linhas com [texto, valor]")
        if t == "objeto": um(p.get("objeto"), GIG, n + ".objeto", 1)
        if t == "rastro" and (not 3 <= len(p.get("nos") or []) <= 4 or any(len(x) > 11 for x in p["nos"])): e(f"{n}: rastro com 3 ou 4 nomes de até 11 letras")
        if t == "cela": e(f"{n}: a cela entra sozinha no fim (campo presos)")
    def texto(t, n, mx=22):
        w = len(t.split())
        if not 1 <= w <= mx: e(f"{n}: fala com {w} palavras (máximo {mx}): {t[:50]}")
        if MARCAS.search(t): e(f"{n}: marca, órgão ou lugar real: {MARCAS.search(t)[0]}")
        if PESADO.search(t): e(f"{n}: conteúdo pesado: {PESADO.search(t)[0]}")
    C = ep["cenas"]
    if not 12 <= len(C) <= 18: e(f"{len(C)} cenas; usar de 12 a 18")
    for i, c in enumerate(C):
        n = f"cena {i + 1}"
        if not c.get("t") or "plano" not in c: e(n + ": falta t ou plano"); continue
        texto(c["t"], n); plano(c["plano"], n); um(c.get("voz"), ids | {"narrador"}, n + ".voz"); um(c.get("cor"), COR, n + ".cor"); um(c.get("clima"), CLIMA, n + ".clima"); um(c.get("som"), SOM, n + ".som")
        if c.get("plano2"): plano(c["plano2"], n + "b")
        if c.get("titulo") and max(len(x) for x in c["titulo"].replace("\n", "\\N").split("\\N")) > 17: e(f"{n}: título com até 17 letras por linha: {c['titulo']}")
        if len(c.get("faixa") or "") > 26: e(f"{n}: faixa com até 26 letras")
        v = c.get("voz", "narrador"); q = c["plano"]
        if v != "narrador" and q["tipo"] in ("pessoa", "dupla") and v not in (q.get("quem"), q.get("com")): e(f"{n}: quem fala ({v}) não aparece no plano")
        if v != "narrador" and v != "helena" and re.search(r"\b(disse|falou|respondeu)\b", c["t"]): e(f"{n}: fala de personagem é em 1ª pessoa")
    pal = sum(len(c.get("t", "").split()) for c in C)
    if not 105 <= pal <= 195: e(f"história com {pal} palavras; usar de 105 a 195")
    if C and len(C[0].get("t", "").split()) > 20: e("gancho longo: 1ª fala com até 20 palavras")
    tipos = [c["plano"].get("tipo") for c in C if "plano" in c]
    if len(set(tipos)) < 4: e("pouca variedade: usar pelo menos 4 tipos de plano")
    for a, b in zip(C, C[1:]):
        if a.get("plano") and a["plano"] == b.get("plano"): e("dois planos iguais seguidos")
    if not any("helena" in json.dumps(c.get("plano", {})) for c in C): e("a inspetora Helena precisa aparecer na investigação")
    if not 2 <= len(ep["dicas"]) <= 3: e("2 ou 3 dicas")
    for i, d in enumerate(ep["dicas"]):
        texto(d.get("t", ""), f"dica {i + 1}", 20)
        if d.get("titulo") and max(len(x) for x in d["titulo"].split("\\N")) > 17: e(f"dica {i + 1}: título longo")
        for x in d.get("passos") or []:
            if len(x) > 26: e(f"dica {i + 1}: passo com até 26 letras: {x}")
    texto(ep["pergunta"].get("t", ""), "pergunta", 24); plano(ep["pergunta"].get("plano", {}), "pergunta")
    k = ep["capa"]
    if len(k.get("linhas") or []) != 2 or any(len(x) > 12 for x in k.get("linhas") or []): e("capa: 2 linhas de até 12 letras")
    if len(k.get("selo", "")) > 24 or not k.get("selo"): e("capa: selo de até 24 letras")
    plano(dict(k.get("cena", {}), tipo="pessoa"), "capa"); um(k.get("cor"), COR, "capa.cor")
    for x in ep.get("presos", []): um(x, set(el), "presos")
    L = ep["legenda"]
    for x in ("gancho", "texto", "dicas", "pergunta"):
        if not L.get(x): e(f"legenda sem {x}")
    tudo = json.dumps(ep, ensure_ascii=False)
    if re.search(r"\b\d{1,2} a \d{1,2} anos\b|reclusão|detenção|\bart(igo|\.)\s*\d", " ".join(c.get("t", "") for c in C) + json.dumps(L, ensure_ascii=False), re.I): e("não escrever pena nem artigo: isso vem da tabela de leis")
    if re.search(r"\d{3}\.?\d{3}\.?\d{3}-?\d{2}|\(\d{2}\)\s?9?\d{4}", tudo): e("número de CPF ou telefone no texto")
    if not 5 <= len(ep["hashtags"]) <= 12: e("5 a 12 hashtags")
    norma = lambda s: {w for w in re.findall(r"[a-zà-ÿ]{4,}", s.lower())}
    for o in outros:
        if o.get("id") == ep["id"]: continue
        a, b = norma(ep["titulo"]), norma(o.get("titulo", ""))
        if a and b and len(a & b) / len(a | b) > .55: e(f"título parecido com {o['id']}")
        if o.get("tema") and o.get("tema") == ep.get("tema"): e(f"tema repetido de {o['id']}")
    return E

def todos():
    R = []
    for p in sorted((RAIZ / "episodios").glob("*/episodio.json")): R.append(json.loads(p.read_text("utf-8")))
    return R

if __name__ == "__main__":
    T = todos(); alvo = [json.loads((Path(a) / "episodio.json").read_text("utf-8")) for a in sys.argv[1:]] or T; ruim = 0
    for ep in alvo:
        P = validar(ep, T); ruim += bool(P); print(("ERRO " if P else "ok   ") + ep["id"]); [print("   -", x) for x in P]
    sys.exit(bool(ruim))
