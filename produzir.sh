#!/bin/bash
# Episódio inteiro: roteiro → voz → cenas 3D → som → vídeo + capa. Uso: bash produzir.sh episodios/002-casa-de-praia   → saida/{video.mp4,capa.jpg,legenda.txt}
set -e; RAIZ=$(cd "$(dirname "$0")" && pwd); cd "$RAIZ"; D=$(python3 -m dvh.compilar "$1"); python3 -c "
import sys; from dvh.compilar import legenda; open('$D/legenda.txt','w').write(legenda('$1'))"
cd "$D"; python3 ../../motor/voz.py; python3 ../../motor/audio.py; node ../../motor/render.mjs tudo; bash ../../motor/montar.sh; python3 ../../motor/capa.py
A=$(python3 -c "import json;print(json.load(open('roteiro.json'))['arquivo'])"); mkdir -p "$RAIZ/saida"; mv "$A.mp4" "$RAIZ/saida/video.mp4"; mv "capa-$A.jpg" "$RAIZ/saida/capa.jpg"; cp legenda.txt conferencia.jpg "$RAIZ/saida/"
cd "$RAIZ"; python3 -m dvh.qa saida/video.mp4
