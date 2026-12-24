import bpy, math, os, random
from mathutils import Vector
from math import sin, cos, pi
random.seed(71)
idx=int(os.getenv('IRO_SCENE','0'))
D=[6,5,8,12,12,13,6,8,11,11,14,14]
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
    box('room floor',(0,1,-.13),(w,l,.26),stone)
    box('back wall',(0,l/2+1,2.2),(w,.2,4.4),blue)
    box('left wall',(-w/2,1,2.2),(.2,l,4.4),buildm[1])
    for x in [-3,0,3]:
        box('window',(x,l/2+.88,2.6),(2,.07,1.6),glass)
        box('window sill',(x,l/2+.75,1.7),(2.3,.35,.12),white)
def table(loc,m=stone):
    p=root('table',loc)
    box('top',(0,0,.85),(2.4,1.1,.13),m,p)
    for x in [-1,1]:
        for y in [-.4,.4]:box('table leg',(x,y,.4),(.12,.12,.8),dark,p)
    return p
def phone(loc,parent=None):
    box('phone',loc,(.13,.035,.25),dark,parent);box('screen',(loc[0],loc[1]+.02,loc[2]),(.11,.006,.21),cyan,parent)
def school():
    room(14,17)
    for x in [-3.7,0,3.7]:
        for y in [-2,1.4,4.6]:
            p=table((x,y,0),buildm[2]);p.scale=(.72,.72,.77)
            box('chair',(x,y-1,.32),(.66,.65,.15),dark)
            box('chair back',(x,y-1.28,.65),(.66,.12,.64),blue)
    box('empty chalkboard',(0,9.25,2.2),(6,.12,1.8),green)
    box('schoolyard outside', (5.4,5,.04),(2,4,.08),gold)
# Distinct, independently animated set pieces
warm=mat('amber neon',(.95,.44,.13),.4,2.2)
mint=mat('mint neon',(.14,.8,.51),.4,1.7)
wood=mat('oak',(.46,.27,.13))
grass=mat('grass',(.09,.27,.12))
water=mat('sea',(.045,.32,.47),.30)
paper=mat('paper',(.91,.91,.8))
road=mat('road',(.055,.07,.09))
actors=[]; custom=[]
def actor(n,loc,style=0,heading=pi,action='walk',scale=1):
    p,a=person(n,loc,style=style,heading=heading,scale=scale)
    actors.append((p,a,people[-1][2],Vector(loc),heading,action,scale))
    return p,a
def label(n,loc,size=.5,m=white,parent=None,rotation=(pi/2,0,0)):
    c=bpy.data.curves.new('label','FONT');c.body=n;c.align_x='CENTER';c.align_y='CENTER';c.size=size;c.extrude=.008
    o=bpy.data.objects.new('sign '+n,c);s.collection.objects.link(o);o.parent=parent;o.location=loc;o.rotation_euler=rotation;o.data.materials.append(m);return o
def bed(loc):
    p=root('bed frame',loc)
    box('wood base',(0,0,.38),(2.1,3.3,.40),wood,p)
    box('mattress',(0,0,.70),(2,3.12,.28),white,p)
    box('headboard',(0,1.55,1.05),(2.1,.16,1.1),wood,p)
    box('pillow',(0,1.02,.89),(1.30,.64,.19),paper,p)
    box('duvet',(0,-.49,.91),(1.94,2.1,.24),blue,p)
    return p
def desk(loc,kind='work'):
    p=table(loc,wood)
    if kind=='work':
        box('display frame',(0,.30,1.32),(1.15,.08,.71),dark,p)
        box('display lit',(0,.245,1.32),(1.02,.023,.58),cyan,p)
        box('keyboard',(0,-.23,.95),(.80,.32,.05),dark,p)
    else:
        box('open book L',(-.21,0,.95),(.40,.50,.045),paper,p)
        box('open book R',(.21,0,.95),(.40,.50,.045),paper,p)
    return p
def chair(loc):
    p=root('chair',loc);box('chair seat',(0,0,.50),(.62,.62,.14),wood,p)
    box('chair back',(0,-.28,.87),(.58,.09,.79),blue,p)
    for x in [-.25,.25]:
        for y in [-.25,.25]:box('chair leg',(x,y,.24),(.07,.07,.45),dark,p)
    return p
