"""Folha de conferência com legendas e títulos, sem renderizar o vídeo: python3 ../../motor/folha.py [frac]  (depois de render.mjs teste)"""
import json,subprocess,glob,sys,re
T={s['n']:s for s in json.load(open('timeline.json'))['shots']}; fr=float(sys.argv[1]) if len(sys.argv)>1 else .6
subprocess.run('python3 '+__file__.replace('folha','legendas')+'>/dev/null; rm -f st/L_*',shell=True)
for f in sorted(glob.glob('st/*.jpg')):
  s=T[re.search(r'_(\w+)\.jpg',f)[1]]; t=s['a']+(s['b']-s['a'])*fr
  subprocess.run(['ffmpeg','-y','-loglevel','error','-i',f,'-vf',f'setpts=PTS+{t}/TB,ass=legendas.ass,scale=300:-1','-frames:v','1',f.replace('st/','st/L_').replace('.jpg','.png')],check=True)
subprocess.run('montage st/L_*.png -tile 7x -geometry +3+3 folha.jpg',shell=True)
