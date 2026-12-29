# Tara, maskot humanoid Teman ZENTRA.
# blender -b --factory-startup -P tools/maskot.py -- [uji] <budaya> <gerak...>   gerak: diam simak pikir bicara napas salam penuh
# Dipakai juga oleh tools/film.py lewat import (class Tara).
import bpy,bmesh,math,sys,os
from mathutils import Vector,Matrix
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));pi,TAU=math.pi,2*math.pi;sin,cos=math.sin,math.cos
def mat(n,c,r=.4,m=0,coat=0,sss=0,emi=0,noise=0):
    M=bpy.data.materials.new(n);M.use_nodes=True;T=M.node_tree;b=T.nodes['Principled BSDF'];i=b.inputs;i['Base Color'].default_value=(*c,1);i['Roughness'].default_value=r;i['Metallic'].default_value=m;i['Coat Weight'].default_value=coat;i['Coat Roughness'].default_value=.06
    if sss:i['Subsurface Weight'].default_value=sss;i['Subsurface Radius'].default_value=(.32,.14,.08);i['Subsurface Scale'].default_value=.35
    if emi:i['Emission Color'].default_value=(*c,1);i['Emission Strength'].default_value=emi
    if noise:   # derau prosedural -> kekasaran dan normal, supaya permukaan tidak tampak plastik
        z=T.nodes.new('ShaderNodeTexNoise');z.inputs['Scale'].default_value=38;z.inputs['Detail'].default_value=6;mr=T.nodes.new('ShaderNodeMapRange');mr.inputs[3].default_value=max(0,r-noise);mr.inputs[4].default_value=r+noise;T.links.new(z.outputs['Fac'],mr.inputs[0]);T.links.new(mr.outputs[0],i['Roughness']);bp=T.nodes.new('ShaderNodeBump');bp.inputs['Strength'].default_value=noise*.35;bp.inputs['Distance'].default_value=.02;T.links.new(z.outputs['Fac'],bp.inputs['Height']);T.links.new(bp.outputs[0],i['Normal'])
    return M
def kain(id,skala=1):
    M=mat('kain-'+id,(1,1,1),.78);T=M.node_tree;b=T.nodes['Principled BSDF'];t=T.nodes.new('ShaderNodeTexImage');t.image=bpy.data.images.load(f'{R}/assets-src/motif/{id}.png',check_existing=True);T.links.new(t.outputs[0],b.inputs['Base Color']);b.inputs['Sheen Weight'].default_value=.35
    w=T.nodes.new('ShaderNodeTexWave');w.inputs['Scale'].default_value=60;uv=T.nodes.new('ShaderNodeUVMap');T.links.new(uv.outputs[0],w.inputs[0]);bp=T.nodes.new('ShaderNodeBump');bp.inputs['Strength'].default_value=.25;bp.inputs['Distance'].default_value=.01;T.links.new(w.outputs['Fac'],bp.inputs['Height']);T.links.new(bp.outputs[0],b.inputs['Normal']);return M
def obj(v,f,m,par=None,uv=None,sub=0,C=None):
    me=bpy.data.meshes.new('m');me.from_pydata([tuple(x) for x in v],[],f)
    if uv:
        l=me.uv_layers.new()
        for p in me.polygons:
            for k in p.loop_indices:l.data[k].uv=uv[p.index][k-p.loop_start]
    b=bmesh.new();b.from_mesh(me);bmesh.ops.recalc_face_normals(b,faces=b.faces);b.to_mesh(me);b.free();me.materials.append(m)
    for p in me.polygons:p.use_smooth=True
    o=bpy.data.objects.new('o',me);(C or bpy.context.scene.collection).objects.link(o);o.parent=par
    if sub:q=o.modifiers.new('s','SUBSURF');q.levels=q.render_levels=sub
    return o
def empty(loc=(0,0,0),par=None):o=bpy.data.objects.new('e',None);bpy.context.scene.collection.objects.link(o);o.location=loc;o.parent=par;return o
def lathe(prof,m,par=None,n=72,tutup=True):
    v=[(r*cos(TAU*i/n),r*sin(TAU*i/n),z) for r,z in prof for i in range(n)];K=len(prof);f=[(k*n+i,k*n+(i+1)%n,(k+1)*n+(i+1)%n,(k+1)*n+i) for k in range(K-1) for i in range(n)]
    if tutup:f+=[tuple(range(n)),tuple(range((K-1)*n,K*n))]
    return obj(v,f,m,par)
