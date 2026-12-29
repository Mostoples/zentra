# blender -b --factory-startup -P tools/watch.py -- [glb] [hero front exploded back side]
import bpy,math,sys,json,os
from mathutils import Vector
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));ET=os.environ.get('ETNO','jawa');args=sys.argv[sys.argv.index('--')+1:]
bpy.ops.wm.read_factory_settings(use_empty=True)
S=bpy.context.scene;col=S.collection
def P(x,y,z):return(x,-z,y)      # koordinat jam: x kanan, y atas, z ke arah muka
def mat(n,c,r=.3,m=0,coat=0,em=None,es=0):
    M=bpy.data.materials.new(n);M.use_nodes=True;b=M.node_tree.nodes['Principled BSDF'];i=b.inputs
    i['Base Color'].default_value=(*c,1);i['Roughness'].default_value=r;i['Metallic'].default_value=m;i['Coat Weight'].default_value=coat
    if em:i['Emission Color'].default_value=(*em,1);i['Emission Strength'].default_value=es
    return M
CER=mat('ceramic',(.70,.71,.71),.30,.9,.15);POL=mat('polish',(.78,.79,.79),.12,1);GOLD=mat('champagne',(.80,.62,.42),.24,1);GLASS=mat('glass',(.004,.008,.011),.04,0,1)
STRAP=mat('strap',(.70,.70,.68),.62);WHITE=mat('label',(.86,.87,.87),.3);PCB=mat('pcb',(.05,.16,.18),.4);CHIP=mat('chip',(.03,.035,.04),.3);BAT=mat('battery',(.62,.65,.67),.3,.9)
LED=mat('led',(.05,.6,.35),.3,0,0,(.05,.85,.4),.9);DARK=mat('sensor',(.012,.02,.025),.08,0,1);DISP=mat('display',(0,0,0),.25)
DI=.37   # jarak tepi layar dari tepi badan jam
nt=DISP.node_tree;b=nt.nodes['Principled BSDF'];im=nt.nodes.new('ShaderNodeTexImage');im.image=bpy.data.images.load(f'{R}/assets-src/face/{ET}.png')
LK=nt.links.new(im.outputs[0],b.inputs['Emission Color']);b.inputs['Emission Strength'].default_value=1.05;b.inputs['Specular IOR Level'].default_value=.25
def mesh(name,v,f,m,uv=None,smooth=True):
    me=bpy.data.meshes.new(name);me.from_pydata([P(*p) for p in v],[],f);me.materials.append(m)
    if uv:
        l=me.uv_layers.new()
        for poly in me.polygons:
            for li,vi in zip(poly.loop_indices,poly.vertices):l.data[li].uv=uv[vi]
    o=bpy.data.objects.new(name,me);col.objects.link(o)
    bm=__import__('bmesh').new();bm.from_mesh(me);__import__('bmesh').ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(me);bm.free()
    if smooth:
        for p in me.polygons:p.use_smooth=True
        mod=o.modifiers.new('e','EDGE_SPLIT');mod.split_angle=math.radians(42)
    return o
N=72
def ring(a,b,z,n=4.4):
    o=[]
    for i in range(N):
        t=2*math.pi*(i+.5)/N;c,s=math.cos(t),math.sin(t);o.append((a*math.copysign(abs(c)**(2/n),c),b*math.copysign(abs(s)**(2/n),s),z))
    return o
def loft(name,prof,m,A,B,n=4.4,uv=False):   # prof: (inset,z)
    v=[];f=[]
    for ins,z in prof:v+=ring(A-ins,B-ins,z,n)
    K=len(prof)
    for k in range(K-1):
        for i in range(N):j=(i+1)%N;f.append((k*N+i,k*N+j,(k+1)*N+j,(k+1)*N+i))
    f+= [tuple(range(N))[::-1],tuple(range((K-1)*N,K*N))]
    return mesh(name,v,f,m,[((x/(A-DI)+1)/2,(y/(B-DI)+1)/2) for x,y,z in v] if uv else None)
