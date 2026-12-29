"""Video mockup UI 15 detik (Inggris) dari aplikasi asli: python tools/ui_video.py [fps] [cuplik] ; server lokal harus hidup.
cuplik = hanya lembar pratinjau (qa/ui.jpg), tanpa menyandi."""
import sys,subprocess,os,datetime
from playwright.sync_api import sync_playwright
FPS=int(sys.argv[1]) if len(sys.argv)>1 else 60;CU=len(sys.argv)>2;N=15*FPS
out='public/media/ZENTRA-UI-mockup-15s-EN.mp4'
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-angle=d3d11','--enable-gpu']);c=b.new_context(viewport={'width':1920,'height':1080},service_workers='block',locale='en-GB');g=c.new_page();g.on('pageerror',lambda e:print('ERR',e));g.on('console',lambda m:m.type in('error','log') and print(m.text[:160]))
    t0=datetime.datetime(2026,12,29,7,41,50);g.clock.install(time=t0);g.goto('http://localhost:5055/showreel/ui-render.html');g.wait_for_function("[0,1,2,3,4].every(i=>W(i).ZT)",timeout=60000);g.wait_for_timeout(4000);g.evaluate('siap()');g.wait_for_timeout(6000);g.clock.pause_at(t0+datetime.timedelta(seconds=40))
    g.evaluate("W(0).document.querySelector('[data-pick]')")
    ff=None if CU else subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','image2pipe','-framerate',str(FPS),'-c:v','mjpeg','-i','-','-c:v','libx264','-crf','15','-preset','slow','-pix_fmt','yuv420p','assets-src/ui.mp4'],stdin=subprocess.PIPE)
    F=[];ms=0
    for i in range(N):
        n=round((i+1)*1000/FPS);g.clock.run_for(n-ms);g.evaluate('([t,d])=>maju(t,d)',[i/FPS,n-ms]);ms=n
        if CU:
            if i%(FPS*3//4)==FPS//3: f=f'qa/ui_{len(F):02}.jpg';g.screenshot(path=f,type='jpeg',quality=88);F.append(f)
        else: ff.stdin.write(g.screenshot(type='jpeg',quality=97))
    if ff: ff.stdin.close();print('ffmpeg',ff.wait())
    b.close()
if CU:
    from PIL import Image
    o=Image.new('RGB',(4*500,5*281))
    for i,f in enumerate(F[:20]):o.paste(Image.open(f).resize((500,281)),(i%4*500,i//4*281))
    o.save('qa/ui.jpg',quality=88)
