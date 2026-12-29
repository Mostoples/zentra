import sys
from playwright.sync_api import sync_playwright
W,H,pre=(390,844,'m') if 'm' in sys.argv else (1440,810,'d')
D=r'C:/Users/mosto/AppData/Local/Temp/claude/s/423716961620/scratchpad/shots/'
with sync_playwright() as p:
    b=p.chromium.launch(channel='chrome',args=['--use-angle=d3d11','--ignore-gpu-blocklist']);g=b.new_page(viewport={'width':W,'height':H})
    g.on('console',lambda m:print(m.type,m.text[:300]) if m.type in('error','warning') else 0);g.on('pageerror',lambda e:print('ERR',str(e)[:400]))
    g.goto('http://localhost:5055/');g.wait_for_selector('#world.on',timeout=60000);g.wait_for_timeout(4500);g.screenshot(path=D+pre+'0.png')
    print(g.evaluate("new Promise(r=>{let n=0,t=performance.now();(function f(){if(++n<90)requestAnimationFrame(f);else r('fps '+(90000/(performance.now()-t)).toFixed(0)+' tri '+ZW.renderer.info.render.triangles+' dpr '+ZW.renderer.getPixelRatio())})()})"))
    for i in range(1,6):
        g.evaluate(f"document.documentElement.style.scrollBehavior='auto';scrollTo(0,document.querySelectorAll('.ch')[{i}].offsetTop+innerHeight*.45)");g.wait_for_timeout(2600)
        if i==1:
            bb=g.locator('#hold').bounding_box();g.mouse.move(bb['x']+40,bb['y']+20);g.mouse.down();g.wait_for_timeout(3000);g.mouse.up();g.wait_for_timeout(2500)
        if i==5:g.click('[data-l="0"]');g.wait_for_timeout(2500)
        g.screenshot(path=D+f'{pre}{i}.png')
    print('overflow',g.evaluate("document.documentElement.scrollWidth-innerWidth"));b.close()
