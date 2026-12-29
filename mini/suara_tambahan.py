# Suara untuk kalimat pola: tiap kalimat 3 suara acak dari suara latih. server/.venv/Scripts/python mini/suara_tambahan.py
import asyncio,io,os,sys,json,random,numpy as np,soundfile as sf,av,edge_tts
sys.path.insert(0,'mini');from kalimat import *
D='assets-src/mini/wav2/';J=json.load(open('mini/kalimat_tambahan.json',encoding='utf8'));V=[v for v in SUARA_E if v not in UJI];r=random.Random(3)
T=[(v,k,i,s) for k,L in J.items() for i,s in enumerate(L) for v in r.sample(V,3)]
async def satu(q,g):
    while not q.empty():
        v,k,i,s=q.get_nowait();p=f'{D}{v}/{k}-{i}.wav'
        if os.path.exists(p):continue
        for c in range(4):
            try:
                b=b''.join([x['data'] async for x in edge_tts.Communicate(s,v).stream() if x['type']=='audio']);R=av.AudioResampler('s16','mono',16000);x=[]
                for f in av.open(io.BytesIO(b)).decode(audio=0):x+=[h.to_ndarray()[0] for h in R.resample(f)]
                x=np.concatenate(x);a=np.where(abs(x.astype(int))>300)[0];sf.write(p,x[max(0,a[0]-800):a[-1]+1600],16000);break
            except Exception as e:
                await asyncio.sleep(1.5*(c+1))
                if c==3:g.append((v,s,type(e).__name__))
async def main():
    q=asyncio.Queue();g=[];[q.put_nowait(t) for t in T];[os.makedirs(D+v,exist_ok=True) for v in V]
    await asyncio.gather(*[satu(q,g) for _ in range(12)]);print(len(T),'gagal',len(g),g[:3])
asyncio.run(main())
