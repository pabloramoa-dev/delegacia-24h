"""Capa do Instagram 1080x1920 → capa-<arquivo>.jpg, e capa_teste.jpg (inteira, corte 3:4 da grade, miniatura).
Precisa da função planos.capa no episodio.js e, no roteiro.json:
"capa": {"selo":"GOLPE DO PIX","linhas":["O ADVOGADO","ERA FALSO"],"tam":[270,330],"cores":["branco","amarelo"],"y":1260}
Uso (na pasta do episódio): python3 ../../motor/capa.py"""
import json, os, subprocess
M = os.path.dirname(os.path.abspath(__file__)); run = lambda *a: subprocess.run(a, check=True)
R = json.load(open('roteiro.json')); c = R['capa']; COR = dict(branco='FFFFFF', amarelo='33D6FF', vermelho='4A3BFF', verde='7BE05A')
run('node', f'{M}/render.mjs', 'capa')
H = """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2
ScaledBorderAndShadow: yes
[V4+ Styles]
Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding
Style: t,Anton,200,&H00FFFFFF,0,&H00100804,&H90000000,0,0,0,0,100,100,1,0,1,13,8,5,40,40,0,1
Style: s,Montserrat Black,58,&H00140A06,0,&H0033D6FF,&H0033D6FF,0,0,0,0,100,100,0,0,3,20,0,5,40,40,0,1
[Events]
Format: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text
"""
L = c['linhas']; T = c.get('tam', [200] * len(L)); K = c.get('cores', ['branco'] * len(L)); y = c.get('y', 1260); E = []
ev = lambda st, y, tags, t: E.append(f"Dialogue: 1,0:00:00.00,0:00:09.00,{st},,0,0,0,,{{\\pos(540,{y:.0f}){tags}}}{t}")
if c.get('selo'): ev('s', y - T[0] * .5 - 55, '', c['selo'])
for i, l in enumerate(L):
    ev('t', y, f"\\fs{T[i]}\\c&H{COR[K[i]]}&", l)
    if i + 1 < len(L): y += (T[i] + T[i + 1]) * .425
if y + T[-1] * .38 > 1660: print('AVISO: título será cortado na grade do perfil')
open('capa.ass', 'w').write(H + '\n'.join(E)); O = f"capa-{R['arquivo']}.jpg"
FL = "[0:v]split[a][b];[b]scale=270:480,format=gbrp,curves=all='0/0 0.62/0 0.85/0.5 1/1',gblur=sigma=9,scale=1080:1920:flags=bilinear[g];[a]format=gbrp[a2];[a2][g]blend=all_mode=screen:all_opacity=0.7,vignette=PI/7,ass=capa.ass,format=yuvj444p[o]"
run('ffmpeg', '-y', '-loglevel', 'error', '-i', 'capa_base.jpg', '-filter_complex', FL, '-map', '[o]', '-frames:v', '1', '-update', '1', '-q:v', '2', O)
corte = ['(', O, '-gravity', 'center', '-crop', '1080x1440+0+0', '+repage']
run('convert', O, *corte, ')', *corte, '-resize', '270x', ')', '-background', '#222', '-gravity', 'center', '+append', '-resize', '1500x', 'capa_teste.jpg')
print(O, '— olhe capa_teste.jpg')
