"""Uji alur nadi otomatis dengan jam BLE tiruan (bukan perangkat nyata)."""
from playwright.sync_api import sync_playwright
M='''(()=>{let L=null,DL=null;const enc=(h,c)=>new DataView(new Uint8Array([c?6:4,h]).buffer);window.kirim=(h,c=true)=>L&&L({target:{value:enc(h,c)}});window.putus=()=>{L=null;DL&&DL()};window.n=0;
const ch={addEventListener:(t,f)=>L=f,startNotifications:async()=>{}};const d={addEventListener:(t,f)=>DL=f,gatt:{connect:async()=>{window.n++;return{getPrimaryService:async()=>({getCharacteristic:async()=>ch})}},disconnect(){}}};
Object.defineProperty(navigator,'bluetooth',{value:{requestDevice:async()=>d,getDevices:async()=>[]}})})()'''
with sync_playwright() as p:
    b=p.chromium.launch(channel='chrome',args=['--use-angle=d3d11']);g=b.new_page(viewport={'width':390,'height':844},device_scale_factor=2);g.on('pageerror',lambda e:print('ERR',e));g.add_init_script(M)
    T=lambda:g.inner_text('#snS')+' | '+g.inner_text('#tapT').replace('\n',' ')+' | '+g.inner_text('#pr').replace('\n',' ')[:110]
    g.goto('http://localhost:5055/app/?etno=jawa');g.wait_for_timeout(1500);g.click('[data-t=sehat]');print('awal  ',T());g.wait_for_timeout(500);g.screenshot(path='qa/n0.png')
    g.click('[data-sn=con]');g.wait_for_timeout(300);g.evaluate('kirim(0,false)');print('lepas ',T())
    g.evaluate("window.iv=setInterval(()=>kirim(63+Math.round(Math.random()*2)),1000)");g.wait_for_timeout(12000);print('ukur  ',T());g.screenshot(path='qa/n1.png');g.wait_for_timeout(20500);print('hasil ',T());g.screenshot(path='qa/n2.png')
    print('simpan',g.evaluate("JSON.parse(localStorage['zentra.v1']).days"));g.evaluate('putus()');g.wait_for_timeout(300);print('putus ',T());g.wait_for_timeout(2500);print('sambung',T(),g.evaluate('n'))
    g.click('[data-t=home]');g.wait_for_timeout(800);print(g.inner_text('#four')[:60].replace('\n',' '))
    q=b.new_page(viewport={'width':390,'height':844});q.on('pageerror',lambda e:print('ERR',e));q.add_init_script("Object.defineProperty(navigator,'bluetooth',{value:undefined})");q.goto('http://localhost:5055/app/?etno=jawa');q.wait_for_timeout(1200);q.click('[data-t=sehat]') if not q.evaluate("document.querySelector('#dlg').open") else (q.keyboard.press('Escape'),q.click('[data-t=sehat]'));print('tanpa BT',q.inner_text('#pr').replace('\n',' '));b.close()
