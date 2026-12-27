#!/bin/bash
# Ferramentas gratuitas: three.js, puppeteer, voz Kokoro. Uso: bash motor/preparar.sh   (OUVIR=1 instala também a transcrição de conferência)
set -e; T=${DVH_TOOLS:-$HOME/dvh_tools}; mkdir -p $T; cd $T
[ -f package.json ] || echo "{\"name\":\"estudio\",\"private\":true}" > package.json; [ -d node_modules/three ] || npm i three@0.188.0 puppeteer-core@26.3.0 esbuild@0.28.2 >/dev/null
R=https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0
[ -s kokoro.onnx ] || curl -fsSL --retry 3 -o kokoro.onnx $R/kokoro-v1.0.onnx; [ -s voices.bin ] || curl -fsSL --retry 3 -o voices.bin $R/voices-v1.0.bin
if [ "$OUVIR" = 1 ] && [ ! -d sherpa-onnx-whisper-base ]; then pip install -q sherpa-onnx; curl -fsSL https://github.com/k2-fsa/sherpa-onnx/releases/download/asr-models/sherpa-onnx-whisper-base.tar.bz2 | tar xj; fi
echo "ferramentas em $T"
