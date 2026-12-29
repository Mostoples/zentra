# Gabungan akhir film: warna (final/) + kabut (finalk/, tiap 2 frame) + grading + teks -> public/media/ZENTRA-company-profile.mp4
# python tools/film_gabung.py                     film penuh
# python tools/film_gabung.py uji keluar.png f..  lembar uji dari still uji/ dan ujik/ (atau final/ bila sudah ada)
import sys,os,json,glob,subprocess,functools,numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));F=R+'/assets-src/film/';W,H=1920,1080;FPS=24
TTF=F+'dmsans.ttf'
if not os.path.exists(TTF):
    from fontTools.ttLib import TTFont;t=TTFont(R+'/public/assets/fonts/dmsans.woff2');t.flavor=None;t.save(TTF)
KREM=(255,246,232);EMAS=(255,196,120)
@functools.lru_cache(None)
def huruf(px,w):f=ImageFont.truetype(TTF,px);f.set_variation_by_axes([min(40,max(9,px*.6)),w]);return f
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(min(1,max(0,(x-a)/(b-a))))
@functools.lru_cache(None)
def baris(s,px,w,c):      # satu baris teks + bayangan lembut -> RGBA
    f=huruf(px,w);l,t,r,b=f.getbbox(s);p=40;A,D=f.getmetrics();im=Image.new('RGBA',(int(f.getlength(s))+2*p,A+D+2*p),(*c,0));m=Image.new('L',im.size);ImageDraw.Draw(m).text((p,p),s,255,f)
    sh=m.filter(ImageFilter.GaussianBlur(14)).point(lambda v:min(255,int(v*1.1)));sh=Image.merge('RGBA',[Image.new('L',im.size,v) for v in(4,10,18)]+[sh.point(lambda v:int(v*.75))]);im.putalpha(m);sh.alpha_composite(im);return sh
def tulis(K,s,x,y,px,w=500,c=KREM,a=1,rata='kiri',dy=0):
    if a<=0:return
    b=baris(s,px,w,c);lb=b.width-80;x0=x-(0 if rata=='kiri' else lb/2 if rata=='tengah' else lb);b2=b if a>=1 else Image.merge('RGBA',(*b.split()[:3],b.getchannel('A').point(lambda v:int(v*a))));K.alpha_composite(b2,(max(0,int(x0-40)),max(0,int(y+dy-40))))
def masuk(K,t,t0,t1,s,*p,**k):a=ss(t0,t0+.7,t)*(1-ss(t1-.5,t1,t));tulis(K,s,*p,a=a,dy=16*(1-ss(t0,t0+.9,t)),**k)
@functools.lru_cache(None)
def tanda(px):            # lambang ZENTRA (public/assets/mark.svg)
    z=4;n=px*z;m=Image.new('L',(n,n));d=ImageDraw.Draw(m);u=np.linspace(0,1,40)[:,None];B=lambda a,b,c,e:(1-u)**3*np.array(a)+3*u*(1-u)**2*np.array(b)+3*u*u*(1-u)*np.array(c)+u**3*np.array(e);P=np.vstack([B((9,0),(16,-15),(37,-15),(46,0)),B((46,0),(37,15),(16,15),(9,0))])
    for g in(45,135,225,315):
        r=np.radians(g);Q=P@np.array([[np.cos(r),np.sin(r)],[-np.sin(r),np.cos(r)]]);d.polygon([tuple((q+50)*n/100) for q in Q],fill=255)
    return m.resize((px,px),Image.LANCZOS)
TITIK=json.load(open(F+'titik.json'))
def label(K,f,t):
    a0=ss(14.0,14.6,t)*(1-ss(17.3,17.8,t))
    if a0<=0 or str(f) not in TITIK:return
    for i,(k,j,s,dx,atas) in enumerate((('sensor','Sensor','denyut optik, gerak, suhu kulit',-150,1),('battery','Baterai','daya harian',-70,0),('board','Papan AI','mengolah data di perangkat',20,1),('glass','Layar','motif sesuai budayamu',150,1))):
        a=a0*ss(14.0+i*.22,14.6+i*.22,t);x0,x1,y0,y1=TITIK[str(f)][k];x=(x0+x1)/2*W;y=(y0 if atas else y1)*H+(14 if atas else -14);yl=150 if atas else 800
        o=Image.new('RGBA',(W,H));d=ImageDraw.Draw(o);c=(*EMAS,int(230*a));xe=x+dx;d.line([(x,y),(xe,yl+(0 if atas else -6))],fill=c,width=2);d.ellipse([x-5,y-5,x+5,y+5],fill=c);K.alpha_composite(o)
        r='tengah';tulis(K,j,xe,yl-84 if atas else yl,34,650,a=a,rata=r);tulis(K,s,xe,yl-42 if atas else yl+42,23,450,a=a,rata=r)
