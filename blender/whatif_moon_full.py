import bpy, math, os, random
from mathutils import Vector
from math import sin, cos, pi
random.seed(71)
idx=int(os.getenv('IRO_SCENE','0'))
D=[10]*9
fps=24;duration=D[idx]
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
s=bpy.context.scene
s.render.engine='BLENDER_EEVEE_NEXT' if bpy.app.version >= (4,2,0) else 'BLENDER_EEVEE'
if bpy.app.version < (4,2,0):
    s.eevee.taa_render_samples=8
    s.eevee.use_gtao=True
    s.eevee.use_bloom=True
else:
    s.eevee.taa_render_samples=8
s.render.resolution_x=int(os.getenv('IRO_WIDTH','1080'));s.render.resolution_y=int(os.getenv('IRO_HEIGHT','1920'));s.render.resolution_percentage=100
s.render.fps=fps;s.frame_start=1;s.frame_end=duration*fps
s.render.image_settings.file_format='PNG'
s.render.filepath=os.path.abspath('frames/f_')
try:s.view_settings.view_transform='AgX'
except: s.view_settings.view_transform='Filmic'
s.world.use_nodes=True
bg=s.world.node_tree.nodes.get('Background')
bg.inputs[0].default_value=(.12,.19,.34,1);bg.inputs[1].default_value=.38
def mat(n,c,r=.75,e=0):
    m=bpy.data.materials.new(n);m.diffuse_color=(*c,1);m.use_nodes=True
    p=m.node_tree.nodes['Principled BSDF'];p.inputs['Base Color'].default_value=(*c,1);p.inputs['Roughness'].default_value=r
    p.inputs['Emission Color'].default_value=(*c,1);p.inputs['Emission Strength'].default_value=e
    return m
def root(n,loc=(0,0,0),parent=None):
    o=bpy.data.objects.new(n,None);s.collection.objects.link(o);o.parent=parent;o.location=loc;return o
meshes={}
def box(n,loc,dim,m,parent=None):
    if m.name not in meshes:
        v=[(x*.5,y*.5,z*.5) for z in (-1,1) for y in (-1,1) for x in (-1,1)]
        f=[(0,2,3,1),(4,5,7,6),(0,1,5,4),(2,6,7,3),(0,4,6,2),(1,3,7,5)]
        d=bpy.data.meshes.new(m.name+' cube');d.from_pydata(v,[],f);d.update();d.materials.append(m);meshes[m.name]=d
    o=bpy.data.objects.new(n,meshes[m.name]);s.collection.objects.link(o);o.parent=parent;o.location=loc;o.scale=dim;return o
def cyl(n,loc,rad,depth,m,parent=None,rot=(0,0,0)):
    bpy.ops.mesh.primitive_cylinder_add(vertices=16,radius=rad,depth=depth)
    o=bpy.context.object;o.name=n;o.parent=parent;o.location=loc;o.rotation_euler=rot;o.data.materials.append(m);return o
