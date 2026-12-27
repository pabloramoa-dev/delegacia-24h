"""Roteiro em texto corrido, para leitura: python -m dvh.texto episodios/xxx"""
import json, sys
from pathlib import Path
from .compilar import LEIS, cenas_finais
ep = json.loads((Path(sys.argv[1]) / "episodio.json").read_text("utf-8")); print(f"## {ep['titulo']}\n\nTema: {ep.get('tema', '-')} | Crime: {LEIS[ep['lei']]['nome']} | Nota da revisão: {ep.get('nota', '-')}\n")
for c in ep["cenas"] + cenas_finais(ep): print(f"- {'**' + c['voz'].title() + ':** ' if c.get('voz') else ''}{c['t']}")
print("\nPara não usar este roteiro, apague a pasta do episódio ou me peça para trocar.")
