#!/bin/bash
# Junta seg/*.mp4 + brilho/vinheta + legendas + som. Uso (na pasta do episódio): bash ../../motor/montar.sh
set -e; M=$(cd "$(dirname "$0")" && pwd); python3 $M/legendas.py
OUT=$(python3 -c "import json;print(json.load(open('roteiro.json'))['arquivo'])").mp4
python3 -c "
import json
for s in json.load(open('timeline.json'))['shots']: print(f\"file 'seg/{s['n']}.mp4'\")" > lista.txt
FL="[0:v]split[a][b];[b]scale=270:480,format=gbrp,curves=all='0/0 0.62/0 0.85/0.5 1/1',gblur=sigma=9,scale=1080:1920:flags=bilinear[g];[a]format=gbrp[a2];[a2][g]blend=all_mode=screen:all_opacity=0.7,vignette=PI/7,ass=legendas.ass,format=yuv420p[o]"
ffmpeg -y -loglevel error -f concat -safe 0 -i lista.txt -i mixn.wav -filter_complex "$FL" -map "[o]" -map 1:a -c:v libx264 -crf 19 -preset veryfast -maxrate 14M -bufsize 20M -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 192k -shortest -movflags +faststart $OUT
rm -rf cf; mkdir cf; D=$(ffprobe -v error -show_entries format=duration -of csv=p=0 $OUT); python3 -c "
import json
for i,s in enumerate(json.load(open('timeline.json'))['shots']): print(f\"{i:02d} {s['a']+(s['b']-s['a'])*.75:.2f}\")" | while read i t; do ffmpeg -nostdin -y -loglevel error -ss $t -i $OUT -frames:v 1 -vf scale=270:-1 cf/$i.png; done; montage cf/*.png -tile 8x -geometry +4+4 conferencia.jpg; echo "$OUT ${D}s — olhe conferencia.jpg"
