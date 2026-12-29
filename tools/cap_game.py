"""Tangkapan game (bot) -> assets-src/game.png dan public/_src/game.png"""
import shutil
from playwright.sync_api import sync_playwright
BOT="""()=>{window._b=setInterval(()=>{const S=G.S;if(!S||G.mode!='play')return;let b=null,bd=1e9;for(const e of G.E){const d=e.p.distanceTo(G.pos);if(d<bd){bd=d;b=e}}if(!b)return;
const cx=G.pos.x+Math.cos(G.yaw)*1.05,cz=G.pos.z-Math.sin(G.yaw)*1.05,dx=b.p.x-cx,dz=b.p.z-cz;G.yaw=Math.atan2(-dx,-dz);G.pit=Math.atan2(b.p.y-2.05,Math.hypot(dx,dz));G.keys.KeyS=bd<8?1:0;G.keys.KeyA=1;
if(S.ph<.1)G.shootGun();if(S.hr>120)G.calm()},16)}"""
with sync_playwright() as p:
    b=p.chromium.launch(channel='chrome',args=['--use-angle=d3d11','--ignore-gpu-blocklist']);g=b.new_page(viewport={'width':1440,'height':810});g.on('pageerror',lambda e:print('ERR',e))
    g.goto('http://localhost:5055/game/?test&etno=batak');g.wait_for_selector('#play:not([disabled])');g.wait_for_timeout(1500);g.click('#play');g.evaluate(BOT);best=0
    for i in range(170):
        g.wait_for_timeout(500);m=g.evaluate("[G.mode,G.S.w,G.E.filter(e=>e.p.distanceTo(G.pos)<26).length,G.S.hp]")
        if m[0]=='up':g.wait_for_timeout(1100);g.click('.ups button');continue
        if m[0]=='end' or m[1]==3:break
        if m[1]>=1 and m[2]>best and m[3]>70:best=m[2];g.screenshot(path='assets-src/game.png')
    print('musuh tampak',best);b.close()
shutil.copy('assets-src/game.png','public/_src/game.png')
