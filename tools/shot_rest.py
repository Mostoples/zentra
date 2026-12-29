import sys
from playwright.sync_api import sync_playwright
B=sys.argv[1];D=r'C:/Users/mosto/AppData/Local/Temp/claude/s/423716961620/scratchpad/shots/'
with sync_playwright() as p:
    b=p.chromium.launch(channel='chrome',args=['--use-angle=d3d11','--ignore-gpu-blocklist'])
    for n,w,h in(('pd',1440,900),('pm',390,844)):
        g=b.new_page(viewport={'width':w,'height':h});bad=[];g.on('response',lambda r:bad.append((r.status,r.url)) if r.status>=400 else 0);g.on('pageerror',lambda e:print('ERR',str(e)[:300]))
        g.goto(B+'/');g.wait_for_selector('#world.on',timeout=60000)
        g.evaluate("(async()=>{document.documentElement.style.scrollBehavior='auto';const p=document.querySelector('.paper');for(let y=p.offsetTop;y<document.body.scrollHeight;y+=500){scrollTo(0,y);await new Promise(r=>setTimeout(r,120))}scrollTo(0,p.offsetTop)})()");g.wait_for_timeout(4500 if w<500 else 3000)
        g.evaluate("document.querySelector('.story').style.display='none';document.querySelector('.nav').style.position='absolute';scrollTo(0,0)");g.screenshot(path=D+n+'.png',full_page=True);print(n,'overflow',g.evaluate('document.documentElement.scrollWidth-innerWidth'),bad)
        for q in('app/','game/','poster/','brosur/','showreel/'):
            bad.clear();g.goto(B+'/'+q);g.wait_for_timeout(1200);print(q,'overflow',g.evaluate('document.documentElement.scrollWidth-innerWidth'),bad)
            if q in('app/','game/','poster/'):g.screenshot(path=D+n+'-'+q[:-1]+'.png')
    b.close()
