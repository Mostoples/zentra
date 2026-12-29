import base64,pathlib
from PIL import Image
from playwright.sync_api import sync_playwright
R=pathlib.Path('assets-src/still');R.mkdir(exist_ok=True)
S={'wide':(4200,2560,{'p':[0,4.9,17.5],'l':[-4.1,8.4,-20],'fov':46,'r':-.1}),'tall':(1500,3000,{'p':[0,4.2,24],'l':[0,9.6,-14],'fov':50,'r':-.16,'s':1.15}),'dusk':(2400,1500,{'p':[-2,5,20],'l':[-4.5,8.6,-14],'fov':42,'mood':.85,'br':.95}),'gate':(2400,1500,{'p':[2,3.2,60],'l':[-3,17,-34],'fov':40,'gate':.55,'s':.8}),'cover':(2560,1440,{'p':[-1.5,4.6,17],'l':[-5.2,7.6,-14],'fov':42,'r':-.22,'s':1.25}),'og':(1200,630,{'p':[0,5.6,14],'l':[-3.4,6.6,-10],'fov':40,'r':-.15})}
with sync_playwright() as p:
    b=p.chromium.launch(channel='chrome',args=['--use-angle=d3d11','--ignore-gpu-blocklist']);g=b.new_page(viewport={'width':1200,'height':700});g.goto('http://localhost:5055/showreel/render.html');g.wait_for_function('window.ready',timeout=60000)
    for n,(w,h,o) in S.items():(R/f'{n}.jpg').write_bytes(base64.b64decode(g.evaluate('([w,h,o])=>shot(w,h,o)',[w,h,o]).split(',')[1]))
    g.set_viewport_size({'width':512,'height':512});g.set_content('<body style="margin:0;background:#f6f8f8;display:grid;place-content:center;height:100vh">'+open('public/assets/mark.svg').read().replace('<svg','<svg width="350"')+'</body>');g.screenshot(path='public/media/icon-512.png');b.close()
Image.open('public/media/icon-512.png').resize((192,192),3).save('public/media/icon-192.png')
D='assets-src/render/'
for n,w in(('hero',1500),('exploded',2400),('back',1300),('front',900)):
    i=Image.open(D+n+'.png');i=i.crop(i.getbbox());i.thumbnail((w,w*2),3);i.save(f'assets-src/still/{n}.webp',quality=92);print(n,i.size)
i=Image.open('assets-src/still/hero.webp');i.thumbnail((1200,1400),3);i.save('public/media/hero.webp',quality=86)
Image.open(R/'og.jpg').save('public/media/og.jpg',quality=86)