def ball(s,m,par=None,loc=(0,0,0),e=1):     # e<1 -> superelips
    p=lambda x:math.copysign(abs(x)**e,x);n,k=64,40;v=[(s[0]*p(cos(-pi/2+pi*j/k))*p(cos(TAU*i/n)),s[1]*p(cos(-pi/2+pi*j/k))*p(sin(TAU*i/n)),s[2]*p(sin(-pi/2+pi*j/k))) for j in range(1,k) for i in range(n)]
    a=len(v);v+=[(0,0,-s[2]),(0,0,s[2])];f=[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(k-2) for i in range(n)]+[(a,(i+1)%n,i) for i in range(n)]+[(a+1,(k-2)*n+i,(k-2)*n+(i+1)%n) for i in range(n)];o=obj(v,f,m,par);o.location=loc;return o
def limb(l,r0,r1,m,par=None):    # sepanjang +z dari pangkal
    P=[(max(1e-4,r0*sin(pi/2*i/8)),-r0*cos(pi/2*i/8)) for i in range(9)]+[(r0+(r1-r0)*t,l*t) for t in[.1*i for i in range(1,10)]]+[(max(1e-4,r1*cos(pi/2*i/8)),l+r1*sin(pi/2*i/8)) for i in range(9)];return lathe(P,m,par,36)
def arah(o,a,b):o.location=a;o.rotation_mode='QUATERNION';o.rotation_quaternion=(Vector(b)-Vector(a)).to_track_quat('Z','Y')
def torus(Rr,r,m,par=None,loc=(0,0,0),rot=(0,0,0),n=72,k=16):
    o=obj([((Rr+r*cos(TAU*j/k))*cos(TAU*i/n),(Rr+r*cos(TAU*j/k))*sin(TAU*i/n),r*sin(TAU*j/k)) for i in range(n) for j in range(k)],[(i*k+j,((i+1)%n)*k+j,((i+1)%n)*k+(j+1)%k,i*k+(j+1)%k) for i in range(n) for j in range(k)],m,par);o.location=loc;o.rotation_euler=rot;return o
def daun(l,w,m,par,tebal=.05):   # kelopak ZENTRA tebal, sepanjang +z, melengkung
    N,K=20,10;v=[];f=[]
    for i in range(N+1):
        u=i/N;W=max(.012,w*sin(pi*min(1,u*.94+.05))**.8)
        for j in range(K):a=TAU*j/K;v.append((W*cos(a),tebal*sin(a)*(1-.6*u)-.22*l*u*u,l*u))
    f=[(i*K+j,i*K+(j+1)%K,(i+1)*K+(j+1)%K,(i+1)*K+j) for i in range(N) for j in range(K)]+[tuple(range(K)),tuple(range(N*K,(N+1)*K))];return obj(v,f,m,par,sub=1)
# permukaan kaca wajah
FX,FY,FZ,FC=.86,.93,.66,-.13
def muka(x,z,o=.012):q=max(0,1-(abs(x)/FX)**2.3-(abs(z)/FZ)**2.3);return Vector((x,FC-(FY*q**.46)-o,z))
def tempel(garis,m,par,ring=8):  # bidang tertutup 2D -> menempel di kaca wajah
    n=len(garis);cx=sum(p[0] for p in garis)/n;cz=sum(p[1] for p in garis)/n;v=[muka(cx,cz)]+[muka(cx+(p[0]-cx)*k/ring,cz+(p[1]-cz)*k/ring) for k in range(1,ring+1) for p in garis];f=[(0,1+i,1+(i+1)%n) for i in range(n)]+[(1+(k-1)*n+i,1+k*n+i,1+k*n+(i+1)%n,1+(k-1)*n+(i+1)%n) for k in range(1,ring) for i in range(n)];return obj(v,f,m,par)
