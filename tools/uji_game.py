# Uji game: python tools/uji_game.py [touch] -> qa/game/*.png, fps, galat JS/shader
import sys
from playwright.sync_api import sync_playwright
HP='touch' in sys.argv;D='qa/game/?solo'+('hp_' if HP else '')
AIM="""window.arah=(p)=>{for(let i=0;i<3;i++){const cx=G.pos.x+Math.cos(G.yaw)*1.05,cz=G.pos.z-Math.sin(G.yaw)*1.05,dx=p.x-cx,dz=p.z-cz;G.yaw=Math.atan2(-dx,-dz);G.pit=Math.atan2(p.y-2.05,Math.hypot(dx,dz))}};
window.bot=()=>{window._b=setInterval(()=>{const S=G.S;if(!S||G.mode!='play')return;let b=null,bd=1e9;for(const e of G.E){const d=e.p.distanceTo(G.pos);if(d<bd){bd=d;b=e}}if(!b)return;arah(b.p);G.keys.KeyS=bd<8?1:0;G.keys.KeyA=1;if(S.ph<.1)G.shootGun();if(S.hr>120)G.calm()},16)}"""
FPS="new Promise(r=>{let n=0,t=performance.now();(function f(){if(++n<120)requestAnimationFrame(f);else r('fps '+(120000/(performance.now()-t)).toFixed(0)+' segitiga '+G.ren.info.render.triangles+' panggilan '+G.ren.info.render.calls+' partikel '+G.P.L.length+' pecahan '+G.K.L.length)})()})"
with sync_playwright() as p:
    b=p.chromium.launch(channel='chrome',args=['--use-angle=d3d11','--ignore-gpu-blocklist'])
    c=b.new_context(viewport={'width':390,'height':844},has_touch=True,is_mobile=True,device_scale_factor=2) if HP else b.new_context(viewport={'width':1440,'height':810})
    g=c.new_page();er=[];g.on('pageerror',lambda e:er.append(str(e)[:400]));g.on('console',lambda m:er.append(m.text[:900]) if m.type in('error','warning') and 'GPU stall' not in m.text else 0)
    g.goto('http://localhost:5055/game/?test&etno=jawa');g.wait_for_selector('#play:not([disabled])',timeout=60000);g.wait_for_timeout(2500);g.screenshot(path=D+'0.png');print(er[:3]);g.evaluate(AIM);g.evaluate("document.querySelector('#play').click()");g.wait_for_timeout(2600);g.evaluate("G.S.inv=1e9")
    g.evaluate("()=>{const a=G.KD[0];G.pos.set(0,0,12);G.yaw=0;a.p.set(1.5,.5,5);a.v.set(0,0,0);arah(a.p)}");g.wait_for_timeout(500);g.screenshot(path=D+'1.png')
    g.evaluate("()=>{arah(G.KD[0].p);G.pecahKendi(G.KD[0])}");g.wait_for_timeout(170);g.screenshot(path=D+'2.png');g.wait_for_timeout(600);g.screenshot(path=D+'3.png')
    g.evaluate("G.wave(2)");g.wait_for_timeout(5500);g.evaluate("()=>{const e=G.E.find(e=>e.k=='lemak')||G.E[0];if(e)arah(e.p)}");g.wait_for_timeout(120);g.screenshot(path=D+'4.png');g.evaluate("bot()");g.wait_for_timeout(2500);g.screenshot(path=D+'5.png');print(g.evaluate(FPS))
    g.evaluate("G.wave(3)");g.wait_for_timeout(5000);g.screenshot(path=D+'6.png');print(g.evaluate(FPS));g.evaluate("()=>{clearInterval(_b);G.keys.KeyA=G.keys.KeyS=0;const e=G.E.find(e=>e.k=='boss');if(e){G.pos.set(0,0,12);e.p.set(0,3.6,0);arah(e.p)}}");g.wait_for_timeout(500);g.screenshot(path=D+'6.png');g.evaluate("()=>{const e=G.E.find(e=>e.k=='boss');if(e)G.kill(e)}");g.wait_for_timeout(650);g.screenshot(path=D+'7.png')
    print(g.evaluate("[G.mode,G.ren.getPixelRatio(),G.PASCA.ao]"));print('galat',len(er),er[:4]);b.close()
