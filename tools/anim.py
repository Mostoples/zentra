# Aset animasi aplikasi: blender -b --factory-startup -P tools/anim.py -- [uji] napas nadi ayun putar rendah langkah pangan bunyi rehat
import bpy,bmesh,math,sys,os
from mathutils import Vector
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));A=sys.argv[sys.argv.index('--')+1:];UJI='uji' in A
pi,TAU=math.pi,2*math.pi;sin,cos=math.sin,math.cos
def reset():
    global S,C,CER,GOLD,DARK,SAGE,STONE
    bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene;C=S.collection
    CER=mat('cer',(.84,.84,.83),.34,0,.35);STONE=mat('stone',(.36,.40,.41),.55);GOLD=mat('gold',(.80,.60,.38),.26,1);DARK=mat('dark',(.035,.06,.075),.3,0,.5);SAGE=mat('sage',(.20,.33,.22),.5)
    S.render.engine='CYCLES';pr=bpy.context.preferences.addons['cycles'].preferences;pr.compute_device_type='OPTIX';pr.get_devices()
    for d in pr.devices:d.use=True
    S.cycles.device='GPU';S.cycles.samples=64;S.cycles.use_denoising=True;S.render.film_transparent=True;S.view_settings.view_transform='Standard';S.view_settings.exposure=.05;S.render.use_persistent_data=True
    w=bpy.data.worlds.new('w');S.world=w;w.use_nodes=True;b=w.node_tree.nodes['Background'].inputs;b[0].default_value=(.80,.87,.92,1);b[1].default_value=.45
    for loc,sz,e,c in(((-5,-5,7),3.2,430,(1,.88,.72)),((6,-3,4),5,170,(.8,.92,1)),((1,7,6),4,330,(.92,.96,1))):
        l=bpy.data.lights.new('a','AREA');l.size=sz;l.energy=e;l.color=c;o=bpy.data.objects.new('a',l);o.location=loc;C.objects.link(o);o.rotation_euler=(-o.location).to_track_quat('-Z','Y').to_euler()
def mat(n,c,r,m=0,coat=0):
    M=bpy.data.materials.new(n);M.use_nodes=True;i=M.node_tree.nodes['Principled BSDF'].inputs;i['Base Color'].default_value=(*c,1);i['Roughness'].default_value=r;i['Metallic'].default_value=m;i['Coat Weight'].default_value=coat;return M
def obj(v,f,m,par=None,sub=0):
    me=bpy.data.meshes.new('m');me.from_pydata(v,[],f);b=bmesh.new();b.from_mesh(me);bmesh.ops.recalc_face_normals(b,faces=b.faces);b.to_mesh(me);b.free();me.materials.append(m);o=bpy.data.objects.new('o',me);C.objects.link(o)
    for p in me.polygons:p.use_smooth=True
    if sub:q=o.modifiers.new('s','SUBSURF');q.levels=q.render_levels=sub
    else:q=o.modifiers.new('e','EDGE_SPLIT');q.split_angle=math.radians(50)
    o.parent=par;return o
def empty(loc=(0,0,0),par=None):o=bpy.data.objects.new('e',None);C.objects.link(o);o.location=loc;o.parent=par;return o
def lathe(prof,m,par=None,n=96):   # prof (r,z)
    v=[(r*cos(TAU*i/n),r*sin(TAU*i/n),z) for r,z in prof for i in range(n)];f=[(k*n+i,k*n+(i+1)%n,(k+1)*n+(i+1)%n,(k+1)*n+i) for k in range(len(prof)-1) for i in range(n)]
    f+=[tuple(range(n)),tuple(range((len(prof)-1)*n,len(prof)*n))];return obj(v,f,m,par)
def ball(r,m,par=None,loc=(0,0,0),s=(1,1,1)):
    o=lathe([(max(1e-4,r*sin(pi*i/32)),-r*cos(pi*i/32)) for i in range(33)],m,par,48);o.location=loc;o.scale=s;return o
def limb(l,r0,r1,m,par,d=-1):   # anggota badan meruncing sepanjang z
    p=[(max(1e-4,r0*sin(pi/2*i/8)),d*-r0*cos(pi/2*i/8)) for i in range(9)]+[(r0+(r1-r0)*t+.18*r0*sin(pi*t),d*l*t) for t in[.1*i for i in range(1,10)]]+[(max(1e-4,r1*cos(pi/2*i/8)),d*(l+r1*sin(pi/2*i/8))) for i in range(9)]
    return lathe(p,m,par,40)
