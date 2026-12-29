"""Café Gulmohar in 3D. Every dish, drink and the opening film are modelled here in Python.

    pip install bpy
    python render/cafe.py film .72 14            # the wide opening film, 84 frames
    python render/cafe.py film_0_84_tall .68 12  # the upright cut for phones
    python render/cafe.py item_croissant 1 28    # one menu item, 36 frames in a circle

Arguments: what to render, size (1 is full), samples per pixel. Frames land in render/out.
"""
import bpy,sys,math,random,time,os
from mathutils import Vector as V
OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'out');os.makedirs(OUT,exist_ok=True)
name=sys.argv[1];scale=float(sys.argv[2]) if len(sys.argv)>2 else .4;spp=int(sys.argv[3]) if len(sys.argv)>3 else 32
random.seed(4);R=random.random
def hexc(h):
    h=h.lstrip('#');c=[int(h[i:i+2],16)/255 for i in(0,2,4)];return tuple([(x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4) for x in c]+[1])
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene;s.render.engine='CYCLES';c=s.cycles;c.device='CPU';c.samples=spp;c.use_adaptive_sampling=True;c.adaptive_threshold=.03;c.use_denoising=True;c.denoiser='OPENIMAGEDENOISE';c.max_bounces=8;c.transparent_max_bounces=12;c.caustics_reflective=False;c.caustics_refractive=False;c.sample_clamp_indirect=6
    s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast';s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=90;w=bpy.data.worlds.new('w');s.world=w;w.use_nodes=True;return s
def world(c,k=1):
    b=bpy.context.scene.world.node_tree.nodes['Background'];b.inputs[0].default_value=hexc(c);b.inputs[1].default_value=k
def mat(c,r=.5,m=0,**k):
    q=bpy.data.materials.new('m');q.use_nodes=True;n=q.node_tree;p=n.nodes['Principled BSDF'];I=p.inputs;I['Base Color'].default_value=hexc(c);I['Roughness'].default_value=r;I['Metallic'].default_value=m
    for a,b in dict(trans='Transmission Weight',coat='Coat Weight',sheen='Sheen Weight',ior='IOR',sss='Subsurface Weight',alpha='Alpha').items():
        if a in k:I[b].default_value=k[a]
    if 'em' in k:I['Emission Color'].default_value=hexc(k['em'][0]);I['Emission Strength'].default_value=k['em'][1]
    if 'bump' in k or 'mot' in k:
        t=n.nodes.new('ShaderNodeTexCoord');z=n.nodes.new('ShaderNodeTexNoise');z.inputs['Scale'].default_value=k.get('bs',8);z.inputs['Detail'].default_value=8;mp=n.nodes.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=k.get('st',(1,1,1));n.links.new(t.outputs['Object'],mp.inputs[0]);n.links.new(mp.outputs[0],z.inputs['Vector'])
        if 'bump' in k:
            b=n.nodes.new('ShaderNodeBump');b.inputs['Strength'].default_value=k['bump'];b.inputs['Distance'].default_value=k.get('bd',.05);n.links.new(z.outputs[0],b.inputs['Height']);n.links.new(b.outputs[0],I['Normal'])
        if 'mot' in k:
            cr=n.nodes.new('ShaderNodeValToRGB');cr.color_ramp.elements[0].position=.32;cr.color_ramp.elements[1].position=.7;cr.color_ramp.elements[0].color=hexc(c);cr.color_ramp.elements[1].color=hexc(k['mot']);n.links.new(z.outputs[0],cr.inputs[0]);n.links.new(cr.outputs[0],I['Base Color'])
    return q
def obj(me,m,loc=(0,0,0),rot=(0,0,0),smooth=False,bev=0):
    o=bpy.data.objects.new('o',me);bpy.context.collection.objects.link(o);o.location=loc;o.rotation_euler=rot
    if m:me.materials.append(m)
    if bev:b=o.modifiers.new('b','BEVEL');b.width=bev;b.segments=4;b.limit_method='ANGLE'
    if smooth or bev:
        for p in me.polygons:p.use_smooth=True
    return o
def box(w,d,h,m,loc=(0,0,0),rot=(0,0,0),bev=.02):
    a,b,c=w/2,d/2,h/2;v=[(x,y,z) for z in(-c,c) for x,y in((-a,-b),(a,-b),(a,b),(-a,b))];f=[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)];me=bpy.data.meshes.new('b');me.from_pydata(v,[],f);return obj(me,m,loc,rot,False,bev)
