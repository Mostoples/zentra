"""Uji Tara Mini di peramban lewat mikrofon palsu Chrome: python tools/uji_mini.py [suara] (serve.mjs 5055 harus hidup)
Memutar rekaman data uji sebagai mikrofon, lalu memeriksa giliran bicara, tebakan, dan bahwa tidak ada suara yang dikirim."""
import sys,os,tempfile,numpy as np,soundfile as sf
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0,'mini');from kalimat import K,LAIN
from playwright.sync_api import sync_playwright
sys.stdout.reconfigure(encoding='utf8');V=sys.argv[1] if len(sys.argv)>1 else 'id-ID-ArdiNeural'
KASUS=[('kepala',1),('tidur',0),('stres',1),('nadi',0),('jiwa',0),('medis',0),('napas',1),('lain',0)]
def satu(a):
    k,i=a;x,_=sf.read(f'assets-src/mini/wav/{V}/{k}-{i}.wav',dtype='f4');r=np.random.default_rng(1);y=np.concatenate([np.zeros(16000*7),x*.6,np.zeros(16000*13)]);y=y+r.normal(size=len(y))*.0012;p=os.path.join(tempfile.gettempdir(),f'zmini-{k}-{i}.wav');sf.write(p,np.repeat(y,3),48000)
    with sync_playwright() as pw:
        b=pw.chromium.launch(channel='chrome',args=['--use-fake-ui-for-media-stream','--use-fake-device-for-media-stream',f'--use-file-for-fake-audio-capture={p}%noloop']);g=b.new_page();err=[];kirim=[]
        g.on('pageerror',lambda e:err.append(str(e)[:120]));g.on('request',lambda q:q.method=='POST' and kirim.append(q.url));g.goto('http://localhost:5055/teman/?solo&etno=jawa&telinga=mini');g.wait_for_timeout(600);g.click('#ak')
        try:g.wait_for_function('window.TEMAN.tebakan',timeout=26000)
        except Exception:pass
        g.wait_for_timeout(700);t=g.evaluate('window.TEMAN.tebakan||null');s=g.inner_text('#log').replace('\n',' / ')[-170:];kr=g.locator('.tol').count();g.screenshot(path=f'qa/mini_{k}.png');b.close();return k,t,kr,s,err,kirim
with ThreadPoolExecutor(4) as ex:
    for k,t,kr,s,e,q in ex.map(satu,KASUS):print('lulus' if t and t['kelas']==k and not e and not q else 'GAGAL',k,t,'kartu',kr,'|',s,e or '',q or '')
