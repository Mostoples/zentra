"""Ekspor 13 motif dari src/motif.js menjadi PNG untuk kain di Blender."""
import base64
from playwright.sync_api import sync_playwright
import subprocess
subprocess.run('npx esbuild src/motif.js --bundle --format=iife --global-name=MT --outfile=qa/motif.js',shell=True,check=True,capture_output=True)
with sync_playwright() as p:
    b=p.chromium.launch();g=b.new_page();g.goto('http://localhost:5055/assets/mark.svg');g=b.new_page();g.goto('http://localhost:5055/skrining/?solo');g.evaluate(open('qa/motif.js',encoding='utf8').read().replace('var MT =','window.MT ='))
    for i in g.evaluate('MT.ETNO.map(e=>e.id)'):
        u=g.evaluate('''async i=>{const m=MT.tileURL(i).replace(/^url\\(["']?|["']?\\)$/g,'');const im=new Image();im.src=m;await im.decode();const c=document.createElement('canvas');c.width=c.height=512;c.getContext('2d').drawImage(im,0,0,512,512);return c.toDataURL()}''',i)
        open(f'assets-src/suasana/motif/{i}.png','wb').write(base64.b64decode(u.split(',')[1]))
    b.close()