def lathe(P,m,loc=(0,0,0),rot=(0,0,0),n=96,sub=0,sc=(1,1,1)):
    v=[];f=[]
    for r,z in P:
        for i in range(n):a=i*2*math.pi/n;v.append((r*math.cos(a),r*math.sin(a),z))
    for j in range(len(P)-1):
        for i in range(n):f.append((j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i))
    me=bpy.data.meshes.new('l');me.from_pydata(v,[],f);me.validate();o=obj(me,m,loc,rot,True);o.scale=sc
    s=o.modifiers.new('e','EDGE_SPLIT');s.split_angle=math.radians(38)
    return o
def rnd(P,r=.03,k=4): # round the corners of a profile
    out=[P[0]]
    for a,b,c in zip(P,P[1:],P[2:]):
        A,B,C=V(a),V(b),V(c);d1=min(r,(A-B).length*.45);d2=min(r,(C-B).length*.45)
        if d1<1e-5 or d2<1e-5:out.append(b);continue
        p=B+(A-B).normalized()*d1;q=B+(C-B).normalized()*d2
        for i in range(k+1):t=i/k;w=p*(1-t)**2+B*2*t*(1-t)+q*t*t;out.append((w.x,w.y))
    return out+[P[-1]]
def cyl(r,h,m,loc=(0,0,0),rot=(0,0,0),bev=.02,n=96):return lathe(rnd([(0,-h/2),(r,-h/2),(r,h/2),(0,h/2)],bev),m,loc,rot,n)
def ball(r,m,loc,sc=(1,1,1)):
    P=[(max(1e-4,r*math.sin(i*math.pi/32)),-r*math.cos(i*math.pi/32)) for i in range(33)];return lathe(P,m,loc,sc=sc)
def tube(P,r,m,cyc=False):
    c=bpy.data.curves.new('c','CURVE');c.dimensions='3D';c.bevel_depth=r;c.bevel_resolution=6;c.use_fill_caps=True;s=c.splines.new('NURBS');s.points.add(len(P)-1);s.use_endpoint_u=True;s.order_u=min(4,len(P));s.use_cyclic_u=cyc
    for p,q in zip(s.points,P):p.co=(*q,1)
    o=bpy.data.objects.new('t',c);bpy.context.collection.objects.link(o);c.materials.append(m);return o
def area(loc,to,size,power,c='#ffffff',sy=None):
    l=bpy.data.lights.new('a','AREA');l.energy=power;l.color=hexc(c)[:3];l.size=size
    if sy:l.shape='RECTANGLE';l.size_y=sy
    o=bpy.data.objects.new('a',l);bpy.context.collection.objects.link(o);o.location=loc;o.rotation_euler=(V(to)-V(loc)).to_track_quat('-Z','Y').to_euler();return o
def sun(loc,to,power,c='#fff0dc',ang=.6):
    l=bpy.data.lights.new('s','SUN');l.energy=power;l.color=hexc(c)[:3];l.angle=math.radians(ang);o=bpy.data.objects.new('s',l);bpy.context.collection.objects.link(o);o.location=loc;o.rotation_euler=(V(to)-V(loc)).to_track_quat('-Z','Y').to_euler();return o
def cam(loc,to,lens=50,f=None,foc=None,up='Y'):
    c=bpy.data.cameras.new('c');c.lens=lens;o=bpy.data.objects.new('c',c);bpy.context.collection.objects.link(o);o.location=loc;o.rotation_euler=(V(to)-V(loc)).to_track_quat('-Z',up).to_euler();bpy.context.scene.camera=o
    if f:c.dof.use_dof=True;c.dof.aperture_fstop=f;c.dof.focus_distance=(V(foc or to)-V(loc)).length
    return o
def leaf(L,w,m,loc,rot,bend=.3):
    n=14;v=[];f=[]
    for i in range(n+1):
        t=i/n;a=w*math.sin(math.pi*t**.75)*(1-t*.15);z=-bend*L*t*t
        for s in(-1,0,1):v.append((t*L,s*a,z+abs(s)*a*.35))
    for i in range(n):
        for k in(0,1):f.append((i*3+k,i*3+k+1,i*3+k+4,i*3+k+3))
    me=bpy.data.meshes.new('f');me.from_pydata(v,[],f);return obj(me,m,loc,rot,True)
