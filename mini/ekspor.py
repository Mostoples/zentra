# model.pt -> bilangan bulat 8 bit: src/mini-bobot.js dan perangkat/zentra_teman/mini_bobot.h, plus vektor uji assets-src/mini/vektor.json
import sys,json,base64,numpy as np,torch
sys.path.insert(0,'mini');from kalimat import *;from latih import Mini,muat,D
M=Mini();M.load_state_dict(torch.load(D+'model.pt'));M.eval();X,y,_=muat('latih');U,u,p=muat('uji')
def lipat(c,n):g=n.weight/torch.sqrt(n.running_var+n.eps);return (c.weight*g[:,None,None]).detach().numpy(),(n.bias-n.running_mean*g).detach().numpy()
L=[('conv',M.c,M.n)]
for b in M.b:L+=[('dw',b.d,b.n1),('pw',b.p,b.n2)]
kal=X[torch.randperm(len(X),generator=torch.Generator().manual_seed(1))[:1500]];OUT=[];a=kal;s_in=1/32;Q=[]
with torch.no_grad():
    for j,c,n in L:
        a=torch.relu(n(c(a)));s=float(np.percentile(a.numpy(),99.97))/127;w,b=lipat(c,n);sw=np.maximum(abs(w).reshape(len(w),-1).max(1),1e-6)/127
        Q.append(dict(j=j,a=c.in_channels,b=c.out_channels,k=c.kernel_size[0],s=c.stride[0],w=np.round(w/sw[:,None,None]).astype('i1'),o=np.round(b/(sw*s_in)).astype('i4'),m=np.round(sw*s_in/s*2**24).astype('i4')));s_in=s
    w=M.f.weight.numpy();sw=abs(w).max()/127;t=19;f=dict(w=np.round(w/sw).astype('i1'),o=np.round(M.f.bias.numpy()/(sw*s_in/t)).astype('i4'),skala=float(sw*s_in/t))
def maju(x):            # x int8 (B,32,150) -> logit; hitungan bulat, acuan untuk JS dan C
    x=x.astype('i8')
    for q in Q:
        k,s=q['k'],q['s'];P=np.pad(x,((0,0),(0,0),(k//2,k//2)));V=np.lib.stride_tricks.sliding_window_view(P,k,2)[:,:,::s]
        A=np.einsum('bctk,ck->bct',V,q['w'][:,0].astype('i8')) if q['j']=='dw' else np.einsum('bctk,ock->bot',V,q['w'].astype('i8'),optimize=True)
        x=np.clip(((A+q['o'][None,:,None])*q['m'][None,:,None]+2**23)>>24,0,127)
    return (x.sum(2)@f['w'].T.astype('i8')+f['o'])*f['skala']
if __name__=='__main__':
    Ui=(U*32).round().numpy().astype('i1');G=np.concatenate([maju(Ui[i:i+256]) for i in range(0,len(Ui),256)])
    with torch.no_grad():R=torch.cat([M(U[i:i+512]) for i in range(0,len(U),512)]).numpy()
    n=len(KELAS)-1;pr=u.numpy()<n;print('pecahan benar',(R.argmax(1)==u.numpy())[pr].mean().round(4),'| 8 bit benar',(G.argmax(1)==u.numpy())[pr].mean().round(4),'| sama',(R.argmax(1)==G.argmax(1)).mean().round(4))
    b=sum(q['w'].size+4*q['o'].size*2 for q in Q)+f['w'].size;mac=0;t=150
    for q in Q:t=-(-t//q['s']);mac+=q['w'].size*t
    print('bobot',b,'byte, perkalian',mac);np.save(D+'uji_g.npy',G)
    e=lambda v:base64.b64encode(np.ascontiguousarray(v).tobytes()).decode()
    open('src/mini-bobot.js','w').write('// Dibuat oleh mini/ekspor.py. Jangan disunting.\nexport default '+json.dumps(dict(kelas=KELAS,baku={k:v[0] for k,v in K.items()},L=[dict(j=q['j'],a=q['a'],b=q['b'],k=q['k'],s=q['s'],w=e(q['w']),o=e(q['o']),m=e(q['m'])) for q in Q],f=dict(w=e(f['w']),o=e(f['o']),skala=f['skala'])))+';\n')
    h=['// Dibuat oleh mini/ekspor.py. Jangan disunting.','#pragma once','#include <stdint.h>',f'#define MINI_KELAS {len(KELAS)}','struct MiniLapis { uint8_t j, k, s; uint16_t a, b; const int8_t *w; const int32_t *o, *m; };']
    ar=lambda t,n,v:h.append(f'static const {t} {n}[] = {{{",".join(map(str,np.ravel(v).tolist()))}}};')
    for i,q in enumerate(Q):ar('int8_t',f'mw{i}',q['w']);ar('int32_t',f'mo{i}',q['o']);ar('int32_t',f'mm{i}',q['m'])
    h.append('static const MiniLapis MINI_L[] = {'+','.join(f"{{{dict(conv=0,dw=1,pw=0)[q['j']]},{q['k']},{q['s']},{q['a']},{q['b']},mw{i},mo{i},mm{i}}}" for i,q in enumerate(Q))+'};');h.append(f'#define MINI_NL {len(Q)}')
    ar('int8_t','mfw',f['w']);ar('int32_t','mfo',f['o']);h.append(f"static const float MINI_SKALA = {f['skala']!r}f;");h.append('static const char *const MINI_NAMA[] = {'+','.join(f'"{k}"' for k in KELAS)+'};');open('perangkat/zentra_teman/mini_bobot.h','w').write('\n'.join(h)+'\n')
    i=np.random.default_rng(0).choice(len(Ui),40,replace=False);json.dump(dict(p=[str(p[k]) for k in i],x=[Ui[k].T.ravel().tolist() for k in i],g=[G[k].round(4).tolist() for k in i]),open(D+'vektor.json','w'))
