"""QA cepat: beranda bab jam dan aplikasi untuk beberapa budaya -> qa/etno.png"""
import sys
from playwright.sync_api import sync_playwright
from PIL import Image
ids=(sys.argv[1:] or ['jawa','batak','melayu'])
with sync_playwright() as p:
    b=p.chromium.launch(channel='chrome',args=['--use-angle=d3d11','--ignore-gpu-blocklist']);F=[]
    for n,i in enumerate(ids):
        g=b.new_page(viewport=dict(width=1440,height=810));g.on('pageerror',lambda e:print('ERR',e));g.on('console',lambda m:m.type=='error' and print('CON',m.text));g.goto(f'http://localhost:5055/?etno={i}');g.wait_for_selector('#world.on',timeout=60000)
        g.evaluate("document.documentElement.style.scrollBehavior='auto';const c=document.querySelectorAll('.ch')[2];scrollTo(0,c.offsetTop+c.offsetHeight*.3)");g.wait_for_timeout(5000);g.screenshot(path=f'qa/h{n}.png');F.append((f'qa/h{n}.png',900));g.close()
        g=b.new_page(viewport=dict(width=390,height=844),device_scale_factor=2);g.on('pageerror',lambda e:print('ERR',e));g.goto(f'http://localhost:5055/app/?demo&etno={i}');g.wait_for_timeout(2500);g.screenshot(path=f'qa/a{n}.png');F.append((f'qa/a{n}.png',0))
        g.click('[data-t=laku]');g.wait_for_timeout(700);g.screenshot(path=f'qa/b{n}.png');F.append((f'qa/b{n}.png',0));g.close()
    b.close()
H=506;W=Image.new('RGB',(900+2*240,(H+6)*len(ids)),'white')
for k,(f,_) in enumerate(F):
    i=Image.open(f).convert('RGB');i=i.resize((round(i.width*H/i.height),H));W.paste(i,([0,906,1146][k%3],k//3*(H+6)))
W.save('qa/etno.png')