def palm(o,d,L,m,n=26,side=None): # a frond between the sun and the scene, for its shadow
    o,d=V(o),V(d).normalized();s=(side or d.cross(V((0,0,1)))).normalized()
    for i in range(n):
        t=i/n;p=o+d*L*t+V((0,0,-.25*L*t*t));l=L*.42*math.sin(math.pi*(.12+t*.86))
        for k in(-1,1):
            q=(d*.75+s*k).normalized();u=q.to_track_quat('X','Z').to_euler();leaf(l,.045*L*.5,m,p,u,.25)
def plant(loc,s,m,pot,n=18,lw=.22):
    x,y,z=loc;lathe(rnd([(0,0),(.3*s,0),(.4*s,.62*s),(.35*s,.62*s),(.33*s,.5*s),(0,.5*s)],.03),pot,loc)
    for i in range(n):a=i*2.4;leaf((.9+R()*.6)*s,lw*s*(.6+R()*.5),m,(x,y,z+.52*s),(R()*.4-.2,-.45-R()*.85,a),.25+R()*.35)
def shot(f,w=1600,h=1000):
    s=bpy.context.scene;s.render.resolution_x=int(w*scale);s.render.resolution_y=int(h*scale);s.render.filepath=OUT+'/'+f+'.jpg';t=time.time();bpy.ops.render.render(write_still=True);print('DONE',f,round(time.time()-t),flush=True)

# ---------------- Café Gulmohar: everything on the counter, modelled once and used in the hero film and the menu spins
from mathutils import noise as NZ, Euler
def R_():return random.random()
def sweep(path,rad,n,m,col=None,flat=1,up=(0,0,1)):
    """A tube along a path. rad(u,a) is its radius and col(u,a) its colour, so ridges and browning follow the shape."""
    N=len(path);v=[];f=[];cs=[]
    for i,p in enumerate(path):
        p=V(p);t=(V(path[min(N-1,i+1)])-V(path[max(0,i-1)])).normalized();s_=t.cross(V(up))
        if s_.length<1e-4:s_=t.cross(V((0,1,0)))
        s_.normalize();w=s_.cross(t).normalized();u=i/(N-1)
        for j in range(n):
            a=j/n*2*math.pi;r=rad(u,a);v.append(p+s_*math.cos(a)*r+w*math.sin(a)*r*flat);cs.append(col(u,a) if col else (1,1,1))
    for i in range(N-1):
        for j in range(n):f.append((i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j))
    f+=[tuple(range(n))[::-1],tuple((N-1)*n+j for j in range(n))];me=bpy.data.meshes.new('sw');me.from_pydata(v,[],f)
    if col:
        ca=me.color_attributes.new('C','FLOAT_COLOR','POINT')
        for k,c in enumerate(cs):ca.data[k].color=(*c,1)
    return obj(me,m,smooth=True)
def vcol(r=.4,**k):
    q=mat('#ffffff',r,**k);n=q.node_tree;a=n.nodes.new('ShaderNodeVertexColor');a.layer_name='C';n.links.new(a.outputs[0],n.nodes['Principled BSDF'].inputs['Base Color']);return q
def H(h):return V(hexc(h)[:3])
def ramp(*st):
    st=[(p,H(c)) for p,c in st]
    def f(t):
        t=max(0,min(1,t))
        for (a,x),(b,y) in zip(st,st[1:]):
            if t<=b:return x.lerp(y,max(0,min(1,(t-a)/(b-a))))
        return st[-1][1]
    return f
def group(fn):
    before=set(bpy.data.objects);fn();e=bpy.data.objects.new('g',None);bpy.context.collection.objects.link(e)
    for o in set(bpy.data.objects)-before-{e}:
        if o.parent is None and o.type in('MESH','CURVE','EMPTY'):o.parent=e
    return e
def croissant():
    m=vcol(.34,coat=.35,bump=.25,bs=14,bd=.012);R=ramp((0,'#4f1e07'),(.2,'#8a3f10'),(.5,'#bd6a1e'),(1,'#e3a14a'));K=9
    P=[(math.sin(t)*1.12,-math.cos(t)*.82+.42,.4) for t in [(-1.32+2.64*i/170) for i in range(171)]]
    def lay(u,a):
        x=abs(u-.5)*2;q=x*K/2+.18*abs(math.sin(a*.5+.8));return q-math.floor(q),x
    def rad(u,a):
        q,x=lay(u,a);return (.43*max(0,1-x**2.1)**.75+.045)*(1+.17*(1-q)**1.6-.05)+.006*NZ.noise(V((u*30,math.cos(a)*4,math.sin(a)*4)))
    def col(u,a):
        q,x=lay(u,a);n=NZ.noise(V((u*18,math.cos(a)*3,math.sin(a)*3)))*.2;return R(.02+.8*q**.8-.2*x+n*1.3-(.2 if math.sin(a)<-.6 else 0))
    sweep(P,rad,72,m,col,.86)
