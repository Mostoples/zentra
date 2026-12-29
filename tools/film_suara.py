# Suara Tara untuk film (Piper, luring) + amplop mulut per frame -> assets-src/film/tara.wav, ucap.txt
# jalankan: server/.venv/Scripts/python tools/film_suara.py
import numpy as np,wave,os
from piper import PiperVoice,SynthesisConfig
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));V=PiperVoice.load(R+'/server/model/id_ID-news_tts-medium.onnx');sr=48000;o=np.zeros(sr*40)
for t,s in((18.9,'Halo! Aku Tara.'),(21.15,'Ceritakan apa saja.'),(22.95,'Aku mendengarkan, dan menemanimu hidup sehat.'),(33.7,'Sampai jumpa di Zentra.')):
    x=np.concatenate([c.audio_float_array for c in V.synthesize(s,SynthesisConfig(length_scale=1.04))]);n=int(len(x)*sr/V.config.sample_rate);x=np.interp(np.linspace(0,len(x)-1,n),np.arange(len(x)),x);x/=abs(x).max()*1.15;i=int(t*sr);o[i:i+n]+=x;print(s,round(t,2),'-',round(t+n/sr,2))
e=np.array([np.sqrt((o[max(0,int((f-.7)*sr/24)):int((f+.7)*sr/24)]**2).mean()) for f in range(960)]);e=np.clip(e/np.percentile(e[e>.01],88),0,1);e[e<.08]=0
open(R+'/assets-src/film/ucap.txt','w').write(repr([round(float(v),2) for v in e]))
w=wave.open(R+'/assets-src/film/tara.wav','wb');w.setnchannels(1);w.setsampwidth(2);w.setframerate(sr);w.writeframes((o*32767).astype('<i2').tobytes());w.close()
