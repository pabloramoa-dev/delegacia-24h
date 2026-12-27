import copy, datetime as dt, json, sys
from pathlib import Path
import pytest
R = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(R))
from dvh import compilar, fila, publicar, validar
from dvh.fala import falar
EPS = [p.name for p in (R / "episodios").glob("*") if (p / "episodio.json").exists()]
ler = lambda e: json.loads((R / "episodios" / e / "episodio.json").read_text("utf-8"))

def test_todos_validos():
    T = validar.todos()
    for e in T: assert validar.validar(e, T) == [], e["id"]
@pytest.mark.parametrize("e", EPS)
def test_compila_com_encerramento(e, tmp_path):
    d = compilar.compilar(R / "episodios" / e, tmp_path / e); r = json.loads((d / "roteiro.json").read_text("utf-8")); f = [x["t"] for x in r["falas"]]
    assert f[-1] == "Siga o canal, para você não cair em novos golpes!" and f[-2] == compilar.FICCAO
    assert {p["n"] for p in r["planos"]} == {c["id"] for c in json.loads((d / "cenas.json").read_text("utf-8"))["cenas"]}
    leg = compilar.legenda(R / "episodios" / e); assert "obra de ficção" in leg and "Código Penal" in leg and len(leg) < 2200
def test_episodio_manual_tem_encerramento():
    r = json.loads((R / "episodios/001-falsa-central/roteiro.json").read_text("utf-8")); assert r["falas"][-1]["n"] == "siga"
def test_numeros_falados():
    assert falar("Pagou R$ 1.900, às 18h10.") == "Pagou mil e novecentos reais, às dezoito horas e dez."; assert falar("2 semanas e 21 anos") == "duas semanas e vinte e um anos"
@pytest.mark.parametrize("muda,parte", [(lambda e: e["cenas"][0].update(t="O Itaú ligou para ela."), "marca"), (lambda e: e["cenas"][2].update(t="Pegou de 4 a 8 anos."), "pena"), (lambda e: e.update(lei="inventada"), "lei"), (lambda e: e["cenas"][1]["plano"].update(cenario="lua"), "cenario"), (lambda e: e["elenco"].update(helena={}), "helena")])
def test_validador_barra(muda, parte):
    e = copy.deepcopy(ler("003-mae-troquei-de-numero")); muda(e); assert any(parte in x for x in validar.validar(e))
def test_trava(monkeypatch, tmp_path):
    h = lambda s: dt.datetime.fromisoformat(f"2026-12-28T{s}:00-03:00"); monkeypatch.setattr(fila, "ARQ", tmp_path / "f.json"); monkeypatch.setenv("AUTOMATION_ENABLED", "false"); monkeypatch.setattr(fila, "agora", lambda: h("18:50"))
    assert fila.trava("schedule", False, None)["seguir"] == "nao"; assert fila.trava("workflow_dispatch", False, None) == dict(seguir="sim", publicar="nao", motivo="manual")
    monkeypatch.setenv("AUTOMATION_ENABLED", "true"); assert fila.trava("repository_dispatch", False, None)["publicar"] == "sim"
    fila.registrar("001-falsa-central", "publicado"); assert fila.trava("schedule", False, None)["seguir"] == "nao"; assert "001-falsa-central" not in fila.prontos()
    monkeypatch.setattr(fila, "agora", lambda: h("09:00")); fila.gravar({}); assert "janela" in fila.trava("schedule", False, None)["motivo"]
def test_nao_publica_em_outra_conta(monkeypatch):
    monkeypatch.setenv("IG_USER_ID", "1"); monkeypatch.setenv("IG_ACCESS_TOKEN", "EAAx"); monkeypatch.setattr(publicar, "chamar", lambda *a, **k: {"username": "previsaorj"})
    with pytest.raises(SystemExit): publicar.destino()
def test_reel_registra_e_rotula_ia(monkeypatch, tmp_path):
    monkeypatch.setattr(fila, "ARQ", tmp_path / "f.json"); monkeypatch.setenv("IG_USER_ID", "1"); monkeypatch.setenv("IG_ACCESS_TOKEN", "EAAx"); V = []
    def ch(m, u, operacao, **k): V.append((operacao, k)); return {"verificar_destino": {"username": "delegacia24h"}, "listar_midias": {"data": []}, "criar_container": {"id": "c"}, "status_container": {"status_code": "FINISHED"}, "media_publish": {"id": "9"}, "confirmar_media": {"id": "9", "permalink": "x"}}[operacao]
    monkeypatch.setattr(publicar, "chamar", ch); monkeypatch.setattr(publicar, "exigir_sem_trava", lambda: None); publicar.reel("002", "v", "c", "oi"); assert fila.ler()["002"]["status"] == "publicado"; assert dict(V)["criar_container"]["data"]["is_ai_generated"] == "true"; assert dict(V)["media_publish"]["seguro_repetir"] is False