def roll():
    R=ramp((0,'#6b2c0c'),(.35,'#b8692a'),(.8,'#e8b26a'),(1,'#f3cf93'));m=vcol(.5,bump=.3,bs=10,bd=.015);T=3.2;P=[]
    for i in range(330):t=i/329*T*2*math.pi;r=.09+t*.0405;P.append((math.cos(t)*r,math.sin(t)*r,.36+.03*(1-r)))
    sweep(P,lambda u,a:(.118 if u<.985 else .118*(1-(u-.985)/.015)+.01),20,m,lambda u,a:R(.72+.22*math.sin(a)-.5*(abs(math.cos(a))>.8)+NZ.noise(V((u*40,a,0)))*.25),2.7)
    ic=mat('#fff8ee',.22,coat=.5,sss=.2)
    for i in range(13):a=i*2.4;r=.2+.62*(i/13)**.6;tube([(math.cos(a+k*.42)*r*(1-.05*k),math.sin(a+k*.42)*r*(1-.05*k),.70-(.02*k if r<.6 else .035*k*k)) for k in range(6)],.052+R_()*.03,ic)
    ball(.3,ic,(0,0,.62),(1.25,1.1,.32))
def cookie():
    m=mat('#c98545',.75,bump=.8,bs=5,bd=.05,mot='#a35f28');cyl(.8,.2,m,(0,0,.1),bev=.1);c=mat('#2f160b',.28,coat=.3)
    for i in range(24):a=i*2.4;r=.72*math.sqrt((i+.4)/24);ball(.075+R_()*.055,c,(math.cos(a)*r,math.sin(a)*r,.2),(1,1.15,.65))
def bun():
    m=vcol(.3,coat=.5);Rr=ramp((0,'#f6dcae'),(.35,'#e7ac5e'),(.75,'#b8641f'),(1,'#93430f'))
    o=lathe(rnd([(.0001,.36),(.74,.36),(.86,.42),(.9,.55),(.84,.75),(.68,.93),(.45,1.04),(.2,1.09),(.0001,1.1)],.12,5),m);me=o.data;ca=me.color_attributes.new('C','FLOAT_COLOR','POINT')
    for i,q in enumerate(me.vertices):ca.data[i].color=(*Rr((q.co.z-.36)/.7+.1*NZ.noise(q.co*4)),1)
    lathe(rnd([(.0001,0),(.7,0),(.84,.06),(.88,.17),(.82,.27),(.0001,.28)],.06),mat('#e0a355',.5));b=mat('#ffe27a',.25,coat=.4,sss=.3);box(1.42,1.02,.12,b,(.08,0,.32),(.03,.02,.3),.05);box(.5,.42,.13,b,(-.62,-.52,.34),(.1,.08,-.4),.05);w=mat('#fff3d6',.7)
    for i in range(34):a=i*2.4;r=.66*math.sqrt(i/34);x,y=math.cos(a)*r,math.sin(a)*r;ball(.026,w,(x,y,1.1-.52*r**2.2),(1.5,1,.7)).rotation_euler=(0,0,a)
def loaf():
    m=mat('#c07a35',.8,bump=.7,bs=7,bd=.03,mot='#dca35c');cr=mat('#6e3412',.7,bump=.8,bs=9,bd=.04,mot='#8f4b1c');w=mat('#8b5a2e',.6,bump=.9,bs=16,bd=.03);ba=mat('#f4dd96',.4)
    for k,(y,ry) in enumerate(((-.42,.13),(.06,0),(.5,-.06))):
        n=22;pr=[(-.62,0),(.62,0),(.72,.62)]+[(.72*math.cos(i*math.pi/n),.66+.36*math.sin(i*math.pi/n)) for i in range(n+1)]+[(-.72,.62)];q=len(pr)
        for th,mm,s_ in((.17,cr,1),(.178,m,.93)):
            v=[(x*s_,(-th if e==0 else th),z*s_+(1-s_)*.45) for e in(0,1) for x,z in pr];me=bpy.data.meshes.new('s');me.from_pydata(v,[],[tuple(range(q)),tuple(range(2*q-1,q-1,-1))]+[(i,(i+1)%q,q+(i+1)%q,q+i)[::-1] for i in range(q)]);obj(me,mm,(0,y,0),(-.12 if k==0 else 0,0,ry),False,.02)
    for i in range(16):ball(.07+R_()*.05,w,(R_()-.5,R_()-.45,1.02+R_()*.02),(1.3,.9,.7)).rotation_euler=(R_(),R_(),R_()*6)
    for x,z in((-.25,.5),(.3,.7),(.2,.28)):cyl(.13,.03,ba,(x,-.62,z),(1.45,0,0),.01)
