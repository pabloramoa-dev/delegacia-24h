"""Trilha original por clima + efeitos sintetizados + voz → mixn.wav (-14 LUFS). Sem samples: tudo livre de direitos.
Climas: misterio, memoria, golpe, investigacao, acao, silencio. Efeitos: ver dicionário FX."""
import json,subprocess,re,numpy as np,soundfile as sf
from scipy.signal import butter,sosfilt,resample_poly
SR=48000; R=json.load(open('roteiro.json')); TL=json.load(open('timeline.json')); N=int(TL['end']*SR); T=np.arange(N)/SR; sh={s['n']:s for s in TL['shots']}; rg=np.random.default_rng(3); pi2=2*np.pi
flt=lambda x,f,k='low',o=3:sosfilt(butter(o,f,k,fs=SR,output='sos'),x); tt=lambda d:np.arange(int(d*SR))/SR; no=lambda n:220*2**(n/12); noise=lambda t:rg.normal(size=len(t))
def put(b,x,t,g=1):
  i=int(t*SR)
  if i<0: x=x[-i:]; i=0
  n=min(len(x),len(b)-i)
  if n>0: b[i:i+n]+=x[:n]*g
def kick(): t=tt(.4); return np.tanh(2*np.sin(pi2*(44*t+4*(1-np.exp(-28*t))))*np.exp(-7*t))
def piano(n,d=2.6): t=tt(d); f=no(n); return (np.sin(pi2*f*t)+.4*np.sin(pi2*2*f*t)*np.exp(-2*t)+.15*np.sin(pi2*3*f*t)*np.exp(-4*t))*np.exp(-1.7*t)*np.minimum(1,t/.006)
def pluck(n,d=.35): t=tt(d); f=no(n); return flt(np.sign(np.sin(pi2*f*t))+np.sign(np.sin(pi2*f*1.005*t)),1400)*np.exp(-9*t)*.35
def pad(ns,d): t=tt(d); x=sum(np.sin(pi2*no(n)*t*(1+.002*s)+s)+.5*np.sin(pi2*no(n)*2*t+s) for n in ns for s in(0,1.7)); return x*np.minimum(1,np.minimum(t/.7,(d-t)/.7))/len(ns)
def hat(): t=tt(.04); return flt(noise(t),8000,'high')*np.exp(-90*t)
def bass(n,d=.3): t=tt(d); return np.tanh(2.5*np.sin(pi2*no(n)*t))*np.exp(-6*t)
b=60/96; prog=[(-12,-9,-5),(-16,-12,-9),(-19,-16,-12),(-14,-10,-7)]; K,HH=kick(),hat(); L={}
def camada(n,fn):
  m=np.zeros(N+4*SR)
  for i in range(int(TL['end']/(4*b))+1): fn(m,i*4*b,prog[i%4],i)
  L[n]=m[:N]
def misterio(m,t,c,i):
  put(m,pad([c[0]-12,c[0],c[1]],4*b+.6),t,.16)
  for j,q in enumerate((c[2]+12,c[1]+12)): put(m,piano(q),t+j*2*b,.16)
  for j in range(8): put(m,HH,t+j*b/2,.05)
def memoria(m,t,c,i):
  put(m,pad(c,4*b+.6),t,.13)
  for j,q in enumerate((c[0],c[2],c[1]+12,c[2])): put(m,piano(q+12),t+j*b,.2)
def golpe(m,t,c,i):
  put(m,pad([c[0]-12,c[1]],4*b+.6),t,.12)
  for j in range(16): put(m,pluck([c[0],c[0],c[1],c[0],c[2],c[0],c[1],c[0]+1][j%8]),t+j*b/4,.32)
  for j in(0,2): put(m,K,t+j*b,.6)
  for j in range(8): put(m,HH,t+j*b/2+b/4,.12)
def investigacao(m,t,c,i):
  put(m,pad([c[0]-12,c[2]],4*b+.6),t,.12)
  for j in(0,1.5,2,3.5): put(m,bass(c[0]-12),t+j*b,.42)
  for j in range(4): put(m,K,t+j*b,.45)
  for j in range(16): put(m,HH,t+j*b/4,.12 if j%2 else .05)
  for j in range(8): put(m,pluck([c[0]+12,c[2],c[1]+12,c[2]][j%4]),t+j*b/2,.2)
