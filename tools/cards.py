"""Kartu beranda w-*.jpg"""
from PIL import Image,ImageDraw,ImageFilter
def rnd(im,r):
    m=Image.new('L',(im.width*2,im.height*2),0);ImageDraw.Draw(m).rounded_rectangle((0,0,m.width-1,m.height-1),r*2,fill=255);im=im.convert('RGBA');im.putalpha(m.resize(im.size,3));return im
def put(S,im,x,y):
    s=Image.new('RGBA',S.size,(0,0,0,0));s.paste((9,24,32,120),(x,y+18),im.getchannel('A'));S.alpha_composite(s.filter(ImageFilter.GaussianBlur(26)));S.alpha_composite(im,(x,y)) if y+im.height<=S.height and x+im.width<=S.width else S.paste(im,(x,y),im)
def bg(f,w,h,bl=9):
    i=Image.open(f).convert('RGB');k=max(w/i.width,h/i.height);i=i.resize((round(i.width*k)+1,round(i.height*k)+1),3);x=(i.width-w)//2;y=(i.height-h)//2;return i.crop((x,y,x+w,y+h)).filter(ImageFilter.GaussianBlur(bl)).convert('RGBA')
def w(f,W):i=Image.open(f).convert('RGB');return i.resize((W,round(i.height*W/i.width)),3)
S=bg('assets-src/still/dusk.jpg',1000,860);put(S,rnd(w('assets-src/a0.png',350),44),130,50);put(S,rnd(w('assets-src/a2.png',350),44),545,120);S.convert('RGB').save('public/media/w-app.jpg',quality=86)
S=Image.new('RGBA',(1000,860),'#d3dfe2');put(S,rnd(w('public/media/brosur-2.jpg',760),6),190,330);put(S,rnd(w('public/media/brosur-1.jpg',760),6),60,40);S.convert('RGB').save('public/media/w-brosur.jpg',quality=86)
S=bg('assets-src/still/gate.jpg',1400,860);put(S,rnd(w('public/media/poster-en.jpg',640),6),690,60);put(S,rnd(w('public/media/poster-id.jpg',640),6),110,140);S.convert('RGB').save('public/media/w-poster.jpg',quality=86)
bg('assets-src/game.png',1400,860,0).convert('RGB').save('public/media/w-game.jpg',quality=86)
