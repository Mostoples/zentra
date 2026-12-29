import sys,numpy as np
from PIL import Image
for f in sys.argv[1:]:
    a=np.asarray(Image.open(f'assets-src/film/uji/{f}.png').convert('RGB'))/255.;k=np.asarray(Image.open(f'assets-src/film/ujik/{f}.png').convert('RGB').resize((a.shape[1],a.shape[0])))/255.
    x=1-(1-a)*(1-k*.9);x=np.interp(x,[0,.18,.5,.82,1],[0,.125,.52,.89,1]);g=x.mean(2,keepdims=True);x=np.clip(g+(x-g)*1.2,0,1);Image.fromarray((x*255).astype('uint8')).save(f'assets-src/film/g/{f}.png')