stone=mat('concrete',(.29,.33,.37));asphalt=mat('wet asphalt',(.045,.06,.078),.35)
white=mat('ivory',(.82,.84,.80));dark=mat('charcoal',(.038,.053,.065))
blue=mat('blue steel',(.10,.22,.32));green=mat('muted green',(.15,.27,.19))
gold=mat('warm gold',(.88,.60,.15),.4,.15);red=mat('signal red',(.72,.035,.025),.45,1)
glass=mat('blue glass',(.10,.27,.37),.24,.10);lit=mat('warm window',(.74,.57,.33),.5,.75)
cyan=mat('lab indicator',(.12,.62,.78),.35,1.5)
skin=[mat('skin'+str(j),c) for j,c in enumerate([(.71,.49,.33),(.50,.31,.19),(.83,.64,.46),(.33,.20,.13)])]
hair=[mat('hair'+str(j),c) for j,c in enumerate([(.045,.03,.025),(.18,.085,.035),(.45,.43,.40)])]
coats=[mat('coat'+str(j),c) for j,c in enumerate([(.17,.28,.40),(.47,.22,.22),(.22,.40,.31),(.63,.55,.38),(.40,.31,.48),(.66,.68,.64)])]
buildm=[mat('tower'+str(j),c) for j,c in enumerate([(.16,.22,.28),(.29,.33,.34),(.36,.32,.27),(.22,.29,.33)])]
carcolors=[blue,red,white,stone,gold]
people=[];cars=[];motions=[];props=[]
def person(n,loc,kind='adult',style=0,scale=1,heading=0,vanish=False):
    p=root(n,loc);p.scale=(scale,)*3;p.rotation_euler.z=heading
    c=coats[style%len(coats)];sk=skin[style%len(skin)];ha=hair[2 if kind=='elder' else style%2]
    box('torso',(0,0,1.05),(.48,.29,.62),c,p)
    box('neck',(0,0,1.40),(.14,.14,.15),sk,p)
    box('head',(0,.015,1.65),(.37,.32,.40),sk,p)
    box('hair',(0,-.015,1.83),(.39,.35,.15),ha,p)
    if kind in ['woman','elder']:
        box('back hair',(0,-.155,1.59),(.40,.08,.39),ha,p)
    for side in [-1,1]:
        box('eye',(side*.085,.181,1.67),(.045,.014,.045),dark,p)
    box('nose',(0,.19,1.60),(.075,.05,.07),sk,p)
    arms=[];legs=[]
    for side in [-1,1]:
        a=root('arm joint',(side*.30,0,1.31),p);arms.append(a)
        box('sleeve',(0,0,-.20),(.145,.18,.43),c,a);box('hand',(0,0,-.455),(.13,.14,.13),sk,a)
        l=root('hip joint',(side*.13,0,.74),p);legs.append(l)
        box('leg',(0,0,-.30),(.19,.23,.58),dark,l);box('shoe',(0,.055,-.61),(.22,.34,.13),dark,l)
    if kind=='elder':
        box('cane',( .43,.15,.42),(.045,.045,.83),gold,p)
    people.append((p,arms,legs,Vector(loc),heading,vanish,kind))
    return p,arms
def car(loc,c=0):
    p=root('car',loc)
    box('chassis',(0,0,.57),(1.65,3.45,.76),carcolors[c%len(carcolors)],p)
    box('cabin',(0,.05,1.10),(1.45,1.7,.57),carcolors[c%len(carcolors)],p)
    for side in [-1,1]:
        box('side glass',(side*.74,.05,1.17),(.035,1.25,.33),glass,p)
        box('rear lamp',(side*.58,-1.74,.68),(.31,.04,.13),red,p)
        box('front lamp',(side*.58,1.74,.68),(.31,.04,.13),lit,p)
    box('rear glass',(0,-.82,1.17),(1.30,.035,.33),glass,p)
    box('front glass',(0,.92,1.17),(1.30,.035,.33),glass,p)
    for x in [-.84,.84]:
        for y in [-1.05,1.05]:cyl('wheel',(x,y,.33),.32,.20,dark,p,(0,pi/2,0))
    cars.append((p,Vector(loc)));return p
def city(empty=False):
    box('ground',(0,9,-.2),(52,65,.4),stone)
    box('street',(0,9,.015),(7.8,65,.045),asphalt)
    for y in range(-19,39,5):
        box('lane marking',(0,y,.048),(.09,2,.015),gold)
    for side in [-1,1]:
        box('walkway',(side*5.0,8,.09),(2.0,65,.18),stone)
        for k,y in enumerate(range(-13,39,7)):
            x=side*(10.2+random.uniform(0,2));h=random.uniform(6,14)
            box('tower',(x,y,h*.5),(6.3,6,h),buildm[(k+side)%4])
            for floor in range(1,int(h),2):
                for q in [-1.7,0,1.7]:
                    box('window',(x-side*3.16,y+q,floor+.4),(.07,1.15,.85),lit if (floor+k)%5==0 and not empty else glass)
            box('street pole',(side*4.2,y,1.7),(.07,.07,3.4),dark)
            box('street light',(side*4.0,y,3.4),(.55,.23,.13),lit)
def room(w=13,l=15):
dist=[384400,200000,100000,70000,50000,30000,18000]
def key(o,p,a,b):
    setattr(o,p,a);o.keyframe_insert(data_path=p,frame=1)
    setattr(o,p,b);o.keyframe_insert(data_path=p,frame=s.frame_end)
def sphere(n,loc,r,m):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48,ring_count=24,radius=r,location=loc)
    o=bpy.context.object;o.name=n;o.data.materials.append(m);return o
