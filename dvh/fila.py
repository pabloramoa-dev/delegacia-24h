"""Fila de episódios. A ordem é a do nome da pasta; o estado fica em data/fila.json.
python -m dvh.fila proximo | resumo | trava | registrar <id> <status> [media_id]"""
import datetime as dt, json, os, sys
from pathlib import Path
RAIZ = Path(__file__).resolve().parents[1]; ARQ = Path(os.environ.get("DVH_FILA") or RAIZ / "data/fila.json"); BRT = dt.timezone(dt.timedelta(hours=-3))
def agora(): return dt.datetime.now(BRT)
def ler(): return json.loads(ARQ.read_text("utf-8")) if ARQ.exists() else {}
def gravar(d): ARQ.parent.mkdir(exist_ok=True); ARQ.write_text(json.dumps(d, ensure_ascii=False, indent=1, sort_keys=True) + "\n", "utf-8")
def pastas(): return [p.name for p in sorted((RAIZ / "episodios").iterdir()) if (p / "episodio.json").exists() or (p / "roteiro.json").exists()]
def prontos(): d = ler(); return [p for p in pastas() if d.get(p, {}).get("status", "pronto") == "pronto"]
def publicado_hoje(): h = agora().date().isoformat(); return [k for k, v in ler().items() if v.get("status") in ("publicado", "incerto", "publicando") and str(v.get("em", ""))[:10] == h]
def registrar(i, status, **x): d = ler(); d[i] = {**d.get(i, {}), "status": status, "em": agora().isoformat(timespec="seconds"), **{k: v for k, v in x.items() if v}}; gravar(d)
def saida(**k):
    for a, b in k.items(): print(f"{a}={b}")
    if os.environ.get("GITHUB_OUTPUT"):
        with open(os.environ["GITHUB_OUTPUT"], "a") as f: [f.write(f"{a}={b}\n") for a, b in k.items()]
def trava(evento, publicar, episodio, alvo="19:00", preparo=25, prazo="22:30"):
    """Decide se esta execução segue e se publica. Manual nunca espera nem é barrado pela janela, mas só publica se marcado."""
    manual = evento == "workflow_dispatch"; ligado = os.environ.get("AUTOMATION_ENABLED") == "true"; n = agora(); m = lambda s: n.replace(hour=int(s[:2]), minute=int(s[3:]), second=0, microsecond=0)
    if manual: return dict(seguir="sim", publicar="sim" if publicar else "nao", motivo="manual")
    if not ligado: return dict(seguir="nao", publicar="nao", motivo="AUTOMATION_ENABLED diferente de true")
    if publicado_hoje(): return dict(seguir="nao", publicar="nao", motivo="ja saiu episodio hoje")
    if not m(alvo) - dt.timedelta(minutes=preparo) <= n <= m(prazo): return dict(seguir="nao", publicar="nao", motivo=f"fora da janela ({n:%H:%M})")
    return dict(seguir="sim", publicar="sim", motivo="automatico")
if __name__ == "__main__":
    a = sys.argv[1]
    if a == "proximo": e = os.environ.get("EPISODIO", "").strip(); P = prontos(); i = next((p for p in pastas() if e and p.startswith(e)), None) if e else (P[0] if P else None); (saida(episodio=i) if i else sys.exit("fila vazia ou episódio não encontrado"))
    elif a == "resumo": P = prontos(); saida(prontos=len(P)); print("\n".join(P), file=sys.stderr)
    elif a == "trava": saida(**trava(os.environ.get("EVENTO", ""), os.environ.get("IN_PUBLICAR") == "true", os.environ.get("EPISODIO")))
    elif a == "registrar": registrar(sys.argv[2], sys.argv[3], media_id=sys.argv[4] if len(sys.argv) > 4 else None)
