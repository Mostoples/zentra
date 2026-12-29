# Film company profile ZENTRA "Isyarat". 24 fps, 40 detik.
# blender -b --factory-startup -P tools/film.py -- [uji] [awal akhir [langkah]]  -> assets-src/film/f/####.png (frame yang sudah ada dilewati)
# 12 teknik: derau prosedural, normal, kekasaran, ambient occlusion, bayangan arah lembut, subsurface, pantulan bidang air,
#            kaustik, fresnel, kabut volumetrik, bloom emisi, tone mapping ACES 2.0. Letaknya ditandai [n] di bawah.
import time,bpy,math,sys,os,random
from mathutils import Vector
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));sys.path.insert(0,R+'/tools');import maskot as K
from maskot import obj,empty,lathe,ball,torus,daun,mat
A=sys.argv[sys.argv.index('--')+1:];UJI='uji' in A;A=[int(a) for a in A if a.isdigit()];FPS=24;pi,TAU=math.pi,2*math.pi;sin,cos=math.sin,math.cos
S=K.panggung(100)
for o in list(bpy.data.objects):bpy.data.objects.remove(o)
W,H=(int(os.environ.get('LB','1600')),int(os.environ.get('LB','1600'))*9//16) if not UJI else (960,540);S.render.resolution_x,S.render.resolution_y=W,H;S.render.film_transparent=False
S.render.engine='BLENDER_EEVEE';E=S.eevee;E.taa_render_samples=24 if UJI else 64;E.use_raytracing=True;E.ray_tracing_method='SCREEN';E.ray_tracing_options.resolution_scale='2' if UJI else '1';E.use_fast_gi=True;E.fast_gi_method='AMBIENT_OCCLUSION_ONLY' if 0 else E.fast_gi_method;E.fast_gi_distance=3   # [4] AO
E.use_shadows=True;E.shadow_ray_count=2;E.shadow_step_count=8;E.volumetric_tile_size='4' if UJI else '2';E.volumetric_samples=96;E.volumetric_start=.5;E.volumetric_end=70;E.use_volumetric_shadows=True;E.volumetric_shadow_samples=16
CY='kabut' not in sys.argv     # lintasan 'kabut': hanya kabut volumetrik + berkas cahaya (EEVEE, tanpa bintik), ditumpuk di film_gabung.py
if CY:   # Cycles: pantulan bidang air, kabut, dan subsurface dihitung dengan pelacakan sinar
    S.render.engine='CYCLES';C=S.cycles;C.device='GPU';C.samples=int(os.environ.get('SPP','48'));C.use_adaptive_sampling=True;C.adaptive_threshold=.03;C.use_denoising=True;C.denoiser='OPTIX' if os.environ.get('DN')=='X' else 'OPENIMAGEDENOISE';C.denoising_use_gpu=True;C.max_bounces=6;C.diffuse_bounces=2;C.glossy_bounces=3;C.transmission_bounces=3;C.volume_bounces=0;C.caustics_reflective=C.caustics_refractive=False;C.sample_clamp_indirect=4;C.sample_clamp_direct=0;S.render.use_persistent_data=True
S.view_settings.view_transform='ACES 2.0';S.view_settings.exposure=.35   # [12]
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(min(1,max(0,(x-a)/(b-a))));mix=lambda a,b,t:a+(b-a)*t;vmix=lambda a,b,t:Vector(a).lerp(Vector(b),t)
# ---------- langit ----------
w=bpy.data.worlds.new('w');S.world=w;w.use_nodes=True;T=w.node_tree;bg=T.nodes['Background'];tc=T.nodes.new('ShaderNodeTexCoord');sp=T.nodes.new('ShaderNodeSeparateXYZ');cr=T.nodes.new('ShaderNodeValToRGB');T.links.new(tc.outputs['Generated'],sp.inputs[0]);mr=T.nodes.new('ShaderNodeMapRange');mr.inputs[1].default_value=-.05;mr.inputs[2].default_value=.75;T.links.new(sp.outputs[2],mr.inputs[0]);T.links.new(mr.outputs[0],cr.inputs[0]);T.links.new(cr.outputs[0],bg.inputs[0]);bg.inputs[1].default_value=.75
e=cr.color_ramp.elements;e[0].position=0;e[0].color=(1,.42,.16,1);e[1].position=1;e[1].color=(.006,.022,.045,1)
for p,c in((.12,(.80,.30,.16,1)),(.24,(.16,.17,.22,1)),(.48,(.022,.075,.115,1))):x=e.new(p);x.color=c
def lampu(t,loc,tgt,en,c,sz=1):
    l=bpy.data.lights.new('l',t);l.energy=en;l.color=c
    if t=='SUN':l.angle=math.radians(sz)      # [5] matahari dengan piringan lebar -> tepi bayangan lembut
    elif t=='AREA':l.size=sz
    o=bpy.data.objects.new('l',l);S.collection.objects.link(o);o.location=loc;o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler();return o
SUN=lampu('SUN',(-22,16,13),(0,0,1),4.2,(1,.60,.32),3);SUN.data.volume_factor=.12
KEY=lampu('AREA',(-5,-8,7),(0,0,2),520,(1,.84,.68),4);RIM=lampu('AREA',(6,6,6),(0,0,2.4),480,(.45,.85,1),3);KEY.data.volume_factor=RIM.data.volume_factor=.08
for o_ in(KEY,RIM):o_.visible_glossy=False;o_.visible_camera=False
DPN=lampu('AREA',(0,-17,11),(0,14,3),2600,(1,.86,.70),9);DPN.visible_glossy=False;DPN.data.volume_factor=0
def sorot(loc,tgt,en,c,sud,vf):     # berkas cahaya yang terlihat di dalam kabut
    o=lampu('SPOT',loc,tgt,en,c);o.data.spot_size=math.radians(sud);o.data.spot_blend=.6;o.data.shadow_soft_size=.15;o.data.volume_factor=vf;o.visible_glossy=False;return o
SR=[sorot((-13,21,15),(-1,-1,0),9000,(1,.60,.28),13,22),sorot((-8,25,17),(1.5,1,0),8000,(1,.66,.34),7,24),sorot((12,24,16),(1,0,0),7000,(.40,.75,1),9,14)]
SR0=[((-13,21,15),(-1,-1,0),9000),((-8,25,17),(1.5,1,0),8000),((12,24,16),(1,0,0),7000)]
# ---------- bahan ----------
def simpul(M):return M.node_tree,M.node_tree.nodes['Principled BSDF']
def kaustik(T,vek):    # [8] jaring cahaya air: dua Voronoi bergerak, tepinya dipertajam
    o=[]
    for s,k in((.9,1),(1.25,-1)):
        ns=T.nodes.new('ShaderNodeTexNoise');ns.inputs['Scale'].default_value=1.1;T.links.new(vek,ns.inputs['Vector']);ad=T.nodes.new('ShaderNodeVectorMath');ad.operation='MULTIPLY_ADD';ad.inputs[1].default_value=(.55,)*3;T.links.new(ns.outputs[1],ad.inputs[0]);T.links.new(vek,ad.inputs[2]);v=T.nodes.new('ShaderNodeTexVoronoi');v.voronoi_dimensions='4D';v.feature='F1';v.inputs['Scale'].default_value=s;T.links.new(ad.outputs[0],v.inputs['Vector']);v.name=f'KAU{k}';mp=T.nodes.new('ShaderNodeMapRange');mp.inputs[1].default_value=.38;mp.inputs[2].default_value=.92;T.links.new(v.outputs['Distance'],mp.inputs[0]);p=T.nodes.new('ShaderNodeMath');p.operation='POWER';p.inputs[1].default_value=3.2;T.links.new(mp.outputs[0],p.inputs[0]);o.append(p)
    m=T.nodes.new('ShaderNodeMath');m.operation='ADD';T.links.new(o[0].outputs[0],m.inputs[0]);T.links.new(o[1].outputs[0],m.inputs[1]);return m.outputs[0]
KAU=[]
def batu(n,c,basah=.0,kau=0,skala=1.2):
    M=mat(n,c,.7);T,b=simpul(M);tc=T.nodes.new('ShaderNodeTexCoord');P=tc.outputs['Object']
    n1=T.nodes.new('ShaderNodeTexNoise');n1.inputs['Scale'].default_value=skala;n1.inputs['Detail'].default_value=10;n1.inputs['Roughness'].default_value=.62;T.links.new(P,n1.inputs['Vector'])   # [1]
    vr=T.nodes.new('ShaderNodeTexVoronoi');vr.feature='DISTANCE_TO_EDGE';vr.inputs['Scale'].default_value=skala*.8;ad=T.nodes.new('ShaderNodeVectorMath');ad.operation='MULTIPLY_ADD';ad.inputs[1].default_value=(.8,)*3;T.links.new(n1.outputs[1],ad.inputs[0]);T.links.new(P,ad.inputs[2]);T.links.new(ad.outputs[0],vr.inputs['Vector']);rt=T.nodes.new('ShaderNodeMapRange');rt.inputs[2].default_value=.03;T.links.new(vr.outputs[0],rt.inputs[0])
    r=T.nodes.new('ShaderNodeValToRGB');r.color_ramp.elements[0].position=.32;r.color_ramp.elements[0].color=(*[x*.38 for x in c],1);r.color_ramp.elements[1].position=.70;r.color_ramp.elements[1].color=(*[min(1,x*1.35) for x in c],1);T.links.new(n1.outputs[0],r.inputs[0]);mx=T.nodes.new('ShaderNodeMix');mx.data_type='RGBA';mx.blend_type='MULTIPLY';mx.inputs[0].default_value=.55;T.links.new(r.outputs[0],mx.inputs[6]);T.links.new(rt.outputs[0],mx.inputs[7]);T.links.new(mx.outputs[2],b.inputs['Base Color'])
    f=T.nodes.new('ShaderNodeTexNoise');f.inputs['Scale'].default_value=skala*16;f.inputs['Detail'].default_value=8;T.links.new(P,f.inputs['Vector']);a=T.nodes.new('ShaderNodeMath');a.operation='MULTIPLY_ADD';a.inputs[1].default_value=.25;T.links.new(f.outputs[0],a.inputs[0]);T.links.new(rt.outputs[0],a.inputs[2]);bp=T.nodes.new('ShaderNodeBump');bp.inputs['Strength'].default_value=.55;bp.inputs['Distance'].default_value=.05;T.links.new(a.outputs[0],bp.inputs['Height']);T.links.new(bp.outputs[0],b.inputs['Normal'])   # [2]
    g=T.nodes.new('ShaderNodeMapRange');g.inputs[1].default_value=.38;g.inputs[2].default_value=.62;g.inputs[3].default_value=.10 if basah else .55;g.inputs[4].default_value=.62 if basah else .9;T.links.new(n1.outputs[0],g.inputs[0]);T.links.new(g.outputs[0],b.inputs['Roughness'])   # [3] basah dan kering
    if kau:
        ge=T.nodes.new('ShaderNodeNewGeometry');z=T.nodes.new('ShaderNodeSeparateXYZ');T.links.new(ge.outputs['Position'],z.inputs[0]);fl=T.nodes.new('ShaderNodeMapRange');fl.inputs[1].default_value=kau;fl.inputs[2].default_value=-.2;T.links.new(z.outputs[2],fl.inputs[0]);q=T.nodes.new('ShaderNodeMath');q.operation='MULTIPLY';T.links.new(kaustik(T,ge.outputs['Position']),q.inputs[0]);T.links.new(fl.outputs[0],q.inputs[1]);q2=T.nodes.new('ShaderNodeMath');q2.operation='MULTIPLY';q2.inputs[1].default_value=1.9;T.links.new(q.outputs[0],q2.inputs[0]);b.inputs['Emission Color'].default_value=(1,.62,.30,1);T.links.new(q2.outputs[0],b.inputs['Emission Strength']);KAU.append(T)
    return M
BT=batu('batu',(.13,.125,.12),1,1.4);BT2=batu('batu2',(.075,.08,.085),1,2.6);BT3=batu('batu3',(.06,.065,.07),1);EM=mat('emas',(.86,.58,.28),.24,1,noise=.08);NY=mat('nyala',(1,.42,.12),.4,emi=3.2);KY=batu('kayu',(.10,.055,.03),1,0,2)
# ---------- air [7][9] ----------
AIR=mat('air',(.004,.014,.018),.035);T,b=simpul(AIR);b.inputs['IOR'].default_value=1.33;b.inputs['Specular IOR Level'].default_value=.9;ge=T.nodes.new('ShaderNodeNewGeometry');GE=[]
for s,h in((.55,.5),(2.6,.16)):n=T.nodes.new('ShaderNodeTexNoise');n.noise_dimensions='4D';n.inputs['Scale'].default_value=s;n.inputs['Detail'].default_value=3;T.links.new(ge.outputs['Position'],n.inputs['Vector']);n.name='OMB'+str(s);GE.append((n,h))
a=T.nodes.new('ShaderNodeMath');a.operation='MULTIPLY';a.inputs[1].default_value=.16;T.links.new(GE[1][0].outputs[0],a.inputs[0]);a2=T.nodes.new('ShaderNodeMath');a2.operation='MULTIPLY_ADD';a2.inputs[1].default_value=.5;T.links.new(GE[0][0].outputs[0],a2.inputs[0]);T.links.new(a.outputs[0],a2.inputs[2]);bp=T.nodes.new('ShaderNodeBump');bp.inputs['Distance'].default_value=.03;bp.inputs['Strength'].default_value=.10;T.links.new(a2.outputs[0],bp.inputs['Height']);T.links.new(bp.outputs[0],b.inputs['Normal'])
g=120;obj([(-g,-g,0),(g,-g,0),(g,g,0),(-g,g,0)],[(0,1,2,3)],AIR)
if not CY:
    lp=bpy.data.lightprobes.new('p','PLANE');lo=bpy.data.objects.new('p',lp);S.collection.objects.link(lo);lo.location=(0,16,.0);lo.scale=(24,34,1)     # cermin bidang untuk permukaan air
# ---------- panggung batu, lorong wastra, gunung ----------
random.seed(4)
def cakram(r,z0,z1,m,n=160):
    b_=.07;p=[(.001,z0),(r,z0),(r,z1-b_),(r-b_*.3,z1-b_*.3),(r-b_,z1),(.001,z1)];return lathe(p,m,None,n)
cakram(4.6,-.6,.16,BT2);cakram(3.5,-.2,.36,BT);torus(3.0,.018,NY,None,(0,0,.362),n=160);
for i in range(26):   # batu pijakan
    r=random.uniform(6,17);t=random.uniform(0,TAU);x,y=r*cos(t),r*sin(t)
    if abs(x)<3.4:continue
    o=ball((random.uniform(.3,1.1),random.uniform(.3,.9),random.uniform(.12,.34)),BT3,None,(x,y,-.03),.8);o.rotation_euler[2]=random.uniform(0,3)
ID='jawa bali sunda batak aceh papua betawi dayak minahasa bugis toraja melayu dani'.split();PJ=[]
for i,id in enumerate(ID):
    s=-1 if i%2==0 else 1;y=9+i*3.1;x=s*4.6;ti=ball((.20,.20,3.6),KY,None,(x+s*1.45,y,3.2),.55);torus(.23,.035,EM,None,(x+s*1.45,y,1.0));l=lathe([(.06,0),(.06,3.2)],EM);l.rotation_euler=(0,-s*pi/2,0);l.location=(x+s*1.5,y,6.35)
    n,m=14,34;v=[(-1.15+2.3*a/n,0,6.3-5.2*q/m) for q in range(m+1) for a in range(n+1)];f=[(q*(n+1)+a,q*(n+1)+a+1,(q+1)*(n+1)+a+1,(q+1)*(n+1)+a) for q in range(m) for a in range(n)];uv=[[(a_/n*2.3/1.5,-q_/m*5.2/1.5) for a_,q_ in((a,q),(a+1,q),(a+1,q+1),(a,q+1))] for q in range(m) for a in range(n)]
    M=K.kain(id);b=M.node_tree.nodes['Principled BSDF'];b.inputs['Subsurface Weight'].default_value=.25;b.inputs['Subsurface Radius'].default_value=(.5,.35,.2);M.use_backface_culling=False;o=obj(v,f,M,None,uv);o.location=(x,y,0);PJ.append((o,y+x,[tuple(p) for p in v]));torus(.0,.0,EM) if 0 else None
    ball((.10,.10,.12),NY,None,(x+s*1.45,y,6.98))
for k,(x,y,h,r) in enumerate([(-34,88,19,40),(26,96,25,46),(-4,110,14,60),(62,86,13,34),(-74,92,15,42)]):   # gunung di kejauhan
    P=[(r*(1-t)**1.7+.6,h*t-1) for t in[i/20 for i in range(21)]];o=lathe(P,mat(f'gn{k}',(.018,.045,.075),1),None,90);o.location=(x,y,0)
# kelopak terapung [6]
KP=mat('kelopak',(.95,.50,.16),.4,sss=.6,coat=.3);KP2=mat('kelopak2',(.98,.84,.62),.42,sss=.7,coat=.2);TR=[]
for M in(KP,KP2):M.node_tree.nodes['Principled BSDF'].inputs['Transmission Weight'].default_value=0
def teratai(x,y,s=1,nyala=1):
    e=empty((x,y,.02));e.scale=(s,)*3
    for ring,(n,l,wd,t) in enumerate([(9,.95,.24,1.18),(8,.80,.21,.78),(6,.58,.16,.40)]):
        for i in range(n):q=empty((0,0,.02+ring*.03),e);q.rotation_euler=(0,0,TAU*i/n+ring*.35);d=daun(l,wd,KP if ring%2==0 else KP2,q,.03);d.rotation_euler=(t,0,0)
    if nyala:ball((.10,.10,.10),NY,e,(0,0,.16));l=bpy.data.lights.new('t','POINT');l.energy=26*s;l.color=(1,.6,.28);l.shadow_soft_size=.15;l.volume_factor=.5;o=bpy.data.objects.new('t',l);S.collection.objects.link(o);o.parent=e;o.location=(0,0,.45)
    TR.append((e,x,y));return e
for p in((-1.4,-9.6,1.15),(2.3,-7.6,.8),(-4.2,-6.4,.7),(5.4,-4.6,.9),(-6.2,1.5,.8),(6.6,3.2,.7),(-2.2,6.6,.75),(2.0,13,.7),(-1.7,20,.8),(1.6,28,.7),(-1.8,37,.8)):teratai(*p)
# ---------- kabut [10] ----------
def kabut(sz,loc,d,n):
    x,y,z=sz;v=[(i*x,j*y,k*z) for i in(-1,1) for j in(-1,1) for k in(-1,1)];o=obj(v,[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)],None or mat('k'+n,(1,1,1)));o.location=loc;M=o.data.materials[0];T=M.node_tree;T.nodes.remove(T.nodes['Principled BSDF']);v=T.nodes.new('ShaderNodeVolumePrincipled');v.inputs['Color'].default_value=(.62,.82,1,1);v.inputs['Anisotropy'].default_value=.35;T.links.new(v.outputs[0],T.nodes['Material Output'].inputs['Volume'])
    ge=T.nodes.new('ShaderNodeNewGeometry');sp=T.nodes.new('ShaderNodeSeparateXYZ');T.links.new(ge.outputs['Position'],sp.inputs[0]);h=T.nodes.new('ShaderNodeMapRange');h.inputs[1].default_value=0;h.inputs[2].default_value=9;h.inputs[3].default_value=1;h.inputs[4].default_value=.05;T.links.new(sp.outputs[2],h.inputs[0]);n1=T.nodes.new('ShaderNodeTexNoise');n1.noise_dimensions='4D';n1.name='KBT';n1.inputs['Scale'].default_value=.22;n1.inputs['Detail'].default_value=3;T.links.new(ge.outputs['Position'],n1.inputs['Vector']);r=T.nodes.new('ShaderNodeMapRange');r.inputs[1].default_value=.35;r.inputs[2].default_value=.72;r.inputs[3].default_value=.35;r.inputs[4].default_value=1.5;T.links.new(n1.outputs[0],r.inputs[0]);a=T.nodes.new('ShaderNodeMath');a.operation='MULTIPLY';T.links.new(h.outputs[0],a.inputs[0]);T.links.new(r.outputs[0],a.inputs[1]);c=T.nodes.new('ShaderNodeMath');c.operation='MULTIPLY';c.inputs[1].default_value=d;T.links.new(a.outputs[0],c.inputs[0]);T.links.new(c.outputs[0],v.inputs['Density']);return T
