"""Uji Tara di 13 budaya + kartu di aplikasi: python tools/uji_tara.py -> qa/tara_*.png (serve.mjs 5055 harus hidup)"""
import sys
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(channel='chrome',args=['--use-angle=d3d11'])
    g=b.new_page(viewport={'width':900,'height':800});g.on('pageerror',lambda e:print('ERR',str(e)[:200]));g.on('response',lambda r:r.status>399 and 'sehat' not in r.url and print(r.status,r.url))
    for e in 'jawa bali sunda batak aceh papua betawi dayak minahasa bugis toraja melayu dani'.split():
        g.goto(f'http://localhost:5055/teman/?solo&etno={e}');g.wait_for_timeout(1600);g.locator('canvas').first.screenshot(path=f'qa/tara_{e}.png')
    a=b.new_page(viewport={'width':390,'height':844},device_scale_factor=1.5,service_workers='block');a.on('pageerror',lambda e:print('ERR app',str(e)[:200]));a.goto('http://localhost:5055/app/?demo&etno=bali');a.wait_for_timeout(3000)
    k=a.locator('a[href*="/teman"]').first;print('kartu',k.count());k.scroll_into_view_if_needed();a.wait_for_timeout(900);a.screenshot(path='qa/tara_app.png')
    b.close()
