"""Frame Blender -> atlas WebP utk aplikasi (public/assets/anim). Bayangan di tepi sel dipudarkan."""
import sys,json,pathlib,numpy as np
from PIL import Image
S=pathlib.Path('assets-src/anim');O=pathlib.Path('public/assets/anim');O.mkdir(exist_ok=True);ids=sys.argv[1:] or [d.name for d in S.iterdir() if d.is_dir()]
def fade(im):
    a=np.asarray(im).astype(float).copy();n=a.shape[0];t=np.linspace(0,1,n);e=np.clip(np.minimum(t,1-t)/.24,0,1);e=e*e*(3-2*e);m=np.minimum.outer(e,e);al=a[...,3]/255;k=np.clip((al-.72)/.2,0,1);a[...,3]*=k+(1-k)*m;return Image.fromarray(a.round().astype('uint8'))
def atlas(F,cols,px,f,q):
    A=Image.new('RGBA',(cols*px,-(-len(F)//cols)*px),(0,0,0,0))
    for i,x in enumerate(F):A.paste(x.resize((px,px),3) if x.width!=px else x,(i%cols*px,i//cols*px))
    A.save(O/f,quality=q,alpha_quality=100,method=6);print(f,A.size,(O/f).stat().st_size//1024,'KB')
for d in ids:
    F=[Image.open(p).convert('RGBA') for p in sorted((S/d).glob('f*.png'))]
    if d=='turn':
        atlas(F,7,520,'turn.webp',82);m=Image.open(S/d/'mid.png');m.save(O/'jam.webp',quality=88,alpha_quality=90,method=6);print('jam',(O/'jam.webp').stat().st_size//1024);(O/'turn.json').write_text((S/'turn.json').read_text());continue
    F=[x if d=='nadi' else fade(x) for x in F];atlas(F,6 if len(F)==24 else 8,F[0].width,d+'.webp',78)
    if d!='nadi' and d not in('putar','rendah','langkah'):atlas(F if len(F)==24 else F[::2],6,208,d+'-s.webp',78)