class Tara:
    TINGGI=4.4
    def __init__(s,budaya='jawa',warna=((.93,.55,.16),(.96,.80,.52)),mata=(.22,.80,1)):
        KU=s.KU=mat('kulit',(.90,.86,.79),.42,sss=.35,noise=.10);PU=mat('sendi',(.10,.15,.18),.5,noise=.08);EM=mat('emas',(.86,.60,.32),.24,1,noise=.07);KC=mat('kaca',(.010,.018,.024),.16,coat=.6);KN=s.KN=kain(budaya);s.MT=mat('mata',mata,.6,emi=1.05);s.PP=mat('pipi',(1,.42,.36),.6,emi=.55);D0=mat('daun0',warna[0],.38,sss=.4,coat=.3);D1=mat('daun1',warna[1],.42,sss=.5,coat=.2)
        s.akar=empty();s.B=empty((0,0,0),s.akar);B=s.B
        # badan
        TB=lambda z:[(.40,2.52),(.52,2.34),(.60,2.05),(.63,1.75),(.62,1.45),(.55,1.2)]
        P=[(.001,2.62),(.26,2.60)]+TB(0)+[(.36,1.06),(.001,1.02)];lathe(P[::-1],KU,B);s.leher=limb(.35,.23,.2,PU,B);s.leher.location=(0,0,2.45);torus(.30,.045,EM,B,(0,0,2.61))
        # kain bawah: dililit, bermotif
        n,K=96,10;z0,z1=1.62,.62;rr=lambda t:.635+.12*t+.03*sin(pi*t);v=[(rr(k/K)*(1+.016*sin(9*TAU*i/n)*k/K)*cos(TAU*i/n),rr(k/K)*(1+.016*sin(9*TAU*i/n)*k/K)*sin(TAU*i/n),z0+(z1-z0)*k/K) for k in range(K+1) for i in range(n)];f=[(k*n+i,k*n+(i+1)%n,(k+1)*n+(i+1)%n,(k+1)*n+i) for k in range(K) for i in range(n)];uv=[[(i/n*8,-k/K*1.75),((i+1)/n*8,-k/K*1.75),((i+1)/n*8,-(k+1)/K*1.75),(i/n*8,-(k+1)/K*1.75)] for k in range(K) for i in range(n)]
        o=obj(v,f,KN,B,uv);q=o.modifiers.new('t','SOLIDIFY');q.thickness=.045;torus(.655,.034,EM,B,(0,0,1.60))
        # selendang dari bahu kiri ke pinggul kanan
        M=110;W=.17;v=[];f=[];uv=[]
        def ring(a,w):   # titik di badan pada bidang miring
            nrm=Vector((sin(.80),0,cos(.80)));u=Vector((cos(.80),0,-sin(.80)));w0=Vector((0,0,1.98))+nrm*w;d=u*cos(a)+Vector((0,-1,0))*sin(a);r=.2
            for _ in range(60):
                p=w0+d*r;zz=min(2.52,max(1.06,p.z));T=[(1.06,.36),(1.2,.55),(1.45,.62),(1.75,.63),(2.05,.60),(2.34,.52),(2.52,.40)];rb=next(a0[1]+(b0[1]-a0[1])*(zz-a0[0])/(b0[0]-a0[0]) for a0,b0 in zip(T,T[1:]) if zz<=b0[0])
                if math.hypot(p.x,p.y)>rb+.035 or p.z>2.60 or p.z<1.10:break
                r+=.016
            return w0+d*r
        for i in range(M):
            for j in range(5):v.append(ring(TAU*i/M,-W+2*W*j/4))
        for i in range(M):
            for j in range(4):a=i*5+j;b=((i+1)%M)*5+j;f.append((a,a+1,b+1,b));uv.append([(i/M*9,j/4*.85),(i/M*9,(j+1)/4*.85),((i+1)/M*9,(j+1)/4*.85),((i+1)/M*9,j/4*.85)])
        o=obj(v,f,KN,B,uv);q=o.modifiers.new('h','SMOOTH');q.iterations=6;q.factor=.5;q=o.modifiers.new('t','SOLIDIFY');q.thickness=.05;q.offset=1
        # kepala
        s.H=empty((0,0,3.42),B);H=s.H;ball((1.06,.94,.90),KU,H,e=.86);kc=[];n,k=72,18
        v=[muka(0,0,0)]+[muka(FX*.985*j/k*math.copysign(abs(cos(TAU*i/n))**.87,cos(TAU*i/n)),FZ*.985*j/k*math.copysign(abs(sin(TAU*i/n))**.87,sin(TAU*i/n)),0) for j in range(1,k+1) for i in range(n)];v+=[p+Vector((0,.35,0)) for p in v[-n:]];f=[(0,1+i,1+(i+1)%n) for i in range(n)]+[(1+(j-1)*n+i,1+j*n+i,1+j*n+(i+1)%n,1+(j-1)*n+(i+1)%n) for j in range(1,k+1) for i in range(n)];obj(v,f,KC,H)
        for x in(-1,1):o=lathe([(.001,-.07),(.2,-.07),(.235,-.03),(.235,.03),(.2,.08),(.001,.09)],EM,H,48);o.rotation_euler=(0,x*pi/2,0);o.location=(x*1.04,.02,-.02);o=ball((.05,.13,.13),s.MT,H,(x*1.12,.02,-.02))
        s.daun=[]
        for i,(a,l,w) in enumerate([(-1.02,.50,.15),(-.52,.66,.19),(0,.80,.22),(.52,.66,.19),(1.02,.50,.15)]):e=empty((sin(a)*.24,.06,.80),H);o=daun(l,w,D0 if i%2==0 else D1,e);s.daun.append((e,a))
        # tangan dan kaki
        s.L=[];s.J=[]
        for x in(-1,1):
            g={'x':x,'a':limb(.50,.155,.135,KU,B),'b':limb(.44,.135,.115,KU,B),'s':ball((.15,.15,.15),PU,B)};h=g['h']=empty((0,0,0),B);ball((.155,.10,.17),KU,h,(0,0,.14),.9)
            for j,(dx,l) in enumerate(((-.095,.15),(-.032,.19),(.032,.185),(.095,.145))):o=limb(l,.043,.038,KU,h);o.location=(dx,-.01,.26);o.rotation_euler=(.18,dx*1.4,0)
            o=limb(.15,.05,.042,KU,h);o.location=(-x*.13,-.02,.10);o.rotation_euler=(.25,-x*.75,0)
            torus(.125,.03,EM,h,(0,0,-.03))
            if x>0:   # jam ZENTRA di pergelangan kiri
                torus(.13,.045,PU,h,(0,0,-.10));o=ball((.125,.05,.14),mat('titan',(.62,.64,.66),.28,1,noise=.06),h,(0,-.165,-.10),.45);o=ball((.10,.02,.115),s.MT if 0 else KC,h,(0,-.207,-.10),.45);s.jam=ball((.045,.012,.045),mat('nyala',(1,.62,.25),.4,emi=3),h,(0,-.222,-.10))
            s.L.append(g);limb(.62,.21,.19,PU,s.akar).location=(x*.27,0,.24);o=ball((.24,.36,.19),KU,s.akar,(x*.28,-.09,.17),.82);o=ball((.25,.37,.055),EM,s.akar,(x*.28,-.09,.045),.7)
        s.wajah=[];s.pose()
    def tangan(s,g,t,siku=None,puntir=0,tel=None):   # IK dua ruas; t: posisi pergelangan
        x=g['x'];A=Vector((x*.60,0,2.24));t=Vector(t);a,b=.50,.46;d=t-A;L=min(d.length,a+b-.004);d.normalize();t=A+d*L;k=(a*a-b*b+L*L)/(2*L);h=math.sqrt(max(0,a*a-k*k));p=Vector(siku or (x*1,.35,-.6));p=(p-d*p.dot(d)).normalized();E=A+d*k+p*h;arah(g['a'],A,E);arah(g['b'],E,t);g['s'].location=E
        d2=(Vector(tel) if tel else (t-E)).normalized();h=g['h'];h.location=t+(t-E).normalized()*.03;h.rotation_mode='QUATERNION';h.rotation_quaternion=d2.to_track_quat('Z','Y')@Matrix.Rotation(puntir,3,'Z').to_quaternion()
    def ekspresi(s,buka=0,kedip=0,lirik=(0,0),senyum=1,lebar=1,sipit=0):
        for o in s.wajah:m=o.data;bpy.data.objects.remove(o);bpy.data.meshes.remove(m)
        W=s.wajah=[];lx,lz=lirik;h=.185*(1-kedip)+.014
        for x in(-1,1):
            cx,cz=x*.33+lx*.10,.06+lz*.09
            if sipit:g=[(cx+.14*cos(pi-pi*i/16),cz-.03+.12*sin(pi*i/16)) for i in range(17)]+[(cx+.085*cos(pi*i/16),cz-.045+.055*sin(pi*i/16)) for i in range(17)]
            else:g=[(cx+.115*math.copysign(abs(cos(TAU*i/40))**.85,cos(TAU*i/40)),cz+h*math.copysign(abs(sin(TAU*i/40))**.85,sin(TAU*i/40))) for i in range(40)]
            W.append(tempel(g,s.MT,s.H));W.append(tempel([(x*.56+.095*cos(TAU*i/28),-.18+.052*sin(TAU*i/28)) for i in range(28)],s.PP,s.H,4))
        cx,cz=lx*.05,-.26+lz*.04;w=.155*lebar
        if buka<.08:a=.075*senyum;g=[(cx-w+2*w*i/18,cz+.02-a*sin(pi*i/18)) for i in range(19)]+[(cx+w-2*w*i/18,cz-.018-a*sin(pi*(1-i/18))) for i in range(19)]
        else:b=.04+.19*buka;g=[(cx+w*cos(pi*i/14),cz+.03+.022*sin(pi*i/14)) for i in range(15)]+[(cx-w*cos(pi*i/18),cz+.03-b*sin(pi*i/18)**.8) for i in range(1,18)]
        W.append(tempel(g,s.MT,s.H))
    def pose(s,gerak='diam',u=0,buka=0,kedip=None):   # u 0..1, berputar
        w=TAU*u;n=sin(w);B,H=s.B,s.H;B.location=(0,0,.014*n);B.rotation_euler=(0,.012*sin(w),0);H.rotation_euler=(.02*sin(w+.6),.03*sin(w),.05*sin(w));kd=kedip if kedip is not None else max(0,1-abs(u-.62)/.05);L,Rt=s.L[1],s.L[0];T=s.tangan;E=dict(buka=buka,kedip=kd)
        sL=((.80,-.06,1.50+.02*n),);sR=((-.80,-.06,1.50+.02*n),)
        if gerak=='diam':T(L,*sL);T(Rt,*sR)
        if gerak=='simak':H.rotation_euler=(.05+.02*n,-.17+.02*n,-.16);B.rotation_euler=(.05,-.03,0);T(L,*sL);T(Rt,(-1.13,-.22,2.98+.012*n),(-1,.1,-.7),.9,(.15,.1,1));E['lirik']=(.25,.1);E['senyum']=.8
        if gerak=='pikir':H.rotation_euler=(-.08,.10+.02*n,.16+.04*n);T(L,(.30,-.62,1.72),(1,.1,-.6),0,(-.9,-.1,.25));T(Rt,(-.24,-.86,2.42+.012*n),(-1,-.1,-.8),.4,(.25,-.05,1));E.update(lirik=(.5+.15*n,.75),senyum=.25,lebar=.6)
        if gerak=='bicara':H.rotation_euler=(.05*sin(2*w),.05*sin(w),.09*sin(w+1));T(L,(.86,-.62,1.98+.10*sin(w)),(1,.4,-.7),-.5,(.30,-.55,.75+.2*sin(w)));T(Rt,(-.86,-.62,1.98+.10*sin(w+2.2)),(-1,.4,-.7),.5,(-.30,-.55,.75+.2*sin(w+2.2)))
        if gerak=='napas':k=u;B.location=(0,0,.04*k);H.rotation_euler=(-.08*k,0,0);a=.25+1.35*k;T(L,(.62+.38*sin(a),-.42+.2*k,1.52+1.12*k),(1,.3,-.5),0,(.35*k-.5*(1-k),-.3,.5+k));T(Rt,(-.62-.38*sin(a),-.42+.2*k,1.52+1.12*k),(-1,.3,-.5),0,(-.35*k+.5*(1-k),-.3,.5+k));E.update(kedip=1,senyum=.9)
        if gerak=='salam':H.rotation_euler=(.02,-.12,.03*n);T(L,*sL);T(Rt,(-1.16+.05*sin(2*w),-.34,2.78),(-1,.1,-.6),0,(-.05+.42*sin(2*w),-.05,1));E.update(buka=.55 if buka==0 else buka,sipit=1 if .3<u<.75 else 0)
        for i,(e,a) in enumerate(s.daun):e.rotation_euler=(-.10+.04*sin(w+i),a*(1+.05*n)+.03*sin(w+i*.8),0)
        s.ekspresi(**E)
