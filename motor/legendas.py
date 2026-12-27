"""Legenda karaokê + títulos do roteiro.json → legendas.ass"""
import json,re
R=json.load(open('roteiro.json')); TL=json.load(open('timeline.json')); sh={s['n']:s for s in TL['shots']}
YC=R.get('y_legenda',1395); f=lambda t:f"{int(max(0,t)//3600)}:{int(max(0,t)//60)%60:02d}:{max(0,t)%60:05.2f}"
H="""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2
ScaledBorderAndShadow: yes
[V4+ Styles]
Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding
Style: legenda,Montserrat Black,88,&H00FFFFFF,0,&H00140A06,&H80000000,0,0,0,0,100,100,0,0,1,9,4,5,60,60,0,1
Style: titulo,Anton,150,&H00FFFFFF,0,&H00140A06,&H80000000,0,0,0,0,100,100,2,0,1,9,5,5,40,40,0,1
Style: faixa,Montserrat Black,60,&H00140A06,0,&H0033D6FF,&H0033D6FF,0,0,0,0,100,100,0,0,3,20,0,5,40,40,0,1
Style: legal,Montserrat SemiBold,46,&H00FFFFFF,0,&H00140A06,&H80000000,0,0,0,0,100,100,0,0,1,5,0,5,60,60,0,1
[Events]
Format: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text
"""
E=[]
def ev(a,b,st,x,y,txt,tags='',pop=1):
  p=r'\fscx60\fscy60\t(0,90,\fscx108\fscy108)\t(90,160,\fscx100\fscy100)' if pop else ''
  E.append(f"Dialogue: 1,{f(a)},{f(b)},{st},,0,0,0,,{{\\pos({x},{y}){p}{tags}}}{txt}")
num=lambda w:len(w)*(2.6 if re.search(r'\d',w) else 1)
for v in TL['voz']:
  ws=v['t'].replace('...',',').split(); ws=[w for w in ws]
  wt=[num(w)+1.2+(3.5 if w[-1] in ',:' else 5 if w[-1] in '.!?' and i<len(ws)-1 else 0) for i,w in enumerate(ws)]
  k=(v['b']-v['a']-.08)/sum(wt); tm=[]; c=v['a']
  for w in wt: tm.append(c); c+=w*k
  tm.append(v['b']+.1); ch=[[]]
  for i,w in enumerate(ws):
    cur=' '.join(ws[j] for j in ch[-1])
    if ch[-1] and (len(cur)+len(w)+1>17 or cur[-1] in ',.!?:') and cur!='R$': ch.append([])
    ch[-1].append(i)
  for g in ch:
    for n,i in enumerate(g):
      cl=lambda j:ws[j].upper().rstrip(',.:') if j==g[-1] else ws[j].upper()
      ev(tm[i],tm[i+1],'legenda',540,YC,' '.join((r'{\c&H33D6FF&}'+cl(j)+r'{\c&HFFFFFF&}') if j==i else cl(j) for j in g),pop=n==0)
for x in R.get('titulos',[]):
  s=sh[x['plano']]; x['em']=x.get('em',0)+x.get('rel',0)*(s['b']-s['a']); ev(s['a']+x['em'],min(s['b'],s['a']+x['ate']) if 'ate' in x else s['b'],x.get('estilo','titulo'),x.get('x',540),x['y'],x['t'],x.get('tags',''),x.get('estilo')!='legal')
open('legendas.ass','w').write(H+'\n'.join(E)); print(len(E),'eventos')
