"""Render layar jam tiap budaya -> assets-src/face/<id>.png (+ face.png, face-breath.png), dan ubin -> assets-src/motif/"""
import base64,pathlib
from playwright.sync_api import sync_playwright
R=pathlib.Path(__file__).parents[1];O=R/'assets-src/face';O.mkdir(exist_ok=True)
f=base64.b64encode((R/'public/assets/fonts/dmsans.woff2').read_bytes()).decode()
H=f'''<style>@font-face{{font-family:"DM Sans";src:url(data:font/woff2;base64,{f});font-weight:300 700}}</style><p style="font-family:DM Sans;font-weight:300">a<b>b</b></p><canvas id=c></canvas>'''
def route(r):
    u=r.request.url.split('/')[-1]
    r.fulfill(body=(R/'src'/u).read_text(encoding='utf8') if u.endswith('.js') else H,content_type='text/javascript' if u.endswith('.js') else 'text/html')
with sync_playwright() as p:
    b=p.chromium.launch(channel='chrome');g=b.new_page();g.on('pageerror',lambda e:print(e));g.route('http://x/**',route);g.goto('http://x/')
    ids=g.evaluate("Promise.all([import('http://x/face.js'),import('http://x/motif.js'),document.fonts.ready]).then(([a,m])=>{window.A=a;return m.ETNO.map(e=>e.id)})")
    S=lambda o:base64.b64decode(g.evaluate(f"(()=>{{const c=document.getElementById('c');c.width=1480;c.height=1804;A.drawFace(c.getContext('2d'),{o});return c.toDataURL('image/png')}})()").split(',')[1])
    for i in ids:(O/f'{i}.png').write_bytes(S(f"{{t:.3,day:\"Senin 28\",et:'{i}'}}"))
    (R/'assets-src/face.png').write_bytes(S('{t:.3,day:"Senin 28"}'));(R/'assets-src/face-breath.png').write_bytes(S("{mode:'breath',breath:.9,label:'Tarik napas'}"));b.close()