def acao(m,t,c,i):
  for j in range(16): put(m,bass(c[0]-12,.14),t+j*b/4,.38)
  for j in range(8): put(m,K,t+j*b/2,.5)
  for j in range(16): put(m,HH,t+j*b/4,.12)
  put(m,pad([c[0],c[0]+1],4*b+.4),t,.09)
for n,fn in(('misterio',misterio),('memoria',memoria),('golpe',golpe),('investigacao',investigacao),('acao',acao)): camada(n,fn)
w=np.hanning(int(.22*SR)); w/=w.sum(); mus=np.zeros(N)
for n,m in L.items():
  g=np.zeros(N)
  for p,c in R['trilha'].items():
    if c==n: g[int(sh[p]['a']*SR):int(sh[p]['b']*SR)]=1
  mus+=m*np.convolve(g,w,'same')/max(.02,np.sqrt(np.mean(m**2)))*.11
v=np.zeros(N+SR)
for x in TL['voz']:
  a,sr=sf.read(f"voz/{x['n']}.wav"); a=flt(resample_poly(a,2,1),85,'high'); a=a+.25*flt(a,3000,'high',1); put(v,a/np.sqrt(np.mean(a**2))*.13,x['a'])
v=v[:N]; e=np.sqrt(np.maximum(0,sosfilt(butter(1,5,fs=SR,output='sos'),v**2))); duck=1-.55*np.clip(e/.06,0,1)
def seq(fn,n,dt): 
  o=np.zeros(int((n*dt+1)*SR)); [put(o,fn(i),i*dt) for i in range(n)]; return o
def bip(f,d=.1,k=30): t=tt(d); return np.sin(pi2*f*t)*np.exp(-k*t)
def notif(n): return seq(lambda i:bip([1319,1760][i],.35,11)+.3*bip([2638,3520][i],.35,16),2,.11)*.5
def pop(n): t=tt(.09); return np.sin(pi2*(620*t+2600*t*t))*np.exp(-30*t)*.5
def whoosh(n): t=tt(.6); return flt(noise(t),[300,2500],'band')*np.sin(np.pi*t/.6)**2*.8
def impacto(n): t=tt(1.8); return np.tanh(2*np.sin(pi2*(34*t+4*(1-np.exp(-18*t)))))*np.exp(-3*t)*.9+flt(noise(t),500)*np.exp(-9*t)*2
def caixa(n): t=tt(.7); return (sum(np.sin(pi2*f*t) for f in(2093,2637,3136)))*np.exp(-7*t)*.13+flt(noise(t),5000,'high')*np.exp(-40*t)*.2
def contador(n): return seq(lambda i:bip(900-i*28,.05,60)*.35,n or 14,.1)
def relogio(n): return seq(lambda i:flt(noise(tt(.03)),2500,'high')*np.exp(-150*tt(.03))*.6,n or 6,.5)
def coracao(n): return seq(lambda i:bip(56,.22,16)*(1 if i%2==0 else .7),(n or 4)*2,.31)*.9
def sirene(n): t=tt(n or 3); f=780+190*np.sign(np.sin(pi2*1.1*t)); f=np.convolve(f,np.ones(1200)/1200,'same'); return flt(np.sin(np.cumsum(f)/SR*pi2),1300)*np.minimum(1,np.minimum(t/.2,(t[-1]-t)/.6))*.13
def som_chuva(n): t=tt(n or 4); return flt(noise(t),[600,7000],'band')*np.minimum(1,np.minimum(t/.3,(t[-1]-t)/.5))*.045
def trovao(n): t=tt(2.6); return flt(noise(t),140)*np.exp(-1.6*t)*(1+.6*np.sin(9*t))*3.2
def radar(n): t=tt(.9); return np.sin(pi2*1180*t)*np.exp(-6*t)*.18
def desliga(n): t=tt(.6); return np.sin(pi2*(700*t-520*t*t))*np.exp(-4*t)*.35
def grade(n): t=tt(1.1); return sum(np.sin(pi2*f*t) for f in(311,487,733,1129))*np.exp(-6*t)*.16+flt(noise(t),900)*np.exp(-22*t)*1.6
def suspense(n): d=n or 3; t=tt(d); ph=np.cumsum(90+260*(t/d)**2)/SR*pi2; return (np.sin(ph)+np.sin(ph*1.06))*(t/d)**2*.2
def toque(n):  # telefone fixo
  t=tt(1.0); return (np.sin(pi2*1180*t)+np.sin(pi2*1480*t)+.4*np.sin(pi2*2960*t))*(.5+.5*np.sign(np.sin(pi2*21*t)))*np.minimum(1,(1-t)/.12)*.15