def cyl(name,x,y,z0,z1,r,m,n=32,bev=.03):
    prof=[(bev,z0),(0,z0+bev),(0,z1-bev),(bev,z1)];v=[];f=[]
    for ins,z in prof:v+=[(x+(r-ins)*math.cos(2*math.pi*i/n),y+(r-ins)*math.sin(2*math.pi*i/n),z) for i in range(n)]
    for k in range(3):
        for i in range(n):j=(i+1)%n;f.append((k*n+i,k*n+j,(k+1)*n+j,(k+1)*n+i))
    f+=[tuple(range(n)),tuple(range(3*n,4*n))];return mesh(name,v,f,m)
def box(name,x,y,z,w,h,d,m):
    v=[(x+i*w/2,y+j*h/2,z+k*d/2) for i in(-1,1) for j in(-1,1) for k in(-1,1)]
    o=mesh(name,v,[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)],m,smooth=False);bm=o.modifiers.new('b','BEVEL');bm.width=min(w,h,d)*.2;bm.segments=2;return o
def rnd(r,z0,z1,k=6,r2=None):
    r2=r2 or r;o=[(r-r*math.sin(math.pi/2*i/k),z0+r-r*math.cos(math.pi/2*i/k)) for i in range(k+1)]
    return o+[(r2-r2*math.cos(math.pi/2*i/k),z1-r2+r2*math.sin(math.pi/2*i/k)) for i in range(k+1)]
G={}
A,B=2.1,2.48
G['case']=[loft('case',rnd(.42,-.5,.40,7,.34),CER,A,B)]
G['glass']=[loft('bezel',[(.17,.36),(.17,.43),(.19,.452),(.25,.462),(.262,.45),(.262,.36)],POL,A,B),
            loft('glass',[(.265,.36),(.265,.455),(.285,.49),(.33,.512),(.37,.52)],GLASS,A,B),
            loft('display',[(DI,.5205),(DI,.521)],DISP,A,B,uv=True)]
# mahkota + tombol
def xcyl(name,x0,x1,y,z,r,m,n=40,bev=.04,knurl=0):
    prof=[(0,x0),(0,x1-bev),(bev,x1)];v=[];f=[]
    for ins,x in prof:v+=[(x,y+(r-ins-(knurl if i%2 else 0))*math.cos(2*math.pi*i/n),z+(r-ins-(knurl if i%2 else 0))*math.sin(2*math.pi*i/n)) for i in range(n)]
    for k in range(2):
        for i in range(n):j=(i+1)%n;f.append((k*n+i,k*n+j,(k+1)*n+j,(k+1)*n+i))
    f.append(tuple(range(2*n,3*n)));return mesh(name,v,f,m)
G['case']+=[xcyl('crown',2.0,2.32,.85,-.03,.34,GOLD,56,.04,.018),xcyl('gong',2.3,2.36,.85,-.03,.27,GOLD,56,.03),xcyl('pencu',2.34,2.47,.85,-.03,.125,GOLD,40,.075),box('button',2.1,-.75,-.03,.1,.95,.24,CER)]
G['board']=[loft('pcb',[(0,-.04),(0,.04)],PCB,1.62,1.98)]+[box('chip%d'%i,*a) for i,a in enumerate([(-.45,.6,.11,1.1,1.1,.14,CHIP),(.85,.9,.09,.6,.6,.1,BAT),(.8,.1,.09,.5,.7,.1,CHIP),(-.9,-.7,.09,.4,.4,.1,GOLD),(-.2,-1.0,.09,.6,.4,.1,CHIP),(.75,-1.1,.09,.7,.5,.1,BAT)])]
G['battery']=[loft('battery',rnd(.09,-.16,.16,3),BAT,1.4,1.7),loft('batlabel',[(0,.16),(0,.163)],WHITE,1.1,1.35)]
G['sensor']=[loft('back',[(.25,-.50),(.27,-.55),(.4,-.58),(.7,-.585)],CER,A,B),cyl('ringm',0,0,-.63,-.56,1.32,GOLD,64),cyl('lens',0,0,-.665,-.6,1.24,DARK,64,.05)]
for i in range(4):
    a=math.pi/4+i*math.pi/2;G['sensor'].append(cyl('led%d'%i,.62*math.cos(a),.62*math.sin(a),-.672,-.65,.15,LED,24,.005))
    a+=math.pi/4;G['sensor'].append(cyl('pd%d'%i,.68*math.cos(a),.68*math.sin(a),-.672,-.65,.2,CHIP,24,.005))