def shop(x,y,name,color):
    box('store shell',(x,y,1.9),(3.6,5,3.8),stone)
    box('lit storefront',(x,y-2.52,1.65),(3.29,.09,2.66),lit)
    box('door',(x,y-2.6,1.27),(.8,.12,2.35),glass)
    box('canopy',(x,y-2.8,3.3),(3.8,.95,.28),color)
    label(name,(x,y-3.30,3.42),.50,white)
    for i in range(2):box('window divider',(x-1.05+i*2.1,y-2.59,1.6),(.06,.1,2.65),dark)
def tree(loc):
    x,y,z=loc;box('trunk',(x,y,1.3+z),(.28,.28,2.6),wood)
    for i in range(5):box('canopy',(x+random.uniform(-.7,.7),y+random.uniform(-.7,.7),z+2.5+i*.14),(1.5,1.5,1.1),grass)
def parcel(loc,parent=None):return box('parcel',loc,(.65,.55,.55),wood,parent)
def clock_label(loc):
    p=root('clock',loc)
    box('clock body',(0,0,0),(1.05,.38,.44),dark,p)
    label('03:00',(0,-.20,.02),.29,warm,p)
    button=box('alarm button',(0,0,.25),(.26,.23,.10),red,p)
    return p,button
# stage and camera positions (front-facing is negative y)
if idx==0:
    city(False)
    for i,y in enumerate([-6,3,12,21]):car(((-1.8 if i%2 else 1.8),y,.02),i)
    for i in range(12):actor('late pedestrian',(4.7 if i%2 else -4.7,-7+i*2,.17),i,0 if i%3 else pi)
    label('03:00',(0,7,6),1.45,cyan)
    cam1=(10,-17,15);cam2=(7,-10,11);focus=(0,8,3);lens=35
elif idx==1:
    room(10,12); b=bed((-1.8,2.5,0))
    table((.45,2.2,0),wood);cl,button=clock_label((.18,2.2,1.10))
    p,a=actor('awake office worker',(-.35,2.2,0),0,-pi/2,'alarm')
    # reaches toward clock, then moves away from bed
    custom.append(('button',button,button.location.copy()))
    cam1=(5,-5,4.0);cam2=(3.5,-3.2,2.7);focus=(-.9,2.55,1.25);lens=46
elif idx==2:
    room(12,13);desk((-2,2.2,0));chair((-2,1.1,0))
    box('exercise mat',(2.4,1,.035),(2.2,3.4,.05),green);dumb=[]
    for x in [1.7,3.2]:
        o=box('dumbbell',(x,.5,.16),(.62,.17,.17),dark)
    p,a=actor('night workout',(2.35,1,0),0,pi,'exercise')
    for k,arm in enumerate(a):box('hand weight',(0,.02,-.48),(.41,.15,.14),dark,arm)
    actor('gaming friend',(-2,.65,0),2,0,'type')
    cam1=(5,-6,5);cam2=(2,-4.8,3.5);focus=(.3,1.6,1.05);lens=36
elif idx==3:
    box('plaza',(0,2,-.13),(20,24,.26),stone)
    for x,name,c in [(-4.3,'BBQ 24H',warm),(0,'GYM 24H',mint),(4.3,'HAIR 24H',cyan)]:shop(x,5.2,name,c)
    box('street',(0,-2,.02),(20,4,.06),asphalt)
    for i in range(8):actor('overnight shopper',(-6+i*1.65,1.0+(i%2)*.5,0),i,pi/2 if i%2 else -pi/2,'walk')
    for i in range(3):car((-4+i*4,-3,0),i)
    cam1=(8,-10,7);cam2=(4.5,-7.4,4.3);focus=(0,3,1.65);lens=36