def aim(o,p):o.rotation_euler=(Vector(p)-o.location).to_track_quat('-Z','Y').to_euler()
def camera(loc,target,end):
    bpy.ops.object.camera_add(location=loc);o=bpy.context.object;s.camera=o;o.data.lens=32
    aim(o,target);o.keyframe_insert(data_path='rotation_euler',frame=1)
    key(o,'location',loc,end);aim(o,target);o.keyframe_insert(data_path='rotation_euler',frame=s.frame_end)
def area(loc,power,color,target):
    bpy.ops.object.light_add(type='AREA',location=loc);o=bpy.context.object;o.data.energy=power;o.data.color=color;o.data.size=8;aim(o,target)
moonmat=mat('lunar basalt',(.48,.49,.51),.95,.35)
nt=moonmat.node_tree;p=nt.nodes.get('Principled BSDF');noise=nt.nodes.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=7
ramp=nt.nodes.new('ShaderNodeValToRGB');ramp.color_ramp.elements[0].color=(.08,.09,.12,1);ramp.color_ramp.elements[1].color=(.65,.66,.63,1)
nt.links.new(noise.outputs['Fac'],ramp.inputs[0]);nt.links.new(ramp.outputs[0],p.inputs['Base Color'])
sea=mat('flood water',(.025,.18,.28),.18)
if idx<7:
    city()
    moon=sphere('approaching moon',(0,85,32),1,moonmat)
    a=384400 if idx==0 else dist[idx-1];b=dist[idx]
    key(moon,'scale',(0.42*384400/a,)*3,(0.42*384400/b,)*3)
    for j,(x,y,sc) in enumerate([(-2,-2,1),(-1,-2.5,.94),(0,-2.5,.65)]):
        o,_=person('family '+str(j),(x,y,0),style=j,scale=sc,heading=0)
        if idx in (2,3,5,6):key(o,'location',(x,y,0),(x,y+5,0))
    if idx==1:
        for j in range(8):
            o,arms=person('spectator',(random.choice([-4,4]),j*2,0),style=j)
            arms[0].rotation_euler.x=-1.5
    if idx in (2,4):
        flood=box('rising flood',(0,8,-.4),(48,60,.6),sea)
        key(flood,'location',(0,8,-.4),(0,8,1.0 if idx==2 else 1.7))
    if idx==3:
        for j in range(18):
            x=(-1.8,1.8)[j%2];y=(j//2)*4
            o=car((x,y-12,0),j);key(o,'location',(x,y-12,0),(x,y,0))
    if idx==4:
        p=lit.node_tree.nodes.get('Principled BSDF').inputs['Emission Strength']
        p.default_value=.75;p.keyframe_insert(data_path='default_value',frame=1)
        p.default_value=0;p.keyframe_insert(data_path='default_value',frame=s.frame_end)
    if idx==6:
        for j in range(35):
            v=Vector((random.uniform(-1,1),random.uniform(-1,1),random.uniform(-1,1))).normalized()
            o=sphere('lunar fragment',Vector((0,85,32))+v*8,random.uniform(.15,.65),moonmat)
            key(o,'location',o.location.copy(),o.location+v*10)
    camera((0,-12,3.4),(0,30,10),(0,-10,3.6))
    area((0,-8,14),1800,(.55,.7,1),(0,8,0))
else:
    earth=sphere('earth',(0,0,0),3,sea)
    land=mat('land',(.12,.28,.13))
    for j in range(28):
        v=Vector((random.uniform(-1,1),random.uniform(-1,1),random.uniform(-1,1))).normalized()
        o=sphere('land patch',v*2.96,random.uniform(.15,.65),land);o.scale=(1,1,.3);o.rotation_euler=v.to_track_quat('Z','Y').to_euler()
    for j in range(240):
        t=random.uniform(0,6.283);r=random.uniform(4.2,6.5)
        o=sphere('orbit debris',(r*cos(t),r*sin(t),random.uniform(-.15,.15)),random.uniform(.025,.09),moonmat)
        key(o,'location',o.location.copy(),(r*cos(t+.6),r*sin(t+.6),o.location.z))
    camera((9,-15,9),(0,0,0),(8,-14,8))
    area((5,-8,10),2200,(.8,.9,1),(0,0,0))
os.makedirs('frames',exist_ok=True)
if os.getenv('IRO_TEST'):
    s.frame_set(120);s.render.filepath=os.path.abspath('test.png');bpy.ops.render.render(write_still=True)
else:bpy.ops.render.render(animation=True)