def lapisan(f):
    t=f/FPS;K=Image.new('RGBA',(W,H))
    masuk(K,t,1.0,5.8,'Tubuhmu selalu',120,150,78,500);masuk(K,t,1.4,5.8,'memberi isyarat.',120,240,78,500,c=EMAS)
    masuk(K,t,6.3,8.9,'ZENTRA membacanya',W/2,80,66,500,rata='tengah');masuk(K,t,6.6,8.9,'dari pergelangan tanganmu.',W/2,160,66,500,c=EMAS,rata='tengah')
    label(K,f,t);masuk(K,t,14.9,18.2,'Denyut dan gerakmu dipelajari menjadi pola pribadimu.',W/2,938,38,500,rata='tengah');masuk(K,t,13.4,18.2,'Visual konsep',W-70,1012,22,450,rata='kanan')
    masuk(K,t,18.9,21.0,'Halo! Aku Tara.',1240,330,74,600)
    masuk(K,t,21.1,22.9,'Ceritakan apa saja.',1240,330,64,500)
    masuk(K,t,22.95,26.3,'Aku mendengarkan,',1240,300,60,500);masuk(K,t,23.9,26.3,'dan menemanimu',1240,374,60,500,c=EMAS);masuk(K,t,24.2,26.3,'hidup sehat.',1240,448,60,500,c=EMAS)
    masuk(K,t,27.3,32.7,'13 budaya Nusantara,',W/2,110,74,500,rata='tengah');masuk(K,t,27.9,32.7,'satu cara merawat diri.',W/2,200,74,500,c=EMAS,rata='tengah')
    a=ss(35.2,36.0,t)
    if a>0:
        px=104;m=tanda(px).point(lambda v:int(v*a));f_=huruf(104,700);lb=f_.getlength('ZENTRA');x0=int(W/2-(px+26+lb)/2);K.paste(Image.new('RGBA',(px,px),(*KREM,255)),(x0,104),m);ImageDraw.Draw(K).ellipse([x0+px/2-5,104+px/2-5,x0+px/2+5,104+px/2+5],fill=(*EMAS,int(255*a)));tulis(K,'ZENTRA',x0+px+26,88,104,700,a=a)
        a2=ss(35.8,36.6,t);tulis(K,'Teknologi yang mengenal tubuh dan budayamu',W/2,232,42,500,a=a2,rata='tengah');a3=ss(36.4,37.2,t);tulis(K,'zentra-id.web.app   ·   SMP Negeri 1 Surakarta',W/2,298,29,450,c=EMAS,a=a3,rata='tengah')
    return K
X_=np.linspace(0,1,4096);KUR=np.interp(X_,[0,.18,.5,.82,1],[0,.125,.52,.89,1]).astype('f4')
yy,xx=np.mgrid[0:H,0:W];VG=(1-.30*np.clip((((xx/W-.5)/.72)**2+((yy/H-.5)/.72)**2),0,1)**1.5).astype('f4')[...,None];BIN=[np.random.default_rng(i).normal(0,.0065,(H,W,1)).astype('f4') for i in range(6)]
def baca(p):return np.asarray(Image.open(p).convert('RGB').resize((W,H),Image.LANCZOS),'f4')/255 if os.path.exists(p) else None
@functools.lru_cache(6)
def kab(p):return baca(p)
def bingkai(f,dw='final',dk='finalk'):
    a=baca(f'{F}{dw}/{f:04d}.png')
    if dk=='finalk':
        k=kab(f'{F}{dk}/{f//2*2:04d}.png')
        if f%2 and f+1<960 and (f+1)/FPS not in(6,12.5,18.5,26.5,33):k=(k+kab(f'{F}{dk}/{f+1:04d}.png'))/2
    else:k=baca(f'{F}{dk}/{f:04d}.png')
    if k is not None:a=1-(1-a)*(1-k*.9)
    a=KUR[(np.clip(a,0,1)*4095).astype(int)];g=a.mean(2,keepdims=True);a=(g+(a-g)*1.2)*VG
    T_=lapisan(f);al=T_.getchannel('A').resize((W//8,H//8),Image.BOX).filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(11)).resize((W,H),Image.BICUBIC);a=a*(1-.62*np.asarray(al,'f4')[...,None]/255);t=np.asarray(T_,'f4')/255;al=t[...,3:];a=a*(1-al)+t[...,:3]*al
    s=f/FPS;a=a*ss(0,1.1,s)*(1-ss(39.1,39.95,s))+BIN[f%6];return (np.clip(a,0,1)*255+.5).astype('uint8')
if __name__=='__main__':
    if sys.argv[1:2]==['uji']:
        L=[]
        for f in map(int,sys.argv[3:]):
            ada=os.path.exists(f'{F}finalk/{f//2*2:04d}.png') and os.path.exists(f'{F}final/{f:04d}.png');L.append(Image.fromarray(bingkai(f) if ada else bingkai(f,'final' if os.path.exists(f'{F}final/{f:04d}.png') else 'uji','ujik')).resize((800,450)))
        n=3;S=Image.new('RGB',(800*n,450*-(-len(L)//n)))
        for i,x in enumerate(L):S.paste(x,(i%n*800,i//n*450))
        S.save(sys.argv[2]);sys.exit()
    from concurrent.futures import ProcessPoolExecutor
    out=R+'/public/media/ZENTRA-company-profile.mp4'
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-i',F+'audio.wav','-c:v','libx264','-crf','19','-preset','slow','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-vf','scale=out_color_matrix=bt709','-c:a','aac','-b:a','192k','-movflags','+faststart','-t','40',out],stdin=subprocess.PIPE)
    with ProcessPoolExecutor(5) as ex:
        for b in range(0,960,60):
            for x in ex.map(bingkai,range(b,b+60),chunksize=6):p.stdin.write(x.tobytes())
    p.stdin.close();print('ffmpeg',p.wait(),os.path.getsize(out)//1024,'KB')