def galo(n):  # co-co-ri-cooo sintetizado
  o=np.zeros(int(2.3*SR))
  for t0,d,f0,f1,f2 in((0,.16,520,680,560),(.2,.14,600,760,640),(.38,.26,700,1020,900),(.68,1.15,820,1010,520)):
    t=tt(d); k=t/d; f=np.interp(k,[0,.3,1],[f0,f1,f2])*(1+.012*np.sin(pi2*27*t)); p=np.cumsum(f)/SR*pi2; x=sum(np.sin(h*p)/h**.75*a for h,a in((1,.6),(2,1),(3,.9),(4,.6),(5,.4),(6,.25)))+.25*noise(t); put(o,flt(x,[500,4200],'band')*np.minimum(1,np.minimum(t/.025,(d-t)/.09)),t0,.3)
  return o
def espera(n):  # musiquinha de espera original, som de telefone
  o=np.zeros(int(((n or 3)+1)*SR)); mel=[0,4,7,12,11,7,4,7,2,5,9,14,12,9,5,7]
  for i in range(int((n or 3)/.19)): t=tt(.4); f=no(mel[i%16]+12); put(o,(np.sin(pi2*f*t)+.3*np.sin(pi2*3*f*t))*np.exp(-8*t),i*.19,.3)
  return flt(o,[350,3200],'band')
def tesoura(n): t=tt(.16); return flt(noise(t),2800,'high')*(np.exp(-45*t)+.9*np.exp(-60*np.abs(t-.08)))*.6
def teclas(n): return seq(lambda i:(np.sin(pi2*[770,852,697,941][i%4]*tt(.12))+np.sin(pi2*[1336,1209,1477,1336][i%4]*tt(.12)))*.16,n or 4,.2)
def motor(n): t=tt(n or 2); f=np.interp(t/t[-1],[0,.4,1],[55,95,125]); p=np.cumsum(f)/SR*pi2; return flt(np.sign(np.sin(p))+.5*noise(t),900)*np.minimum(1,np.minimum(t/.1,(t[-1]-t)/.8))*.2
FX=dict(toque=toque,galo=galo,espera=espera,tesoura=tesoura,teclas=teclas,motor=motor,notificacao=notif,pop=pop,whoosh=whoosh,impacto=impacto,caixa=caixa,contador=contador,relogio=relogio,coracao=coracao,sirene=sirene,chuva=som_chuva,trovao=trovao,radar=radar,desliga=desliga,grade=grade,suspense=suspense)
fx=np.zeros(N+SR)
for s in R.get('sons',[]): put(fx,FX[s['s']](s.get('n')),sh[s['plano']]['a']+s.get('em',0)+s.get('rel',0)*(sh[s['plano']]['b']-sh[s['plano']]['a']),s.get('g',1))
m=mus*duck*.6; mix=v+m+fx[:N]*.5; d=int(.011*SR); st=flt(m,1500,'high')*.25; o=np.stack([mix,mix],1); o[d:,1]+=st[:-d]; o[d:,0]-=st[:-d]; fim=int(.5*SR); o[-fim:]*=np.linspace(1,0,fim)[:,None]
sf.write('mix.wav',np.tanh(o*1.1)*.9,SR); lufs=lambda f:float(re.findall(r'I:\s+(-?[\d.]+) LUFS',subprocess.run(['ffmpeg','-i',f,'-af','ebur128','-f','null','-'],capture_output=True,text=True).stderr)[-1])
g=-13.6-lufs('mix.wav'); subprocess.run(['ffmpeg','-y','-loglevel','error','-i','mix.wav','-af',f'volume={g}dB,alimiter=limit=0.86:attack=3:release=60:level=0','mixn.wav'],check=True); print('LUFS',lufs('mixn.wav'))