G['sensor'].append(cyl('ledc',0,0,-.672,-.65,.22,CHIP,24,.005))
# tali mengelilingi pergelangan
def path(p):
    s,c=math.sin(p),math.cos(p);q=2/2.8;return 2.86*math.copysign(abs(s)**q,s),-2.35+2.75*math.copysign(abs(c)**q,c)
def strap(name,sgn):
    M=64;p0,p1=.86,math.pi+(.0 if sgn>0 else -.0);pts=[path(p0+(p1-p0)*i/M) for i in range(M+1)];sec=[(-1,-.35),(-.96,-1),(.96,-1),(1,-.35),(1,.35),(.96,1),(.6,1.06),(.2,1.08),(-.2,1.08),(-.6,1.06),(-.96,1),(-1,.35)]
    v=[];uv=[];f=[];L=0
    for i,(y,z) in enumerate(pts):
        a=pts[max(i-1,0)];b=pts[min(i+1,M)];ty,tz=b[0]-a[0],b[1]-a[1];l=math.hypot(ty,tz);ny,nz=-tz/l,ty/l
        if i:L+=math.hypot(y-pts[i-1][0],z-pts[i-1][1])
        w=1.42-.42*min(1,i/M*1.6);th=.15
        for sx,st in sec:v.append((sx*w,sgn*(y+ny*st*th),z+nz*st*th));uv.append((sx*w/1.0,L/1.0))
    k=len(sec)
    for i in range(M):
        for j in range(k):jj=(j+1)%k;f.append((i*k+j,i*k+jj,(i+1)*k+jj,(i+1)*k+j))
    f+=[tuple(range(k)),tuple(range(M*k,M*k+k))];return mesh(name,v,f,STRAP,uv)
G['straps']=[strap('strapTop',1),strap('strapBot',-1),box('clasp',0,0,-5.1,1.9,.75,.42,GOLD)]+[box(f'undak{s_}{i}',0,s_*(2.36+i*.1),-.06-i*.13,w_,.2,.34,m_) for s_ in(1,-1) for i,(w_,m_) in enumerate([(2.95,CER),(2.7,CER)])]
roots={}
for g,os_ in G.items():
    e=bpy.data.objects.new('g_'+g,None);col.objects.link(e);roots[g]=e
    for o in os_:o.parent=e
W=bpy.data.objects.new('watch',None);col.objects.link(W)
for e in roots.values():e.parent=W
if 'glb' in args:
    nt.links.remove(LK)
    bpy.ops.export_scene.gltf(filepath=R+'/public/assets/watch.glb',export_format='GLB',export_apply=True,export_yup=True,export_texcoords=True,export_image_format='NONE')
    nt.links.new(im.outputs[0],b.inputs['Emission Color'])
# render
S.render.engine='CYCLES';pr=bpy.context.preferences.addons['cycles'].preferences;pr.compute_device_type='OPTIX';pr.get_devices()
for d in pr.devices:d.use=True
S.cycles.device='GPU';S.cycles.samples=160;S.cycles.use_denoising=True;S.render.film_transparent=True;S.view_settings.view_transform='Standard';S.view_settings.exposure=.12
w=bpy.data.worlds.new('w');S.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.78,.86,.9,1);w.node_tree.nodes['Background'].inputs[1].default_value=.42
def area(loc,sz,e,c):
    l=bpy.data.lights.new('a','AREA');l.size=sz;l.energy=e;l.color=c;o=bpy.data.objects.new('a',l);o.location=P(*loc);col.objects.link(o);o.rotation_euler=(Vector((0,0,0))-o.location).to_track_quat('-Z','Y').to_euler()