KB=kabut((60,75,8),(0,45,7.95),.0065,'1')
# ---------- jam ----------
with bpy.data.libraries.load(R+'/assets-src/film/jam.blend') as (src,dst):dst.objects=src.objects
JAM=None;G={}
for o in dst.objects:
    S.collection.objects.link(o)
    if o.name.startswith('watch'):JAM=o
    if o.name.startswith('g_'):G[o.name[2:]]=o
JR=empty();JAM.parent=JR;JP=lambda x,y,z:Vector((x,-z,y))
for o in dst.objects:
    if o.type=='MESH' and o.name.startswith('display'):o.data.materials[0].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=2.2
    if o.type=='MESH' and o.name.startswith('led') and o.data.materials[0].name.startswith('led'):o.data.materials[0].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=9
def bongkar(k):
    for g,d in dict(glass=2.6,case=1.2,board=.1,battery=-1.0,sensor=-2.1,straps=-1.0).items():G[g].location=JP(0,0,d*k)
# denyut: cincin cahaya yang merambat di air
CN=[torus(1,.012,mat(f'cn{i}',(1,.62,.28),.4,emi=5),n=200,k=8) for i in range(3)];CNM=[c.data.materials[0] for c in CN]
# ---------- Tara ----------
TA=K.Tara('jawa',K.WARNA['jawa']);TA.MT.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=3.2;TA.akar.location=(0,0,.36)
# ---------- kamera ----------
cd=bpy.data.cameras.new('c');CAM=bpy.data.objects.new('c',cd);S.collection.objects.link(CAM);S.camera=CAM;cd.dof.use_dof=True
def lihat(p,t,lens,f,fs=2.0,g=0):CAM.location=p;q=(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_euler();CAM.rotation_euler=q;cd.lens=lens;cd.dof.focus_distance=max(.3,(Vector(f)-Vector(p)).length);cd.dof.aperture_fstop=fs
POT=[0,6,12.5,18.5,26.5,33,40]        # batas adegan (detik)
UCAP=eval(open(R+'/assets-src/film/ucap.txt').read()) if os.path.exists(R+'/assets-src/film/ucap.txt') else []     # amplop mulut Tara per frame
def pose(fr):
    t=fr/FPS;a=max(i for i in range(6) if POT[i]<=t);u=(t-POT[a])/(POT[a+1]-POT[a])
    for T in KAU:
        for k in(1,-1):T.nodes[f'KAU{k}'].inputs['W'].default_value=t*.42*k
    for n,h in GE:n.inputs['W'].default_value=t*h
    KB.nodes['KBT'].inputs['W'].default_value=t*.10
    for e,x,y in TR:e.location=(x+.05*sin(t*.5+x),y+.05*cos(t*.43+y),.02+.02*sin(t*1.1+x));e.rotation_euler=(.03*sin(t+x),.03*cos(t*.9+y),t*.05+x)
    for o,ph,v0 in PJ:
        if a in(0,1,2) and o.location.y>20:continue
        me=o.data
        for i,(x,_,z) in enumerate(v0):d=(6.3-z)/5.2;me.vertices[i].co=(x+.05*d*sin(t*.9+ph),d*(.30*sin(t*1.5+ph+z*.9+x*.5)+.12*sin(t*2.7+ph*2+x*1.6)),z)
        me.update()
    ja=a in(1,2,5);JR.hide_render=not ja;ta=a in(3,4,5)
    for o in JAM.children_recursive:o.hide_render=not ja
    for o in TA.akar.children_recursive:o.hide_render=not ta
    for i,c in enumerate(CN):
        p=((t*.42+i/3)%1);c.scale=(4.6+p*7,4.6+p*7,1);c.location=(0,0,.012);CNM[i].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=5*(1-p)**2;c.hide_render=a not in(0,2,5)
    bongkar(0);s=u*u*(3-2*u);KEY.data.energy=520;RIM.data.energy=480;KEY.location=(-5,-8,7)
    if a==0:lihat(vmix((-3.4,-15.5,.55),(-.6,-12.6,1.05),s),vmix((-1.2,-6,1.0),(0,0,2.1),s),mix(40,34,s),(-1.4,-9.6,.3),1.6)
    if a==1:
        JR.scale=(.52,)*3;z=mix(-2.6,2.65,ss(0,.55,u));JR.location=(0,-.2,z+.04*sin(t*1.7));JR.rotation_euler=(0,0,mix(-1.15,.42,ss(0,1,u)))
        KEY.data.energy=720;lihat(vmix((1.9,-7.6,1.15),(-1.7,-6.0,2.7),s),vmix((0,0,1.35),(0,0,2.45),ss(0,.6,u)),mix(35,41,s),(0,-1,max(1.2,z)),2.4)
    if a==2:
        k=ss(.08,.42,u)*(1-ss(.84,1,u));bongkar(k);JR.scale=(.46,)*3;JR.location=(0,0,2.75+.04*sin(t*1.7));JR.rotation_euler=(.12,0,mix(.62,1.02,u))
        KEY.data.energy=720;lihat(vmix((-3.0,-7.8,3.0),(-1.2,-8.6,2.5),s),(.1,0,2.6),37,(0,-.6,2.6),4.5)
    if a==3:
        mu=UCAP[fr] if fr<len(UCAP) else 0;tl=t-POT[3];sal=1-ss(1.7,2.3,tl)
        TA.pose('salam' if tl<1.9 else 'bicara',(tl/2.6)%1 if tl<2 else ((tl-2)/3.2)%1,mu,kedip=max(0,1-abs((tl%2.9)-2.4)/.10));TA.akar.rotation_euler=(0,0,-.12)
        lihat(vmix((-2.5,-10.8,2.0),(-1.0,-7.5,3.1),s),vmix((.35,0,2.75),(.75,0,3.45),s),mix(40,42,s),(0,-1,3.2),2.2)
    if a==4:
        TA.pose('diam',(u*2)%1);TA.akar.rotation_euler=(0,0,pi);lihat(vmix((-1.5,50,1.5),(.55,13.5,2.9),mix(u,s,.5)),vmix((.4,30,3.1),(0,0,2.6),s),mix(26,32,s),vmix((0,40,3),(0,1,2.8),s),4)
        KEY.location=(3,9,7);KEY.data.energy=500
        for o,l,g_ in(() if CY else zip(SR,((-9,-6,15),(10,0,17),(1,-14,14)),((1,16,0),(-1.5,24,0),(0,7,0)))):o.location=l;o.rotation_euler=(Vector(g_)-Vector(l)).to_track_quat('-Z','Y').to_euler();o.data.energy=16000
    elif not CY:
        for o,(l,g_,e_) in zip(SR,SR0):o.location=l;o.rotation_euler=(Vector(g_)-Vector(l)).to_track_quat('-Z','Y').to_euler();o.data.energy=e_
    if a==5:
        TA.pose('salam' if u<.42 else 'diam',(u*7/2.6)%1,UCAP[fr] if fr<len(UCAP) else 0);TA.akar.location=(-1.25,0,.36);TA.akar.rotation_euler=(0,0,.10);JR.scale=(.50,)*3;JR.location=(1.95,.1,2.75+.05*sin(t*1.5));JR.rotation_euler=(0,0,-.38+.10*sin(t*.8))
        lihat(vmix((.35,-9.2,2.2),(.35,-14.6,2.6),s),vmix((.35,0,2.9),(.35,0,4.25),s),40,(0,-1,2.8),3)
    else:TA.akar.location=(0,0,.36)
if CY:
    for o in list(bpy.data.objects):
        if o.type=='MESH' and o.data.materials and o.data.materials[0] and o.data.materials[0].name.startswith('k1'):bpy.data.objects.remove(o)
    for x in SR:bpy.data.objects.remove(x)
else:
    HT=mat('hitam',(0,0,0),1);nt=HT.node_tree;nt.nodes.remove(nt.nodes['Principled BSDF']);em=nt.nodes.new('ShaderNodeEmission');em.inputs[1].default_value=0;nt.links.new(em.outputs[0],nt.nodes['Material Output'].inputs[0]);bg.inputs[1].default_value=0
    for m in bpy.data.meshes:
        for i,x in enumerate(m.materials):
            if not(x and x.name.startswith('k1')):m.materials[i]=HT
    for o in bpy.data.objects:
        for sl in o.material_slots:
            if sl.material and not sl.material.name.startswith('k1'):sl.material=HT
    E.taa_render_samples=32;E.use_raytracing=False;E.use_fast_gi=False;S.render.resolution_percentage=100 if UJI else 50
# ---------- bloom [11] ----------
try:
    ng=bpy.data.node_groups.new('komp','CompositorNodeTree');S.compositing_node_group=ng;ng.interface.new_socket('Image',in_out='OUTPUT',socket_type='NodeSocketColor');rl=ng.nodes.new('CompositorNodeRLayers');gl=ng.nodes.new('CompositorNodeGlare');out=ng.nodes.new('NodeGroupOutput')
    gl.inputs['Type'].default_value='Bloom';gl.inputs['Threshold'].default_value=1.1;gl.inputs['Strength'].default_value=.55;gl.inputs['Size'].default_value=.55;ng.links.new(rl.outputs['Image'],gl.inputs['Image']);ng.links.new(gl.outputs['Image'],out.inputs[0])
except Exception as x:print('GALAT bloom',repr(x))
if 'titik' in sys.argv:     # posisi layar tiap komponen untuk label adegan jam terbuka
    import json;from bpy_extras.object_utils import world_to_camera_view as wc;J={}
    for f in range(300,444):
        pose(f);bpy.context.view_layer.update();J[f]={}
        for k in('glass','case','board','battery','sensor'):
            P=[wc(S,CAM,o.matrix_world@Vector(c)) for o in [G[k],*G[k].children_recursive] if o.type=='MESH' for c in o.bound_box];x=[q.x for q in P];y=[1-q.y for q in P];J[f][k]=[round(v,4) for v in(min(x),max(x),min(y),max(y))]
    json.dump(J,open(R+'/assets-src/film/titik.json','w'));sys.exit()
D=R+'/assets-src/film/'+('uji' if UJI else os.environ.get('KE','final'))+('' if CY else 'k');os.makedirs(D,exist_ok=True)
fr=A[:2] and range(A[0],A[1],A[2] if len(A)>2 else 1) or ([24,130,190,260,340,380,480,600,690,770,840,930] if UJI else range(960))
for f in fr:
    p=f'{D}/{f:04d}.png'
    if os.path.exists(p) and not UJI:continue
    t0=time.time();pose(f)
    if not CY:
        for o in bpy.data.objects:
            for sl in o.material_slots:
                if sl.material and not sl.material.name.startswith('k1'):sl.material=HT
    t1=time.time();S.render.filepath=p;bpy.ops.render.render(write_still=True);print(f'probe {f} pose {t1-t0:.1f} render {time.time()-t1:.1f}',flush=True)
print('SELESAI')
