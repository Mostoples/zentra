# Latih Tara Mini: python mini/latih.py [epoch] -> assets-src/mini/model.pt
import sys,time,numpy as np,torch,torch.nn as nn,torch.nn.functional as F
sys.path.insert(0,'mini');from kalimat import *
torch.set_num_threads(10);D='assets-src/mini/'
class DS(nn.Module):
    def __init__(s,a,b,k,st):super().__init__();s.d=nn.Conv1d(a,a,k,st,k//2,groups=a,bias=False);s.n1=nn.BatchNorm1d(a);s.p=nn.Conv1d(a,b,1,bias=False);s.n2=nn.BatchNorm1d(b)
    def forward(s,x):return F.relu(s.n2(s.p(F.relu(s.n1(s.d(x))))))
class Mini(nn.Module):
    def __init__(s,k=len(KELAS)):
        super().__init__();s.c=nn.Conv1d(32,64,5,1,2,bias=False);s.n=nn.BatchNorm1d(64);s.b=nn.ModuleList([DS(64,96,9,2),DS(96,96,9,1),DS(96,128,11,2),DS(128,128,11,1),DS(128,160,11,2),DS(160,160,9,1)]);s.f=nn.Linear(160,k)
    def forward(s,x,d=0):
        x=F.relu(s.n(s.c(x)))
        for b in s.b:x=b(x)
        return s.f(F.dropout(x.mean(2),d,s.training))
def muat(n):z=np.load(D+n+'.npz');return torch.from_numpy(z['X']).float().transpose(1,2)/32,torch.from_numpy(z['y']).long(),z['p']
if __name__=='__main__':
    E=int(sys.argv[1]) if len(sys.argv)>1 else 14;X,y,_=muat('latih');U,u,p=muat('uji');torch.manual_seed(0);M=Mini();print('parameter',sum(a.numel() for a in M.parameters()),'data',len(X),len(U),flush=True)
    c=torch.bincount(y,minlength=len(KELAS)).float();w=(c.mean()/c)**.5;w=w/w.mean();B=256;o=torch.optim.AdamW(M.parameters(),3e-3,weight_decay=.02);S=torch.optim.lr_scheduler.OneCycleLR(o,6e-3,total_steps=E*(len(X)//B),pct_start=.2);t=time.time()
    for e in range(E):
        M.train();j=torch.randperm(len(X));L=0
        for i in range(len(X)//B):
            k=j[i*B:i*B+B];x=X[k].clone();a=np.random.randint(0,120);x[:,:,a:a+np.random.randint(0,18)]=0;a=np.random.randint(0,28);x[:,a:a+np.random.randint(0,6)]=0
            l=F.cross_entropy(M(x,.2),y[k],w,label_smoothing=.05);o.zero_grad();l.backward();o.step();S.step();L+=l.item()
        M.eval()
        with torch.no_grad():P=torch.cat([M(U[i:i+512]) for i in range(0,len(U),512)]).softmax(1)
        q=P.argmax(1);pr=u<len(KELAS)-1;print(e,f'rugi {L/(len(X)//B):.3f} perintah benar {(q==u)[pr].float().mean():.3f} salah alarm lain {(q!=u)[~pr].float().mean():.3f} {time.time()-t:.0f}s',flush=True)
    torch.save(M.state_dict(),D+'model.pt');np.save(D+'uji_p.npy',P.numpy())