def bean(m):
    ball(.13,m,(0,0,0),(1.3,.92,.66));tube([(-.12,0,.074),(-.05,.015,.088),(.05,-.015,.088),(.12,0,.074)],.011,mat('#1d0c05',.7))
def glassy():
    q=mat('#ffffff',.02,trans=1,ior=1.42);n=q.node_tree;o=n.nodes['Material Output'];l=n.nodes.new('ShaderNodeLightPath');t=n.nodes.new('ShaderNodeBsdfTransparent');m=n.nodes.new('ShaderNodeMixShader');a=n.nodes.new('ShaderNodeMath');a.operation='MAXIMUM';n.links.new(l.outputs['Is Shadow Ray'],a.inputs[0]);n.links.new(l.outputs['Is Diffuse Ray'],a.inputs[1]);n.links.new(a.outputs[0],m.inputs[0]);n.links.new(n.nodes['Principled BSDF'].outputs[0],m.inputs[1]);n.links.new(t.outputs[0],m.inputs[2]);n.links.new(m.outputs[0],o.inputs[0]);return q
def ice(z,r,n,m):
    for i in range(n):a=i*2.4;q=.27;box(q,q,q,m,(math.cos(a)*r*(.35+.4*(i%2)),math.sin(a)*r*(.35+.4*(i%2)),z+i*.055),(R_()*3,R_()*3,R_()*3),.04)
def fcoffee():
    st=mat('#d9d6d0',.16,1);lathe(rnd([(0,0),(.62,0),(.72,.32),(.76,.34),(.76,.37),(.69,.36),(.6,.05),(0,.05)],.02),st);lathe(rnd([(0,.05),(.36,.05),(.42,1.08),(.48,1.1),(.48,1.13),(.4,1.12),(.34,.1),(0,.1)],.015),st);ball(.4,mat('#c98f5a',.6,bump=.5,bs=26,bd=.02,mot='#e5bd8c'),(0,0,1.06),(1,1,.32))
def tall(liq,cap):
    lathe(rnd([(0,0),(.4,0),(.5,1.5),(.47,1.5),(.37,.1),(0,.1)],.03),glassy());lathe(rnd([(0,.11),(.365,.11),(.455,1.28),(0,1.28)],.02),liq);cap()
def cold():
    def c():
        ball(.36,mat('#fff1d8',.5,sss=.3,bump=.4,bs=7,bd=.03),(-.05,0,1.52));ch=mat('#3a1a0c',.25,coat=.5);ball(.25,ch,(-.05,0,1.74),(1,1,.5));tube([(-.2,-.2,1.7),(-.28,-.3,1.5),(-.29,-.32,1.36)],.035,ch);tube([(.1,-.2,1.7),(.16,-.31,1.55),(.17,-.33,1.45)],.03,ch);tube([(.2,.1,.4),(.34,.16,1.6),(.42,.2,2.2)],.04,mat('#d92f26',.35))
    tall(mat('#a8713f',.35,bump=.1,bs=3,mot='#c39263'),c)
def chai():
    lathe(rnd([(0,0),(.36,0),(.33,.45),(.46,1.05),(.43,1.05),(.3,.47),(.32,.08),(0,.08)],.03),glassy());lathe(rnd([(0,.09),(.315,.09),(.29,.47),(.405,.92),(0,.92)],.02),mat('#b9713a',.3));b=mat('#d79a55',.7,bump=.5,bs=9,bd=.03)
    for i in(0,1):box(.62,.34,.1,b,(.55,-.42+.1*i,.07+.1*i),(0,0,.35+.3*i),.04)
def kokum():
    def c():
        g=mat('#4d9a4a',.5,sss=.1);ice(1.1,.4,5,glassy())
        for i in range(6):leaf(.34,.12,g,(.08,0,1.42),(0,-.9+.1*i,i*1.05),.4)
        cyl(.24,.05,mat('#d5e36b',.4),(-.42,-.1,1.52),(1.4,.3,.3),.01);tube([(.1,.1,.4),(.2,.16,1.6),(.26,.2,2.15)],.04,mat('#fff6ea',.35))
    tall(mat('#e23a62',.05,trans=.7,ior=1.33),c)