elif idx==4:
    room(12,14);b=bed((-2.6,2.7,0));custom.append(('remove',b,b.location.copy()))
    p1,a=actor('moving bed',(-3.7,.7,0),2,pi,'carry')
    p2,a=actor('moving bed partner',(-1.5,.7,0),1,pi,'carry')
    new=desk((1.75,3.0,0));chair((1.75,1.8,0));actor('hobby room user',(1.6,1.5,0),0,0,'type')
    box('shelving',(4,5,1.3),(1.5,.45,2.6),wood)
    for j in range(6):box('books',(3.5+j%3*.35,4.7,.7+(j//3)*.8),(.25,.3,.5),coats[j])
    cam1=(6,-7,5.5);cam2=(4,-5.6,4.1);focus=(-.25,2.6,1.1);lens=33
elif idx==5:
    room(15,16)
    for x in [-2.2,2.2]:
        p=table((x,3,0),wood);p.scale=(1.5,1.9,1)
    label('16H?',(0,7.4,3.0),.75,warm)
    for i in range(4):actor('employee',(-3+i*2,-.7,0),i,0,'protest')
    actor('manager',(0,5.3,0),2,pi,'speak')
    for i in range(3):
        p,a=actor('protester',(-2.5+2.5*i,-2.9,0),i+1,pi,'protest')
        sign=box('placard',(0,0,-.45),(.54,.10,.44),paper,a[0])
    cam1=(6,-8.5,5.1);cam2=(3,-6.5,3.3);focus=(0,1.7,1.5);lens=35
elif idx==6:
    box('sidewalk',(0,3,-.14),(18,22,.28),stone)
    shop(0,5,'OFFICE',cyan);box('road',(0,-2,.0),(18,4,.07),asphalt)
    p,a=actor('delivery worker',(1.15,0,0),0,pi,'carry')
    parcel((0,.40,1.22),p)
    for i in range(3):actor('office workers',(-3+i*2,1.4,0),i+1,pi/2,'walk')
    car((-2,-2,0),2)
    cam1=(5,-7,4);cam2=(3,-4.8,3);focus=(0,1,1.3);lens=43
elif idx==7:
    school()
    for j in range(6):
        x=[-3.7,0,3.7][j%3]; y=[-3, .4][j//3]
        actor('student',(x,y,.02),j,0,'type',.76)
    actor('teacher',(0,6.3,0),4,pi,'speak')
    label('01:00',(0,8.99,3),.6,warm)
    cam1=(6,-8,5.5);cam2=(3.4,-6,4);focus=(0,2,1.4);lens=34
elif idx==8:
    city(False)
    for i,y in enumerate([-6,3,12,21]):car(((-1.8 if i%2 else 1.8),y,.02),i)
    for i in range(8):actor('night shift walker',(4.7 if i%2 else -4.7,-4+i*2.5,.17),i,0,'walk')
    for x,y in [(6,-6),(6.5,-2),(-6,-5)]:tree((x,y,0))
    bird=root('night bird',(5,-3,3.5));box('body',(0,0,0),(.34,.18,.18),dark,bird)
    for side in [-1,1]:
        wing=root('wing',(side*.14,0,0),bird);box('wing panel',(side*.26,0,0),(.52,.13,.055),dark,wing);custom.append(('wing',wing,wing.location.copy()))
    custom.append(('bird',bird,bird.location.copy()))
    cam1=(9,-14,11);cam2=(6,-8,8);focus=(0,8,2.5);lens=32
elif idx==9:
    box('stage',(0,1,-.14),(18,18,.28),stone)
    box('sand',(-4,3,.01),(8,14,.035),gold)
    box('ocean',(-4,8,.02),(8,7,.055),water)
    for x in [-6,-2]:tree((x,5,0))
    box('beach chair',(-4,1,.45),(1.5,.75,.18),white)
    actor('traveler',(-4,.2,0),3,0,'walk')
    box('warehouse floor',(4,2,.06),(8,14,.09),blue)
    box('warehouse rack',(6,5,1.7),(2.6,1,3.4),dark)
    for j in range(12):parcel((5.2+(j%3)*.7,4.8,.5+(j//3)*.7))
    p,a=actor('night warehouse worker',(3.5,.2,0),0,0,'carry');parcel((0,.37,1.18),p)
    cam1=(1,-10,8);cam2=(.2,-8,6);focus=(0,2,1.05);lens=34
elif idx==10:
    room(13,15);desk((-3,2.5,0));chair((-3,1.2,0));actor('forty year old',(0,1.5,0),0,pi,'speak')
    label('10 YEARS',(0,6.8,2.8),.92,cyan);label('29,200 h',(0,6.8,1.9),.93,gold)
    for j in range(10):
        o=box('time block',(-4.05+j*.9,4,.3),(.7,.8,.55),gold);custom.append(('time',o,o.location.copy()))
    cam1=(5,-7,5.4);cam2=(2.5,-4.7,3.5);focus=(0,3,1.7);lens=37
else:
    room(14,15)
    desk((3,3.5,0));chair((3,2.4,0));actor('working extra time',(3,1.65,0),0,0,'type')
    box('park grass',(-3,3.4,.02),(6,8,.04),grass)
    for x,y in [(-5,5),(-1,5)]:tree((x,y,0))
    box('bench',(-3,4,.5),(2.0,.62,.16),wood)
    actor('free time',(-3,.5,0),0,0,'walk')
    label('8H',(0,5.8,3),1.0,warm)
    cam1=(4,-9,6);cam2=(1,-6.9,4.3);focus=(0,2.7,1.45);lens=35
# Soft warm and cool lighting, independently moving scene objects.
bpy.ops.object.light_add(type='SUN');sun=bpy.context.object;sun.rotation_euler=(.75,-.5,-.45);sun.data.energy=.65 if idx in [0,1,3,8] else 1.65;sun.data.color=(.72,.80,1) if idx in [0,3,8] else (1,.82,.63);sun.data.angle=.2
bpy.ops.object.light_add(type='AREA',location=(1,-6,8));fill=bpy.context.object;fill.data.energy=900 if idx==1 else 1500;fill.data.color=(.65,.79,1);fill.data.size=10
bpy.ops.object.light_add(type='AREA',location=(-5,5,6));rim=bpy.context.object;rim.data.energy=1000;rim.data.color=(1,.57,.28);rim.data.size=7
bpy.ops.object.camera_add();cam=bpy.context.object;s.camera=cam;cam.data.lens=lens
def key(o,p,f):o.keyframe_insert(data_path=p,frame=f)
for f in range(1,s.frame_end+1):
    t=(f-1)/fps;u=min(1,t/duration)
    for j,(p,arms,legs,loc,heading,action,scale) in enumerate(actors):
        p.location=loc.copy();p.rotation_euler.z=heading
        walk=action in ('walk','carry')
        if walk:
            dist=min(3.6,t*.36)
            p.location.x-=dist*sin(heading);p.location.y+=dist*cos(heading)
        if action=='alarm':
            p.location.x-=max(0,min(1.6,(t-2.7)*.8));p.rotation_euler.z=-pi/2 if t<2.7 else pi/2
        for k,l in enumerate(legs):
            l.rotation_euler.x=(.36*sin(t*7+j+k*pi) if walk or (action=='alarm' and t>2.7) else .05*sin(t*2+j+k*pi))
            key(l,'rotation_euler',f)
        for k,a in enumerate(arms):
            if walk and action=='walk':a.rotation_euler.x=-.38*sin(t*7+j+k*pi)
            elif action=='alarm':a.rotation_euler.x=min(1.45,max(0,t*1.2)) if t<2.4 else .2
            elif action=='carry':a.rotation_euler.x=1.03+.08*sin(t*7+k)
            elif action=='exercise':a.rotation_euler.x=.6+.8*sin(t*3+k*pi)
            elif action=='protest':a.rotation_euler.x=1.30+.35*sin(t*4+j+k)
            elif action=='type':a.rotation_euler.x=1.03+.12*sin(t*9+j+k)
            else:a.rotation_euler.x=.45+.25*sin(t*3+j+k)
            key(a,'rotation_euler',f)
        key(p,'location',f);key(p,'rotation_euler',f)
    for j,(p,loc) in enumerate(cars):
        p.location=loc.copy()
        if idx in [0,8]:p.location.y+=min(9,t*1.1)
        if idx in [3,6]:p.location.x+=min(5,t*.45);p.rotation_euler.z=-pi/2
        key(p,'location',f);key(p,'rotation_euler',f)
    for typ,o,loc in custom:
        o.location=loc.copy()
        if typ=='button':o.location.z-=.06*max(0,1-abs(t-1.55)*2)
        elif typ=='remove':o.location.y-=t*.48;o.rotation_euler.z=.18*sin(u*pi)
        elif typ=='bird':o.location.x-=t*.38;o.location.z+=.12*sin(t*2)
        elif typ=='wing':o.rotation_euler.y=.65*sin(t*10)
        elif typ=='time':o.location.z+=.15*max(0,min(1,u*10-(loc.x+4.05)/.9))
        key(o,'location',f);key(o,'rotation_euler',f)
    cam.location=Vector(cam1).lerp(Vector(cam2),u);cam.rotation_euler=(Vector(focus)-cam.location).to_track_quat('-Z','Y').to_euler()
    key(cam,'location',f);key(cam,'rotation_euler',f)
for o in s.objects:
    if o.animation_data and o.animation_data.action:
        for fc in o.animation_data.action.fcurves:
            for kp in fc.keyframe_points:kp.interpolation='LINEAR'
os.makedirs('frames',exist_ok=True)
if os.getenv('IRO_TEST'):
    s.frame_set(int(os.getenv('IRO_TEST_FRAME','1')))
    s.render.filepath=os.path.abspath('test.png');bpy.ops.render.render(write_still=True)
else:
    s.frame_set(1);bpy.ops.render.render(animation=True)
