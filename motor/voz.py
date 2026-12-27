"""Narração Kokoro + linha do tempo. Uso (na pasta do episódio): python3 ../../motor/voz.py [--so-tempo]
Lê roteiro.json, grava voz/*.wav e timeline.json (falas com início/fim/envelope da boca e planos)."""
import json,os,sys,glob,numpy as np,soundfile as sf
T=os.environ.get('DVH_TOOLS',os.path.expanduser('~/dvh_tools')); R=json.load(open('roteiro.json')); os.makedirs('voz',exist_ok=True)
if '--so-tempo' not in sys.argv:
  from kokoro_onnx import Kokoro
  k=Kokoro(f'{T}/kokoro.onnx',f'{T}/voices.bin'); cp='voz/cache.json'; C=json.load(open(cp)) if os.path.exists(cp) else {}
  for x in R['falas']:
    key=[x.get('fala',x['t']),x.get('voz','pm_alex'),x.get('v',1.0)]; f=f"voz/{x['n']}.wav"
    if C.get(x['n'])==key and os.path.exists(f): continue
    a,sr=k.create(key[0],voice=key[1],speed=key[2],lang='pt-br'); nz=np.where(np.abs(a)>.012)[0]; a=a[max(0,nz[0]-600):nz[-1]+1800]; sf.write(f,a,sr); C[x['n']]=key
  json.dump(C,open(cp,'w'),ensure_ascii=False)
t=R.get('inicio',.3); V=[]
for i,x in enumerate(R['falas']):
  a,sr=sf.read(f"voz/{x['n']}.wav"); t+=0 if i==0 else x.get('pausa',.16); n=sr//30; e=np.array([np.sqrt(np.mean(a[j:j+n]**2)) for j in range(0,len(a),n)]); e=np.clip(e/(np.percentile(e,92)+1e-6),0,1); e=np.convolve(np.pad(e,1,'edge'),[.25,.5,.25],'valid')
  V.append(dict(n=x['n'],a=round(t,3),b=round(t+len(a)/sr,3),t=x.get('legenda',x['t']),fala=x['t'],env=[round(float(q),2) for q in e])); t+=len(a)/sr
end=round((t+R.get('cauda',.6))*30)/30; g={v['n']:v for v in V}; P=[]
for i,p in enumerate(R['planos']):
  v=g[p['fala']]; P.append(dict(n=p['n'],a=0 if i==0 else round((v['a']+(v['b']-v['a'])*p.get('frac',0)+p.get('em',-.08))*30)/30))
for i,p in enumerate(P): p['b']=P[i+1]['a'] if i+1<len(P) else end; assert p['b']>p['a'],p
json.dump(dict(voz=V,shots=P,end=end),open('timeline.json','w'),ensure_ascii=False); print(f'duração {end:.1f}s'); print(' '.join(f"{p['n']}:{p['b']-p['a']:.1f}s" for p in P))
if '--ouvir' in sys.argv:  # transcreve para conferir a pronúncia
  import sherpa_onnx; from scipy.signal import resample_poly
  d=f'{T}/sherpa-onnx-whisper-base'; r=sherpa_onnx.OfflineRecognizer.from_whisper(encoder=d+'/base-encoder.int8.onnx',decoder=d+'/base-decoder.int8.onnx',tokens=d+'/base-tokens.txt',language='pt',num_threads=2)
  for x in V:
    a,sr=sf.read(f"voz/{x['n']}.wav",dtype='float32'); s=r.create_stream(); s.accept_waveform(16000,resample_poly(a,2,3).astype('float32')); r.decode_stream(s); print(f"{x['n']}: {s.result.text}")
