"""Tangkap semua layar aplikasi satu halaman: python tools/tangkap_spa.py [url] [lebar] [tinggi] -> qa/spa.jpg"""
import sys
from playwright.sync_api import sync_playwright
from PIL import Image
U=sys.argv[1] if len(sys.argv)>1 else 'http://localhost:5055';W=int(sys.argv[2]) if len(sys.argv)>2 else 390;H=int(sys.argv[3]) if len(sys.argv)>3 else 844
R=['','sehat','tara','jelajah','saya','jamu?k=batuk','skrining','budaya','simulasi','game']
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-angle=d3d11','--enable-gpu']);c=b.new_context(viewport={'width':W,'height':H},service_workers='block',has_touch=W<700,is_mobile=W<700);g=c.new_page();er=[];g.on('pageerror',lambda e:er.append(str(e)[:200]));g.on('response',lambda r:r.status==404 and er.append('404 '+r.url));g.on('console',lambda m:m.type=='error' and er.append(m.text[:200]))
    g.goto(U+'/?demo&etno=jawa');g.wait_for_timeout(2200);F=[]
    for i,r in enumerate(R):
        g.evaluate('r=>location.hash="#/"+r',r);g.wait_for_timeout(5000 if r in('simulasi','game') else 2300);f=f'qa/spa{i}.png';g.screenshot(path=f);F.append(f)
        if g.evaluate('document.documentElement.scrollWidth>innerWidth'): er.append('meluap '+r)
    g.evaluate('location.hash="#/"');g.wait_for_timeout(900)
    for i,s in enumerate(['#s-home','#s-sehat','#s-jelajah','#s-saya']):
        g.evaluate('r=>location.hash=r',{'#s-home':'#/','#s-sehat':'#/sehat','#s-jelajah':'#/jelajah','#s-saya':'#/saya'}[s]);g.wait_for_timeout(700);g.evaluate('s=>{const e=document.querySelector(s);e.scrollTop=innerHeight*.78}',s);g.wait_for_timeout(700);f=f'qa/spb{i}.png';g.screenshot(path=f);F.append(f)
    print('galat',er);b.close()
n=7;o=Image.new('RGB',(W*n,H*2))
for i,f in enumerate(F):o.paste(Image.open(f).convert('RGB'),(i%n*W,i//n*H))
o.resize((2100,int(2100*H*2/(W*n)))).save('qa/spa.jpg',quality=86)
