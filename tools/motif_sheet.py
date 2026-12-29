"""Ekspor ubin motif -> assets-src/motif/<id>.png dan contact sheet"""
import base64,pathlib,sys
from playwright.sync_api import sync_playwright
o=pathlib.Path('assets-src/motif');o.mkdir(exist_ok=True)
with sync_playwright() as p:
    b=p.chromium.launch(channel='chrome');g=b.new_page(viewport=dict(width=1250,height=560));g.on('pageerror',lambda e:print(e))
    g.route('http://x/**',lambda r:r.fulfill(body=open('src/motif.js',encoding='utf8').read(),content_type='text/javascript') if r.request.url.endswith('.js') else r.fulfill(body='<body style="margin:0;font:13px sans-serif">',content_type='text/html'))
    g.goto('http://x/');ids=g.evaluate("import('http://x/m.js').then(m=>{window.M=m;return m.ETNO.map(e=>e.id)})")
    for i in ids:(o/f'{i}.png').write_bytes(base64.b64decode(g.evaluate(f"M.tile('{i}',1024).toDataURL()").split(',')[1]))
    g.evaluate("document.body.innerHTML=M.ETNO.map(e=>`<div style='float:left;width:172px;margin:3px'><div style='height:160px;background:${M.tileURL(e.id,200)} 0 0/86px'></div>${e.n} · ${e.m}</div>`).join('')");g.screenshot(path='qa/motif.png');b.close()
