import sys,subprocess,pathlib,shutil
from playwright.sync_api import sync_playwright
F=pathlib.Path(sys.argv[1]);F.mkdir(exist_ok=True,parents=True);only=[float(x) for x in sys.argv[2:]]
with sync_playwright() as p:
    b=p.chromium.launch(channel='chrome',args=['--use-angle=d3d11','--ignore-gpu-blocklist']);g=b.new_page(viewport={'width':1920,'height':1080});g.on('pageerror',lambda e:print('ERR',e))
    g.goto('http://localhost:5055/showreel/render.html');g.wait_for_function('window.ready',timeout=60000)
    for i in range(450):
        if only and i not in [int(x*30) for x in only]:
            continue
        g.evaluate(f'seek({i/30})');g.screenshot(path=str(F/f'{i:04d}.jpg'),type='jpeg',quality=95)
    b.close()
if not only:
    subprocess.run([sys.executable,'tools/reel_audio.py',str(F/'a.wav')],check=True)
    subprocess.run(['ffmpeg','-v','error','-y','-framerate','30','-i',str(F/'%04d.jpg'),'-i',str(F/'a.wav'),'-af','loudnorm=I=-16:TP=-1.5','-c:v','libx264','-crf','19','-preset','slow','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-ar','48000','-t','15','-movflags','+faststart','public/media/showreel.mp4'],check=True)
