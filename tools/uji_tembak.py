# Uji empat tembakan: python tools/uji_tembak.py [touch] -> qa/game/tembak*.jpg
import sys
from playwright.sync_api import sync_playwright
from PIL import Image
HP='touch' in sys.argv;W,H=(390,844) if HP else (1280,720);A=open('tools/uji_game.py',encoding='utf8').read().split('AIM="""')[1].split('"""')[0]
with sync_playwright() as p:
    b=p.chromium.launch(channel='chrome',args=['--use-angle=d3d11','--ignore-gpu-blocklist']);c=b.new_context(viewport={'width':W,'height':H},has_touch=HP,is_mobile=HP);g=c.new_page();er=[];g.on('pageerror',lambda e:er.append(str(e)[:300]));g.on('console',lambda m:er.append(m.text[:500]) if m.type=='error' else 0)
    g.goto('http://localhost:5055/game/?test&etno=jawa');g.wait_for_selector('#play:not([disabled])',timeout=60000);g.wait_for_timeout(1200);g.evaluate(A);F=['qa/game/t_m.png'];g.screenshot(path=F[0]);g.click('#play');g.evaluate("G.S.inv=1e9;G.wave(2)");g.wait_for_timeout(4200)
    for i in range(4):
        g.evaluate("i=>{G.pilih(i);G.S.hr=70;G.S.inv=1e9;G.pos.set(0,0,13);let k=0;for(const e of G.E){e.hp=Math.max(e.hp,6);e.p.set(-3+(k%4)*2.2,1.2,2-(k>>2)*2.5);k++}}",i);g.wait_for_timeout(120)
        r=g.evaluate("""i=>{const e=G.E[1]||G.E[0];arah(e.p);const h=G.E.reduce((a,e)=>a+e.hp,0),n=G.E.length;G.S.cd=0;G.S.ph=.02;G.shootGun();return [n,h]}""",i)
        for j,t in enumerate((45,170)):
            g.wait_for_timeout(t);f=f'qa/game/t_{i}{j}.png';g.screenshot(path=f);F.append(f)
        g.wait_for_timeout(900);print(i,'musuh,hp sebelum',r,'sesudah',g.evaluate("[G.E.length,Math.round(G.E.reduce((a,e)=>a+e.hp,0))]"))
        if len(g.evaluate("G.E.map(e=>1)"))<4:g.evaluate("G.wave(2)");g.wait_for_timeout(4200)
    print('galat',er);b.close()
w,h=(230,498) if HP else (640,360);k=9 if HP else 3;S=Image.new('RGB',(w*k,h*((len(F)+k-1)//k)))
for i,f in enumerate(F):S.paste(Image.open(f).convert('RGB').resize((w,h)),(i%k*w,i//k*h))
S.save('qa/game/tembak_hp.jpg' if HP else 'qa/game/tembak.jpg',quality=88)