def wrap():
    m=mat('#edc98f',.65,bump=.35,bs=8,bd=.02,mot='#b77a3c');p=mat('#fffaf0',.85,bump=.3,bs=6,bd=.03);r=mat('#d92f26',.7);pn=mat('#f7e6bf',.5,mot='#d2914a',bs=5);g=mat('#5a9c3f',.5);on=mat('#c04a7c',.4)
    for k,(x,rz) in enumerate(((-.42,.12),(.42,-.1))):
        def f():
            lathe(rnd([(0,0),(.36,0),(.38,1.5),(.31,1.5),(.3,1.1),(0,1.1)],.05),m);lathe(rnd([(0,-.03),(.39,-.03),(.41,.8),(.4,.86),(0,.8)],.03),p);lathe([(.403,.3),(.409,.5)],r)
            for i in range(9):a=i*2.4;q=.2*math.sqrt(i/9);box(.17,.17,.17,(pn,g,pn,on)[i%4],(math.cos(a)*q,math.sin(a)*q,1.43+R_()*.06),(R_(),R_(),R_()),.03)
        e=group(f);e.rotation_euler=(-.42,0,rz);e.location=(x,.2,.1)
def toast():
    cr=mat('#8f4f1e',.75,bump=.5,bs=9,bd=.03);m=mat('#e2ae6a',.85,bump=.7,bs=12,bd=.03,mot='#f1d09a');mu=mat('#b98a5e',.4,coat=.3,mot='#8a5a34',bs=6);g=mat('#4c8f3c',.6);st=mat('#f0dcbc',.5)
    for z,ry,s_ in((0,.1,1),(.24,-.25,.98)):
        a=lathe(rnd([(0,0),(.86,0),(.88,.2),(0,.2)],.07),cr,(0,0,z),sc=(1.15*s_,.82*s_,1));a.rotation_euler[2]=ry;a=lathe([(0.0001,.206),(.8,.206)],m,(0,0,z),sc=(1.15*s_,.82*s_,1));a.rotation_euler[2]=ry
    for i in range(13):
        a=i*2.4;r=.62*math.sqrt((i+.3)/13)
        def f():lathe(rnd([(0,.12),(.2,.1),(.21,.15),(.12,.25),(0,.28)],.04),mu);cyl(.06,.16,st,(0,0,.06),bev=.02)
        e=group(f);e.location=(math.cos(a)*r*1.1,math.sin(a)*r*.78,.47);e.rotation_euler=(R_()*1.2-.6,R_()*1.2-.3,R_()*6)
    for i in range(16):leaf(.13,.045,g,(R_()*1.2-.6,R_()*.8-.4,.62+R_()*.05),(R_(),R_()-.5,R_()*6))
def poha():
    lathe(rnd([(0,0),(.36,0),(.4,.08),(.86,.5),(.9,.58),(.85,.58),(.4,.16),(0,.14)],.04),mat('#1c5854',.25,coat=.6));y=mat('#f2c12e',.7,mot='#ffdd6b',bs=5);pe=mat('#b86b35',.5);g=mat('#3f8f3a',.5);src=ball(.052,y,(0,0,-9))
    for i in range(520):
        a=i*2.4;r=.79*math.sqrt(i/520);o=src.copy();bpy.context.collection.objects.link(o);o.location=(math.cos(a)*r,math.sin(a)*r,.5+.2*(1-(r/.8)**2)+R_()*.05);o.scale=(1.5,1,.35);o.rotation_euler=(R_()*2,R_()*2,R_()*6)
    for i in range(20):a=R_()*6.3;r=R_()*.6;ball(.062,pe,(math.cos(a)*r,math.sin(a)*r,.72+.05*(1-r)),(1.3,1,.9)).rotation_euler=(R_(),R_(),R_()*6)
    for i in range(20):a=R_()*6.3;r=R_()*.55;leaf(.15,.05,g,(math.cos(a)*r,math.sin(a)*r,.75),(R_(),R_()-.6,R_()*6))
    cyl(.22,.05,mat('#d5e36b',.4),(.42,-.42,.78),(.9,.2,0),.01)
def cupfull(tint='#fbf3e6'):
    m=mat(tint,.16,coat=.7);lathe(rnd([(0,0),(.42,0),(.44,.08),(.4,.1),(.78,.5),(.95,1.02),(.905,1.03),(.73,.52),(.38,.16),(0,.14)],.05,6),m);tube([(.86,0,.86),(1.2,0,.94),(1.36,0,.7),(1.12,0,.42),(.62,0,.42)],.075,m)
