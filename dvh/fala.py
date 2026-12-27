"""Texto da tela → texto falado: números, reais e siglas por extenso, para a voz não errar."""
import re
from num2words import num2words
SIGLAS = {"CPF": "cê pê éfe", "CNPJ": "cê ene pê jóta", "RG": "érre gê", "SMS": "ésse eme ésse", "MED": "méd", "QR Code": "quiú ár côude", "QR": "quiú ár", "R$": "", "WhatsApp": "uótsap", "app": "ápi", "link": "línqui", "site": "sáiti", "IMEI": "imêi", "B.O.": "bê ó"}
FEM = re.compile(r"^(horas?|vezes|vez|semanas?|pessoas?|casas?|contas?|vítimas?|mensagens|mensagem|ligações|ligação|caixas?|notas?|parcelas?|câmeras?|mulheres|mulher|famílias?|lojas?|compras?|transferências?|tarefas?|chaves?|diárias?|noites?|peças?|folhas?|fotos?|garrafas?|sacolas?|páginas?|semana)$", re.I)

def _n(s): return int(s.replace(".", ""))
def _ext(n, fem=False):
    x = num2words(n, lang="pt_BR")
    if fem: x = re.sub(r"\bum\b(?! mil)", "uma", x); x = re.sub(r"\bdois\b", "duas", x); x = x.replace("entos", "entas")
    return x

def falar(t: str) -> str:
    def real(m):
        n = _n(m[1]); c = m[2]; x = _ext(n) + (" de reais" if n >= 1_000_000 and n % 1_000_000 == 0 else " real" if n == 1 else " reais")
        return x + (f" e {_ext(int(c))} centavos" if c and int(c) else "")
    t = re.sub(r"R\$\s?(\d{1,3}(?:\.\d{3})+|\d+)(?:,(\d{2}))?", real, t)
    t = re.sub(r"(\d+)\s?%", lambda m: _ext(int(m[1])) + " por cento", t)
    t = re.sub(r"\b(\d{1,2})h(\d{2})?\b", lambda m: _ext(int(m[1]), True) + (" hora" if m[1] == "1" else " horas") + (f" e {_ext(int(m[2]))}" if m[2] and int(m[2]) else ""), t)
    t = re.sub(r"(\d{1,3}(?:\.\d{3})+|\d+)(\s+)([\wÀ-ÿ]+)", lambda m: _ext(_n(m[1]), bool(FEM.match(m[3]))) + m[2] + m[3], t)
    t = re.sub(r"\d{1,3}(?:\.\d{3})+|\d+", lambda m: _ext(_n(m[0])), t)
    for a, b in sorted(SIGLAS.items(), key=lambda x: -len(x[0])):
        if b: t = re.sub(rf"(?<![\wÀ-ÿ]){re.escape(a)}(?![\wÀ-ÿ])", b, t)
    return re.sub(r"\s+", " ", t).strip()
