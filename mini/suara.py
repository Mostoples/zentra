# Data suara sintetis: server/.venv/Scripts/python mini/suara.py -> assets-src/mini/wav/<suara>/<kelas>-<n>.wav (16 kHz mono)
import asyncio,io,os,sys,numpy as np,soundfile as sf,av
sys.path.insert(0,'mini');from kalimat import *;import edge_tts
D='assets-src/mini/wav/'
tugas=[(k,i,s) for k,v in K.items() for i,s in enumerate(v)]+[('lain',i,s) for i,s in enumerate(LAIN)]
def simpan(p,b):
    r=av.AudioResampler('s16','mono',16000);x=[]
    for f in av.open(io.BytesIO(b)).decode(audio=0):x+=[g.to_ndarray()[0] for g in r.resample(f)]
    x=np.concatenate(x);a=np.where(abs(x.astype(int))>300)[0];x=x[max(0,a[0]-800):a[-1]+1600];sf.write(p,x,16000)
async def satu(q,g):
    while not q.empty():
        v,k,i,s=q.get_nowait();p=f'{D}{v}/{k}-{i}.wav'
        if os.path.exists(p):continue
        for c in range(3):
            try:
                b=b''.join([x['data'] async for x in edge_tts.Communicate(s,v).stream() if x['type']=='audio']);simpan(p,b);break
            except Exception as e:
                await asyncio.sleep(1.5*(c+1))
                if c==2:g.append((v,s,type(e).__name__))
async def main():
    q=asyncio.Queue();g=[]
    for v in SUARA_E:
        os.makedirs(D+v,exist_ok=True)
        for t in tugas:q.put_nowait((v,*t))
    await asyncio.gather(*[satu(q,g) for _ in range(12)]);print('gagal',len(g),g[:3])
asyncio.run(main())
from piper import PiperVoice,SynthesisConfig
V=PiperVoice.load('server/model/id_ID-news_tts-medium.onnx')
for n,(ls,ns,nw) in enumerate(((1,.667,.8),(1.2,.9,1),(.85,.8,1))):
    os.makedirs(f'{D}piper{n}',exist_ok=True)
    for k,i,s in tugas:
        x=np.concatenate([c.audio_float_array for c in V.synthesize(s,SynthesisConfig(length_scale=ls,noise_scale=ns,noise_w_scale=nw))]);m=int(len(x)*16000/V.config.sample_rate);sf.write(f'{D}piper{n}/{k}-{i}.wav',np.interp(np.linspace(0,len(x)-1,m),np.arange(len(x)),x)*.8,16000)
print('selesai',len(tugas),'kalimat')