ITEM=dict(fcoffee=(fcoffee,1.25),cold=(cold,2.2),chai=(chai,1.15),kokum=(kokum,2.15),bun=(bun,1.1),wrap=(wrap,1.6),toast=(toast,.75),poha=(poha,.9),loaf=(loaf,1.1),croissant=(croissant,.8),roll=(roll,.75),cookie=(cookie,.3))
def item(n,fr='36'):
    s=reset();s.render.film_transparent=True;s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGBA';s.render.use_persistent_data=True
    world('#ffe9df',.55);area((-3.5,-3.5,5.5),(0,0,.5),2.6,430,'#fff1df');area((4,-2.5,2.6),(0,0,.5),2.4,150,'#ffd6d6');area((1,4,4),(0,0,.6),2.5,300,'#ffffff')
    fn,h=ITEM[n];e=group(fn);z=h/2;D=max(1.95,h*1.05);d=D*1.98;cam((0,-d*.86,z+d*.46),(0,0,z),50);s.render.resolution_x=s.render.resolution_y=int(440*scale);N=int(fr);t=time.time()
    for i in range(N):e.rotation_euler[2]=i/N*2*math.pi+.35;s.render.filepath=f'{OUT}/{n}_{i:02d}.png';bpy.ops.render.render(write_still=True)
    print('DONE',n,round(time.time()-t),flush=True)
