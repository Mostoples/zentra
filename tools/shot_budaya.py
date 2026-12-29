"""QA pustaka budaya desktop dan ponsel + game tokoh"""
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(channel='chrome',args=['--use-angle=d3d11','--ignore-gpu-blocklist'])
    for n,w,h,s in(('d',1280,900,1),('m',390,844,2)):
        g=b.new_page(viewport=dict(width=w,height=h),device_scale_factor=s);g.on('pageerror',lambda e:print('ERR',e));g.goto('http://localhost:5055/budaya/?solo&b=batak');g.wait_for_selector('article');g.wait_for_timeout(400);g.screenshot(path=f'qa/bd-{n}0.png')
        g.fill('#q','ulos');g.wait_for_timeout(500);g.evaluate("document.documentElement.style.scrollBehavior='auto';document.querySelector('.bar').scrollIntoView()");g.click('details summary');g.wait_for_timeout(300);g.screenshot(path=f'qa/bd-{n}1.png');print(n,g.inner_text('#cnt'),'overflow',g.evaluate('document.documentElement.scrollWidth-innerWidth'));g.close()
    g=b.new_page(viewport=dict(width=1280,height=900));g.on('pageerror',lambda e:print('ERR',e));g.goto('http://localhost:5055/game/?test&etno=batak');g.wait_for_selector('#play:not([disabled])');g.wait_for_timeout(1500);g.screenshot(path='qa/bd-g.png');b.close()
