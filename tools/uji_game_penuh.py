# Main otomatis dari gelombang 1 sampai tamat, tanpa kebal: python tools/uji_game_penuh.py [url]
import sys
from playwright.sync_api import sync_playwright
import re;src=open('tools/uji_game.py',encoding='utf8').read();AIM=src.split('AIM="""')[1].split('"""')[0];U=sys.argv[1] if len(sys.argv)>1 else 'http://localhost:5055'
with sync_playwright() as p:
    b=p.chromium.launch(channel='chrome',args=['--use-angle=d3d11','--ignore-gpu-blocklist']);g=b.new_page(viewport={'width':1280,'height':720});er=[];g.on('pageerror',lambda e:er.append(str(e)[:300]))
    g.goto(U+'/game/?test&etno=bali');g.wait_for_selector('#play:not([disabled])',timeout=60000);g.evaluate(AIM);g.click('.ef');print(g.inner_text('#start .ef'));g.click('.ef');g.click('#play');g.evaluate("bot()");fp=[]
    for i in range(150):
        g.wait_for_timeout(1000);m=g.evaluate("[G.mode,G.S.w+1,Math.round(G.S.hp),G.E.length,G.S.sc,G.P.L.length,G.K.L.length]")
        if i%5==0:fp.append(g.evaluate("new Promise(r=>{let n=0,t=performance.now();(function f(){if(++n<30)requestAnimationFrame(f);else r(Math.round(30000/(performance.now()-t)))})()})"))
        if m[0]=='up':g.wait_for_timeout(1000);g.click('.ups button')
        if m[0]=="end":break
        if i%10==0 and m[1]==4:print(i,m,g.evaluate("G.E.map(e=>e.k+Math.round(e.hp)).join()"))
    g.wait_for_timeout(1800);print(m,'fps',fp,g.inner_text('#et'),'galat',er);g.screenshot(path='qa/game/akhir.png');b.close()