WARNA={'jawa':((.62,.30,.06),(.90,.74,.45)),'bali':((.80,.10,.06),(.95,.72,.20)),'sunda':((.10,.30,.45),(.75,.85,.88)),'batak':((.55,.04,.04),(.92,.88,.82)),'aceh':((.75,.42,.05),(.10,.40,.22)),'papua':((.60,.16,.06),(.93,.72,.30)),'betawi':((.92,.38,.08),(.18,.62,.42)),'dayak':((.72,.09,.05),(.95,.80,.35)),'minahasa':((.10,.42,.24),(.88,.78,.40)),'bugis':((.45,.16,.55),(.93,.76,.42)),'toraja':((.62,.09,.05),(.93,.70,.24)),'melayu':((.90,.66,.12),(.16,.50,.30)),'dani':((.46,.24,.10),(.88,.66,.38))}
def panggung(px):
    bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene;S.render.engine='CYCLES';pr=bpy.context.preferences.addons['cycles'].preferences;pr.compute_device_type='OPTIX';pr.get_devices()
    for d in pr.devices:d.use=d.type=='OPTIX'
    S.cycles.device='GPU';S.cycles.samples=32;S.cycles.use_denoising=True;S.render.film_transparent=True;S.view_settings.view_transform='Standard';S.render.use_persistent_data=True;S.render.resolution_x=S.render.resolution_y=px
    w=bpy.data.worlds.new('w');S.world=w;w.use_nodes=True;b=w.node_tree.nodes['Background'].inputs;b[0].default_value=(.72,.82,.90,1);b[1].default_value=.42
    for loc,sz,e,c in(((-5,-6,7),3,500,(1,.90,.76)),((6,-4,3),4,190,(.72,.90,1)),((2.5,6,6),3,260,(1,.80,.55)),((-5,5,4),3,160,(.6,.85,1))):l=bpy.data.lights.new('a','AREA');l.size=sz;l.energy=e;l.color=c;o=bpy.data.objects.new('a',l);o.location=loc;o.visible_glossy=loc[1]>0;S.collection.objects.link(o);o.rotation_euler=(Vector((0,0,2.4))-o.location).to_track_quat('-Z','Y').to_euler()
    return S
