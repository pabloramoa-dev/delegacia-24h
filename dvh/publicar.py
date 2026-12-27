"""Publica no Instagram pela API oficial da Meta. Toda chamada passa por meta_guard (trava contra bloqueio da conta).
python -m dvh.publicar destino
python -m dvh.publicar reel  --episodio ID --video-url U --capa-url C --legenda arquivo.txt
python -m dvh.publicar story --episodio ID --video-url U"""
import argparse, os, time
from . import fila
from .meta_guard import chamar, exigir_sem_trava
ESPERADO = (os.environ.get("EXPECTED_IG_USERNAME") or "delegacia24h").lstrip("@").casefold()

def cfg():
    u, t = os.environ.get("IG_USER_ID"), os.environ.get("IG_ACCESS_TOKEN")
    if not u or not t: raise SystemExit("IG_USER_ID/IG_ACCESS_TOKEN ausentes nos Secrets")
    host = "graph.instagram.com" if t.startswith("IG") else "graph.facebook.com"
    return u, t, f"https://{host}/{os.environ.get('META_GRAPH_VERSION') or 'v26.0'}"
def destino():
    u, t, b = cfg(); d = chamar("GET", f"{b}/{u}", operacao="verificar_destino", seguro_repetir=True, params={"fields": "id,username", "access_token": t})
    if (d.get("username") or "").casefold() != ESPERADO: raise SystemExit(f"DESTINO BLOQUEADO: a conta é {d.get('username')!r}, esperado {ESPERADO!r}")
    print("destino verificado:", d["username"]); return d
def repetida(leg):
    u, t, b = cfg(); n = lambda s: " ".join((s or "").split()).casefold()[:180]
    r = chamar("GET", f"{b}/{u}/media", operacao="listar_midias", seguro_repetir=True, params={"fields": "id,caption", "limit": "40", "access_token": t})
    return next((x["id"] for x in r.get("data", []) if x.get("caption") and n(x["caption"]) == n(leg)), None)
def espera(c, s=600):
    _, t, b = cfg(); fim = time.time() + s
    while time.time() < fim:
        e = chamar("GET", f"{b}/{c}", operacao="status_container", seguro_repetir=True, params={"fields": "status_code", "access_token": t}).get("status_code")
        if e == "FINISHED": return
        if e in ("ERROR", "EXPIRED"): raise RuntimeError(f"container {e}")
        time.sleep(10)
    raise TimeoutError("a Meta não terminou de processar o vídeo")
def reel(ep, video, capa, leg):
    exigir_sem_trava(); destino(); ja = repetida(leg)
    if ja: fila.registrar(ep, "publicado", media_id=ja, obs="já estava no perfil"); raise SystemExit(f"DUPLICATA BLOQUEADA: legenda já publicada ({ja}); episódio marcado como publicado")
    u, t, b = cfg(); corpo = {"media_type": "REELS", "video_url": video, "caption": leg, "share_to_feed": "true", "is_ai_generated": "true", "access_token": t}
    if capa: corpo["cover_url"] = capa
    c = chamar("POST", f"{b}/{u}/media", operacao="criar_container", seguro_repetir=True, data=corpo)["id"]; espera(c)
    fila.registrar(ep, "publicando")
    try: m = chamar("POST", f"{b}/{u}/media_publish", operacao="media_publish", seguro_repetir=False, data={"creation_id": c, "access_token": t})["id"]
    except BaseException: fila.registrar(ep, "incerto"); raise  # pode ter ido ao ar: nunca repetir às cegas
    fila.registrar(ep, "incerto", media_id=m)
    d = chamar("GET", f"{b}/{m}", operacao="confirmar_media", seguro_repetir=True, params={"fields": "id,permalink", "access_token": t})
    fila.registrar(ep, "publicado", media_id=m, link=d.get("permalink")); print("PUBLICADO", m, d.get("permalink"))
    if os.environ.get("GITHUB_STEP_SUMMARY"): open(os.environ["GITHUB_STEP_SUMMARY"], "a").write(f"### Publicado: {d.get('permalink')}\n")
def story(ep, video):
    if fila.ler().get(ep, {}).get("story"): return print("Story já publicado")
    u, t, b = cfg(); c = chamar("POST", f"{b}/{u}/media", operacao="criar_story", seguro_repetir=True, data={"media_type": "STORIES", "video_url": video, "access_token": t})["id"]; espera(c)
    d = fila.ler(); d[ep]["story"] = "enviando"; fila.gravar(d); m = chamar("POST", f"{b}/{u}/media_publish", operacao="story_publish", seguro_repetir=False, data={"creation_id": c, "access_token": t})["id"]; d[ep]["story"] = m; fila.gravar(d); print("STORY", m)
if __name__ == "__main__":
    p = argparse.ArgumentParser(); p.add_argument("acao", choices=["destino", "reel", "story"]); [p.add_argument(x) for x in ("--episodio", "--video-url", "--capa-url", "--legenda")]; a = p.parse_args()
    if a.acao == "destino": destino()
    elif a.acao == "reel": reel(a.episodio, a.video_url, a.capa_url, open(a.legenda, encoding="utf-8").read().strip())
    else: story(a.episodio, a.video_url)