area((-9,7,9),6,900,(1,.86,.68));area((9,8,2),7,650,(.8,.93,1));area((0,-9,5),6,160,(1,1,1));area((0,3,-11),7,500,(.9,.95,1))
cd=bpy.data.cameras.new('c');cam=bpy.data.objects.new('c',cd);col.objects.link(cam);S.camera=cam;cd.lens=85
def shot(n,pos,tgt,w_,h_,rot=(0,0,0)):
    cam.location=P(*pos);cam.rotation_euler=(Vector(P(*tgt))-cam.location).to_track_quat('-Z','Y').to_euler()
    S.render.resolution_x,S.render.resolution_y=w_,h_;S.render.filepath=f'{R}/assets-src/render/{n}{'-'+ET if ET!='jawa' else ''}.png';bpy.ops.render.render(write_still=True)
q=float(os.environ.get('Q','1'));z=lambda v:int(v*q)
def explode(k):
    for g,d in dict(glass=4.3,case=2.2,board=.2,battery=-1.5,sensor=-3.0,straps=-1.2).items():roots[g].location=P(0,0,d*k)
if 'hero' in args:shot('hero',(-8.5,4.2,17),(0,-.1,-1.6),z(2800),z(3200))
if 'front' in args:shot('front',(0,0,21),(0,0,-1.6),z(1800),z(2400))
if 'side' in args:shot('side',(13,3.0,13),(0,-.1,-2.2),z(2400),z(2400))
if 'back' in args:
    for o in G['straps']:o.hide_render=True
    shot('back',(-5,2.5,-13),(0,0,-.2),z(2000),z(2000))
    for o in G['straps']:o.hide_render=False
if 'exploded' in args:
    for o in G['straps']:o.hide_render=True
    explode(1);cd.lens=70;shot('exploded',(15.5,6,13.5),(0,0,.6),z(3200),z(2400))
    from bpy_extras.object_utils import world_to_camera_view as wv
    json.dump({g:list(wv(S,cam,e.matrix_world.translation))[:2] for g,e in roots.items()},open(R+'/assets-src/render/exploded.json','w'))

# putaran jam utk aplikasi: layar hitam, sudut layar per frame disimpan supaya UI langsung bisa ditempel
if 'turn' in args:
    from bpy_extras.object_utils import world_to_camera_view as wv
    [nt.links.remove(l) for l in list(nt.links) if l.to_socket==b.inputs["Emission Color"]];b.inputs['Emission Color'].default_value=(0,0,0,1);b.inputs['Base Color'].default_value=(.002,.003,.004,1);b.inputs['Roughness'].default_value=.12
    os.makedirs(R+'/assets-src/anim/turn',exist_ok=True);C=[];S.cycles.samples=72;cd.lens=124;F_=49;piv=Vector(P(0,0,-1.2))
    for f in range(F_):
        u=f/(F_-1)*2-1;a=math.radians(42)*math.copysign(abs(u)**1.6,u);W.rotation_euler=(0,0,a);W.location=piv-__import__('mathutils').Matrix.Rotation(a,3,'Z')@piv
        for n_,w_,h_ in ([('f%03d'%f,520,520)]+([('mid',1120,1120)] if f==F_//2 else [])):
            cam.location=P(0,.8,24);cam.rotation_euler=(Vector(P(0,0,-1.2))-cam.location).to_track_quat('-Z','Y').to_euler();S.render.resolution_x,S.render.resolution_y=w_,h_;S.render.filepath=f'{R}/assets-src/anim/turn/{n_}.png';bpy.ops.render.render(write_still=True)
        bpy.context.view_layer.update();C.append([round(c,5) for x,y in((-1,1),(1,1),(1,-1),(-1,-1)) for q_ in [wv(S,cam,W.matrix_world@Vector(P(x*(A-DI),y*(B-DI),.521)))] for c in(q_.x,1-q_.y)])
    json.dump(C,open(R+'/assets-src/anim/turn.json','w'))