def film(f0='0',f1='84',f2='1'):
    s=reset();s.render.use_persistent_data=True;s.render.resolution_x=int(1440*scale);s.render.resolution_y=int(860*scale);s.render.image_settings.quality=93;N=84;random.seed(9);tallv=len(f2)>2 and f2=='tall';f2='1' if tallv else f2
    if tallv:s.render.resolution_x=int(720*scale);s.render.resolution_y=int(900*scale)
    bg=mat('#e9735f',.95);pr=[(-9,0)]+[(3+2.4*math.sin(i/12*math.pi/2),2.4-2.4*math.cos(i/12*math.pi/2)) for i in range(13)]+[(5.4,14)];v=[]
    for y,z in pr:v+=[(-16,y,z),(16,y,z)]
    me=bpy.data.meshes.new('cyc');me.from_pydata(v,[],[(2*i,2*i+1,2*i+3,2*i+2) for i in range(len(pr)-1)]);obj(me,bg,(0,0,-1.45),smooth=True)
    world('#ffd8cc',.5);area((-5,-5,7.5),(0,0,1),3.2,900,'#fff0dc');area((5.5,-3.5,3),(0,0,1),3,300,'#ffc9c0');area((0,-1,8),(0,0,0),3,260,'#ffffff')
    # the cup, the pour, and the coffee's surface, which ripples from where the stream lands
    cp=group(lambda:cupfull('#fff8ee'));cp.scale=(1.2,)*3;cp.location=(0,0,-.2);cf=mat('#4a2210',.06,coat=.5);sm=vcol(.12,coat=.4);NN=90;v=[];f=[]
    for j in range(NN+1):
        for i in range(NN+1):v.append(((i/NN-.5)*2.04,(j/NN-.5)*2.04,0))
    for j in range(NN):
        for i in range(NN):
            if ((i+.5)/NN-.5)**2+((j+.5)/NN-.5)**2<.245:f.append((j*(NN+1)+i,j*(NN+1)+i+1,(j+1)*(NN+1)+i+1,(j+1)*(NN+1)+i))
    me=bpy.data.meshes.new('surf');me.from_pydata(v,[],f);ca=me.color_attributes.new('C','FLOAT_COLOR','POINT');obj(me,sm,(0,0,.8),smooth=True);cr,dk,ml=H('#c98a4e'),H('#3d1b0c'),H('#f6dfbf');base=[V(q) for q in v];sx,sy=-.18,.05
    sP=[(sx-(.5*((i-40)/20)**2 if i>40 else 0),sy,.78+i*.09) for i in range(61)];stream=[None]
    def surface(p):
        for k,q in enumerate(base):
            d=math.hypot(q.x-sx,q.y-sy);R0=math.hypot(q.x,q.y);me.vertices[k].co.z=.022*math.sin(d*17-p*8*math.pi)*math.exp(-d*2.2)+.06*math.exp(-(d/.13)**2);a=math.atan2(q.y-sy,q.x-sx);w=(.5+.5*math.sin(a*2+d*9-p*2*math.pi+1.2*math.sin(d*5+p*2*math.pi)))**3*max(0,1-abs(d-.42)/.42);e=min(1,max(0,(R0-.84)/.14));ca.data[k].color=(*dk.lerp(cr,min(1,e+.28*math.exp(-d*2))).lerp(ml,w*.75),1)
        me.update()
    def pour(p):
        if stream[0]:bpy.data.objects.remove(stream[0],do_unlink=True)
        stream[0]=sweep([(x+.012*math.sin(z*7+p*10*math.pi),y+.01*math.cos(z*6+p*10*math.pi),z) for x,y,z in sP],lambda u,a:.075+.035*(1-min(1,u*9))**2+.012*math.sin(u*46+p*12*math.pi)+.03*u,20,cf,up=(0,1,0))
    if not tallv:
        fo=bpy.data.fonts.load(os.path.join(os.path.dirname(os.path.abspath(__file__)),'YatraOne-Regular.ttf'));cu=bpy.data.curves.new('t','FONT');cu.body='Gulmohar';cu.font=fo;cu.size=2.85;cu.extrude=.16;cu.bevel_depth=.035;cu.bevel_resolution=3;cu.align_x='CENTER';to=bpy.data.objects.new('t',cu);bpy.context.collection.objects.link(to);to.location=(0,2.3,2.05);to.rotation_euler=(1.33,0,0);cu.materials.append(mat('#fff3df',.4,coat=.3))
    fl=[]
    def put(fn,loc,sc,rot,turn,amp=.1):
        e=group(fn);e.scale=(sc,)*3;fl.append((e,V(loc),rot,turn,amp,R_()*6.3))
    for q in((croissant,(-2.95,.1,1.35),.9,(.95,.35,-.35),1),(roll,(2.95,.1,1.35),.86,(1.0,-.25,.2),-1),(cookie,(2.2,-1.1,-.45),.62,(1.05,.45,.2),1),(bun,(-2.45,-.5,-.25),.72,(.35,.2,.3),1),(loaf,(4.3,1.3,.1),.72,(.25,-.2,-.5),-1),(croissant,(-4.25,1.4,.1),.68,(.5,-.4,.9),-1),(cookie,(-5.2,1.1,2.6),.5,(1.3,-.4,.1),-1),(roll,(4.9,1.9,-1.0),.5,(.9,.4,0),1),(bun,(5.3,1.3,2.7),.6,(.5,-.3,0),1)):put(*q)
    bm=mat('#43200f',.3,coat=.4)
    for i in range(30):a=i*2.4;r=1.7+2.9*R_();put(lambda:bean(bm),(math.cos(a)*r,-.9+R_()*2.2,1.5+math.sin(a)*r*.62),.75+R_()*.5,(R_()*6,R_()*6,R_()*6),random.choice((-1,1,2,-2)),.16)
    pt=mat('#d3271f',.45,sss=.15)
    for i in range(18):x,y=(1.1+R_()*4.2)*(1 if i%2 else -1),-1.6+R_()*2.8;put(lambda:leaf(.42,.17,pt,(-.2,0,0),(0,0,0),.6),(x,y,-1.2+R_()*5.4),.8+R_()*.4,(R_()*6,R_()*6,R_()*6),random.choice((-1,1)),.3)
    cy_=s.cycles;cy_.max_bounces=4;cy_.diffuse_bounces=2;cy_.glossy_bounces=2;cy_.adaptive_threshold=.08;s.render.use_persistent_data=True
    cam((0,-10.2,4.6),(0,0,1.28) if not tallv else (0,0,1.0),45 if not tallv else 46,2.8,(0,-.6,1));t=time.time()
    for i in range(int(f0),int(f1),int(f2)):
        p=i/N;surface(p);pour(p);q=2*math.pi*p
        for e,c,r,tr,am,ph in fl:
            e.location=c+V((.06*math.sin(q+ph*2),0,am*math.sin(q+ph)));e.rotation_euler=(Euler((r[0]+.1*math.sin(q+ph),r[1]+.1*math.cos(q+ph),0)).to_matrix()@Euler((0,0,r[2]+tr*q)).to_matrix()).to_euler()
        s.render.filepath=f'{OUT}/f_{i:03d}.jpg';bpy.ops.render.render(write_still=True)
    print('DONE film',round(time.time()-t),flush=True)
g=globals();n=name.split('_');g[n[0]](*n[1:])
