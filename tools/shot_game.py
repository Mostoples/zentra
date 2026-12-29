import sys
from playwright.sync_api import sync_playwright
D=r'C:/Users/mosto/AppData/Local/Temp/claude/s/423716961620/scratchpad/shots/'
BOT="""()=>{window._b=setInterval(()=>{const S=G.S;if(!S||G.mode!='play')return;let b=null,bd=1e9;for(const e of G.E){const d=e.p.distanceTo(G.pos);if(d<bd){bd=d;b=e}}if(!b)return;
const cx=G.pos.x+Math.cos(G.yaw)*1.05,cz=G.pos.z-Math.sin(G.yaw)*1.05,dx=b.p.x-cx,dz=b.p.z-cz;G.yaw=Math.atan2(-dx,-dz);G.pit=Math.atan2(b.p.y-2.05,Math.hypot(dx,dz));G.keys.KeyS=bd<8?1:0;G.keys.KeyA=1;
if(S.ph<.1)G.shootGun();if(S.hr>120)G.calm()},16)}"""
with sync_playwright() as p:
    b=p.chromium.launch(channel='chrome',args=['--use-angle=d3d11','--ignore-gpu-blocklist'])
    g=b.new_page(viewport={'width':1440,'height':810});g.on('pageerror',lambda e:print('ERR',str(e)[:500]));g.on('console',lambda m:print(m.text[:300]) if m.type=='error' else 0)
    g.goto('http://localhost:5055/game/?test&etno=bali');g.wait_for_selector('#play:not([disabled])');g.wait_for_timeout(1500);g.screenshot(path=D+'g0.png');g.click('#play');g.evaluate(BOT);g.wait_for_timeout(6000);g.screenshot(path=D+'g1.png')
    print(g.evaluate("new Promise(r=>{let n=0,t=performance.now();(function f(){if(++n<120)requestAnimationFrame(f);else r('fps '+(120000/(performance.now()-t)).toFixed(0)+' tri '+G.ren.info.render.triangles+' calls '+G.ren.info.render.calls)})()})"))
    log=[]
    for i in range(90):
        g.wait_for_timeout(1500);m=g.evaluate("[G.mode,G.S.w,Math.round(G.S.hp),Math.round(G.S.hr),G.E.length,G.S.sc]")
        if i%6==0:log.append(m)
        if m[0]=='up':
            g.wait_for_timeout(1100);g.screenshot(path=D+'g4.png');g.click('.ups button')
        if m[1]==2 and m[4]>5 :g.screenshot(path=D+'g2.png')
        if m[1]==3 and m[0]=='play' and i%3==0:g.screenshot(path=D+'g3.png')
        if m[0]=='end':g.wait_for_timeout(2000);g.screenshot(path=D+'g5.png');log.append(m);break
    print(log);b.close()
