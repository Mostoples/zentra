from playwright.sync_api import sync_playwright
D=r'C:/Users/mosto/AppData/Local/Temp/claude/s/423716961620/scratchpad/shots/'
with sync_playwright() as p:
    b=p.chromium.launch(channel='chrome',args=['--use-angle=d3d11','--ignore-gpu-blocklist'])
    for n,w,h in(('t0',390,844),('t1',844,390)):
        c=b.new_context(viewport={'width':w,'height':h},has_touch=True,is_mobile=True,device_scale_factor=2);g=c.new_page();g.on('pageerror',lambda e:print('ERR',str(e)[:300]));g.goto('http://localhost:5055/game/?test');g.wait_for_selector('#play:not([disabled])');g.wait_for_timeout(900);g.screenshot(path=D+n+'a.png')
        g.tap('#play');g.wait_for_timeout(3500);y0=g.evaluate('G.yaw');s0=g.evaluate('G.S.sh');z0=g.evaluate('G.pos.z')
        g.tap('#tf');g.wait_for_timeout(200)
        g.evaluate("()=>{const s=document.querySelector('#stick');s.setPointerCapture=()=>{};const r=s.getBoundingClientRect(),e=(t,x,y)=>s.dispatchEvent(new PointerEvent(t,{pointerId:9,clientX:r.left+x,clientY:r.top+y}));e('pointerdown',62,62);e('pointermove',62,8)}")
        g.evaluate("()=>{const s=document.querySelector('#g');s.setPointerCapture=()=>{};const e=(t,x)=>s.dispatchEvent(new PointerEvent(t,{pointerId:8,clientX:x,clientY:200}));e('pointerdown',300);e('pointermove',260)}");g.wait_for_timeout(900);g.screenshot(path=D+n+'b.png');print(n,'tembak',g.evaluate('G.S.sh')-s0,'maju',round(z0-g.evaluate('G.pos.z'),1),'putar',round(g.evaluate('G.yaw')-y0,2))
        if n=='t0':g.evaluate('G.S.w=3;G.end(true)');g.wait_for_timeout(1900);g.screenshot(path=D+n+'c.png')
    b.close()