def kamera(S,pos,tgt,lens=70):
    d=bpy.data.cameras.new('c');d.lens=lens;o=bpy.data.objects.new('c',d);o.location=pos;o.rotation_euler=(Vector(tgt)-Vector(pos)).to_track_quat('-Z','Y').to_euler();S.collection.objects.link(o);S.camera=o;return o
if __name__=='__main__' and sys.argv[sys.argv.index('-P')+1].endswith('maskot.py'):
    A=sys.argv[sys.argv.index('--')+1:];UJI='uji' in A;A=[a for a in A if a!='uji'];et=A[0];GER=A[1:]
    S=panggung(420);T=Tara(et,WARNA[et]);N={'diam':12,'simak':8,'pikir':12,'bicara':8,'napas':12,'salam':16,'penuh':1}
    CB=kamera(S,(0,-13.5,3.15),(0,0,2.92),100);CP=kamera(S,(-2.4,-14.5,3.2),(0,0,2.18),88)
    for g in GER:
        D=f'{R}/assets-src/maskot/{et}';os.makedirs(D,exist_ok=True);S.camera=CP if g in('penuh','salam') else CB
        S.render.resolution_x=S.render.resolution_y=1400 if g=='penuh' else 420;S.cycles.samples=160 if g=='penuh' else 32
        for f in(range(0,N[g],max(1,N[g]//2)) if UJI else range(N[g])):
            for b in((0,.45,1) if g=='bicara' and not UJI else (.7 if g=='bicara' else 0,)):
                T.pose('salam' if g=='penuh' else g,.12 if g=='penuh' else (f/(N[g]-1) if g=='napas' else f/N[g]),b);S.render.filepath=f'{D}/{g}{f:02d}'+(f'_{int(b*10)}' if g=='bicara' else '')+'.png';bpy.ops.render.render(write_still=True)
    print('SELESAI')