def torus(Rr,r,m,par=None,n=128,k=20):
    return obj([((Rr+r*cos(TAU*j/k))*cos(TAU*i/n),(Rr+r*cos(TAU*j/k))*sin(TAU*i/n),r*sin(TAU*j/k)) for i in range(n) for j in range(k)],[(i*k+j,((i+1)%n)*k+j,((i+1)%n)*k+(j+1)%k,i*k+(j+1)%k) for i in range(n) for j in range(k)],m,par)
def floor(r=9,z=0):
    o=obj([(r*cos(TAU*i/64),r*sin(TAU*i/64),z) for i in range(64)],[tuple(range(64))],STONE);o.is_shadow_catcher=True
def camera(pos,tgt,scale):
    d=bpy.data.cameras.new('c');d.type='ORTHO';d.ortho_scale=scale;o=bpy.data.objects.new('c',d);o.location=pos;o.rotation_euler=(Vector(tgt)-Vector(pos)).to_track_quat('-Z','Y').to_euler();C.objects.link(o);S.camera=o
def run(name,N,px,upd):
    D=f'{R}/assets-src/anim/{name}';os.makedirs(D,exist_ok=True);S.render.resolution_x=S.render.resolution_y=px
    for f in([0,N//4,N//2,3*N//4] if UJI else range(N)):upd(f);S.render.filepath=f'{D}/f{f:03d}.png';bpy.ops.render.render(write_still=True)
def napas():
    P=[];tip=lambda t:max(.035,sin(pi*min(1,t*.97+.03)**.72))
    for ring,(n,l,w,off) in enumerate([(8,1.75,.46,0),(8,1.42,.38,pi/8),(5,.95,.27,0)]):
        for i in range(n):
            z=empty();z.rotation_euler[2]=TAU*i/n+off;h=empty((.16-.03*ring,0,.10+.06*ring),z);v=[];f=[];U,V=16,8
            for a in range(U+1):
                t=a/U
                for b in range(V+1):
                    q=b/V*2-1;y=q*w*tip(t)*(1-.0*t);v.append((l*t,y,.16*l*sin(pi*t*.9)*-.55+.42*w*q*q*tip(t)+.10*t*t))
            for a in range(U):
                for b in range(V):k=a*(V+1)+b;f.append((k,k+1,k+V+2,k+V+1))
            o=obj(v,f,CER if ring!=1 else STONE if False else CER,h);m=o.modifiers.new('t','SOLIDIFY');m.thickness=.035;P.append((h,ring))
    ball(.2,GOLD,None,(0,0,.26));lathe([(.02,0),(.42,0),(.46,.05),(.40,.1),(.02,.12)],GOLD);floor();camera((0,-7,5.4),(0,0,.62),4.5)
    def u(f):
        k=f/23
        for h,r in P:h.rotation_euler[1]=-math.radians([[80,16],[84,40],[87,62]][r][0]*(1-k)+[[80,16],[84,40],[87,62]][r][1]*k)
    run('napas',24,480,u)
def nadi():
    Q=[(torus(.98+.235*i,.085,GOLD if i==0 else CER),.98+.235*i) for i in range(6)];lathe([(.01,-.16),(2.42,-.16),(2.46,-.12),(2.42,-.08),(.01,-.08)],STONE);d=lathe([(.01,-.1),(.80,-.1),(.84,-.05),(.84,.1),(.80,.14),(.01,.14)],DARK);camera((0,0,9),(0,0,0),5.05);S.camera.rotation_euler=(0,0,0)
    def u(f):
        t=f/23;d.location.z=-.09*sin(pi*min(1,t*3.2))
        for o,r in Q:x=(r-(.7+2.6*t))/.30;o.location.z=.36*math.exp(-x*x)*(1-t)*(1 if f else 0)
    run('nadi',24,560,u)
def orang(gaya):
    root=empty();hip=empty((0,0,2.0),root);ball(.27,CER,hip,(0,0,0),(1.05,.72,.8));sp=empty((0,0,.16),hip);tor=limb(.78,.235,.35,CER,sp,1);tor.scale=(1,.62,1);ball(.12,GOLD,sp,(0,0,.0))
    nk=empty((0,0,1.16),sp);limb(.16,.09,.085,GOLD,nk,1);ball(.235,CER,nk,(0,0,.42),(.86,.94,1.14));J={}
    for s,n in((1,'R'),(-1,'L')):
        a=empty((s*.44,0,.90),sp);ball(.115,GOLD,a);limb(.60,.105,.085,CER,a);e=empty((0,0,-.68),a);ball(.09,GOLD,e);limb(.54,.08,.058,CER,e);h=empty((0,0,-.62),e);ball(.062,GOLD,h);ball(.11,CER,h,(0,0,-.13),(.55,.85,1.35))
        t=empty((s*.19,0,-.08),hip);ball(.135,GOLD,t);limb(.80,.15,.105,CER,t);k=empty((0,0,-.90),t);ball(.112,GOLD,k);limb(.76,.102,.068,CER,k);f=empty((0,0,-.86),k);ball(.075,GOLD,f);ball(.13,CER,f,(0,-.13,-.07),(.85,1.95,.55));J[n]=dict(a=a,e=e,h=h,t=t,k=k,f=f)
    floor();camera((3.4,-8.2,3.0),(0,0,1.80),4.7)
    def leg(n,th,kn):J[n]['t'].rotation_euler[0]=-th;J[n]['k'].rotation_euler[0]=kn;J[n]['f'].rotation_euler[0]=-(kn-th)
    def u(f):
        p=TAU*f/48;s=sin(p)
        for n in 'RL':
            for q in J[n].values():q.rotation_euler=(0,0,0)
        hip.location=(0,0,2.0);hip.rotation_euler=sp.rotation_euler=nk.rotation_euler=(0,0,0);g={'R':1,'L':-1}
        if gaya=='ayun':
            sp.rotation_euler=(0,.36*s,0);nk.rotation_euler=(0,-.16*s,0);hip.location.x=-.10*s
            for n in 'RL':J[n]['a'].rotation_euler=(0,-g[n]*(1.62+.30*s*g[n]),0);J[n]['e'].rotation_euler=(0,-g[n]*.16,0);J[n]['t'].rotation_euler=(0,-g[n]*.17+.05*s,0);J[n]['f'].rotation_euler=(0,g[n]*.17,0)
            hip.location.z=1.975
        if gaya=='putar':
            for n in 'RL':J[n]['a'].rotation_euler=(-.72,-g[n]*.42,0);J[n]['e'].rotation_euler=(-1.15+.30*cos(p),0,g[n]*.42*s);J[n]['h'].rotation_euler=(.75*cos(p+.6),.0,g[n]*.95*sin(p+.6))
            sp.rotation_euler=(0,0,.05*s)
        if gaya=='rendah':
            d=.82*(1-cos(p))/2;hip.location=(0,.10*sin(d),2.0-1.76*(1-cos(d)));sp.rotation_euler=(.30*d,0,0)
            for n in 'RL':leg(n,d,2*d);J[n]['a'].rotation_euler=(-1.5*(1-cos(p))/2-.1,-g[n]*.10,0);J[n]['e'].rotation_euler=(-.12,0,0)
        if gaya=='langkah':
            for n in 'RL':
                r=max(0,s*g[n])**1.15;leg(n,.95*r,1.45*r);J[n]['f'].rotation_euler[0]=.2*r;J[n]['a'].rotation_euler=(.62*s*g[n],-g[n]*.12,0);J[n]['e'].rotation_euler=(-.75,0,0)
            hip.location.z=2.0+.035*abs(s);sp.rotation_euler=(.04,0,.09*s)
    run(gaya,48,440,u)
def pangan():
    lathe([(.02,0),(1.0,0),(1.06,.06),(1.0,.16),(.66,.30),(.60,.46),(.78,.62),(1.28,1.02),(1.46,1.5),(1.48,1.62),(1.42,1.68),(1.33,1.62),(1.22,1.25),(.9,.95),(.4,.80),(.02,.78)],CER);torus(1.475,.035,GOLD).location.z=1.6
    T=empty((0,0,.92));q=lathe([(.02,-.06),(.20,-.04),(.33,.10),(.34,.24),(.20,.55),(.125,.95),(.12,1.7),(.17,2.0),(.20,2.15),(.14,2.28),(.02,2.32)],STONE,T);B=[];
    for i in range(26):
        a=i*2.4;r=.42+.62*((i*7)%11)/11;B.append((ball(.085+.03*(i%3),[GOLD,SAGE,SAGE,mat('kunyit',(.72,.34,.05),.5)][i%4],None),a,r))
    floor();camera((0,-7,4.6),(0,0,1.36),4.9)
    def u(f):
        p=TAU*f/48;T.location=(.42*cos(p),.42*sin(p),.90+.05*sin(2*p));T.rotation_euler=(-.26*sin(p),.26*cos(p),0)
        for o,a,r in B:
            d=cos(a-p);o.location=((r+.07*d)*cos(a),(r+.07*d)*sin(a),.86+.42*max(0,r-.35)**1.3+.05*max(0,d)+.09)
    run('pangan',48,440,u)
def bunyi():
    K=[];N=9
    for s in(-1,1):o=limb(3.3,.07,.07,STONE,None,1);o.location=(s*2.12,0,.12);l=lathe([(.02,0),(.42,0),(.44,.05),(.40,.1),(.02,.12)],STONE);l.location.x=s*2.12
    o=limb(4.24,.075,.075,GOLD,None,1);o.rotation_euler=(0,pi/2,0);o.location=(-2.12,0,3.42)
    for i in range(N):
        h=empty((-1.68+i*.42,0,3.42));L=2.55-i*.17;w=lathe([(.012,-.42),(.012,0)],DARK,h,8);t=lathe([(.125,-.42-L),(.15,-.42-L),(.158,-.41-L),(.158,-.44),(.15,-.42),(.125,-.42)],CER if i%2==0 else CER,h,40);g=torus(.162,.022,GOLD,h,48,10);g.location.z=-.42-L*.22;K.append((h,i))
    floor();camera((1.6,-8,2.7),(0,0,1.78),5.3)
    def u(f):
        p=TAU*f/48
        for h,i in K:h.rotation_euler=(.17*sin(p-i*.62)+.03*sin(2*p-i),.028*sin(p-i*.62+1),0)
    run('bunyi',48,440,u)
def rehat():
    m=mat('bulan',(.82,.82,.78),.6);nt=m.node_tree;b=nt.nodes['Principled BSDF'];tc=nt.nodes.new('ShaderNodeTexCoord');no=nt.nodes.new('ShaderNodeTexNoise');no.inputs['Scale'].default_value=1.5;no.inputs['Detail'].default_value=7;bp=nt.nodes.new('ShaderNodeBump');bp.inputs['Strength'].default_value=.35;bp.inputs['Distance'].default_value=.1
    sx=nt.nodes.new('ShaderNodeSeparateXYZ');mr=nt.nodes.new('ShaderNodeMapRange');mr.inputs[1].default_value=-.07;mr.inputs[2].default_value=.07;mx=nt.nodes.new('ShaderNodeMix');mx.data_type='RGBA';mx.inputs[6].default_value=(.045,.075,.095,1);mx.inputs[7].default_value=(.86,.84,.78,1)
    L=nt.links.new;L(tc.outputs['Object'],no.inputs['Vector']);L(no.outputs[0],bp.inputs['Height']);L(bp.outputs[0],b.inputs['Normal']);L(tc.outputs['Object'],sx.inputs[0]);L(sx.outputs[0],mr.inputs[0]);L(mr.outputs[0],mx.inputs[0]);cr=nt.nodes.new('ShaderNodeMapRange');cr.inputs[1].default_value=.42;cr.inputs[2].default_value=.60;cr.inputs[3].default_value=.70;cr.inputs[4].default_value=1.0;hs=nt.nodes.new('ShaderNodeHueSaturation');L(no.outputs[0],cr.inputs[0]);L(cr.outputs[0],hs.inputs['Value']);L(mx.outputs[2],hs.inputs['Color']);L(hs.outputs[0],b.inputs['Base Color'])
    M=ball(1.25,m,None,(0,0,1.9));O=empty((0,0,1.9));O.rotation_euler=(.30,.16,0);torus(1.86,.022,GOLD,O,200,12);e=empty((0,0,0),O);ball(.12,GOLD,e,(1.86,0,0));lathe([(.02,0),(1.2,0),(1.25,.04),(1.2,.09),(.02,.1)],CER);floor();camera((0,-8,2.9),(0,0,1.66),4.7)
    def u(f):p=TAU*f/48;M.rotation_euler[2]=-pi/2+.35+p;e.rotation_euler[2]=p
    run('rehat',48,440,u)
for n in[a for a in A if a!='uji']:
    reset();orang(n) if n in('ayun','putar','rendah','langkah') else globals()[n]()
print('SELESAI')
