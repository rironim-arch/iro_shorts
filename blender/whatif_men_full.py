import bpy, math, os, random
from mathutils import Vector
from math import sin, cos, pi
random.seed(71)
idx=int(os.getenv('IRO_SCENE','0'))
D=[8,9,10,10,10,11,10,10,11,11,10,10]
fps=15;duration=D[idx]
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
s=bpy.context.scene
s.render.engine='BLENDER_EEVEE';s.eevee.taa_render_samples=16
s.eevee.use_gtao=True;s.eevee.gtao_distance=3;s.eevee.use_gtao=True
s.eevee.use_bloom=True;s.eevee.bloom_intensity=.035
s.eevee.use_ssr=True
s.render.resolution_x=540;s.render.resolution_y=960;s.render.resolution_percentage=100
s.render.fps=fps;s.frame_start=1;s.frame_end=duration*fps
s.render.image_settings.file_format='PNG'
s.render.filepath=os.path.abspath('frames/f_')
s.view_settings.view_transform='AgX'
s.world.use_nodes=True
bg=s.world.node_tree.nodes.get('Background')
bg.inputs[0].default_value=(.19,.26,.38,1);bg.inputs[1].default_value=.42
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
def cryorack(x,y,stock=1.0):
    box('cryo housing',(x,y,1.2),(2.2,.8,2.4),blue)
    box('cabinet panel',(x,y-.42,1.95),(1.8,.05,.45),glass)
    for k in range(3):
        box('rack shelf',(x,y-.65,.45+k*.48),(1.9,.65,.08),white)
        for j in range(7):
            if (k*7+j)/21<stock:
                cyl('sealed sample',(x-.78+j*.26,y-.7,.62+k*.48),.085,.25,cyan)
                cyl('cap',(x-.78+j*.26,y-.7,.77+k*.48),.09,.06,white)
    box('status light',(x+.90,y-.43,2.15),(.16,.08,.10),red if stock<.4 else cyan)
def factory(operating):
    room(18,20)
    box('conveyor base',(0,2,.52),(3,13,1.04),blue)
    box('conveyor belt',(0,2,1.08),(2.6,13,.16),dark)
    for k in range(9):
        o=box('parcel',(0,-3+k*1.3,1.36),(.72,.76,.48),gold)
        props.append((o,o.location.copy(),'belt' if operating else 'still'))
    for side in [-1,1]:
        for y in [-2,2,6]:
            box('machine base',(side*3.8,y,.75),(2,2,1.5),buildm[1])
            arm=root('robot arm',(side*3.8,y,1.5));box('arm lower',(0,0,.45),(.26,.26,.9),gold,arm)
            box('arm upper',(-side*.4,0,.83),(.88,.24,.24),gold,arm)
            props.append((arm,arm.location.copy(),'robot' if operating else 'still'))
            box('machine indicator',(side*3.8,y-1.01,1.03),(.25,.05,.2),cyan if operating else red)
def lab(stock=1.0,artificial=False):
    room(14,16)
    for x in [-4,0,4]:cryorack(x,4.5,stock)
    for x in [-3,3]:
        p=table((x,0,0),white)
        box('instrument',(0,.18,1.12),(1,.65,.42),blue,p)
        box('monitor',(0,.45,1.70),(1,.08,.62),dark,p)
        box('monitor light',(0,.40,1.70),(.86,.025,.48),cyan,p)
    if artificial:
        p=table((0,-1,0),white)
        box('incubator',(0,0,1.18),(1.3,.86,.55),glass,p)
        for j in range(4):cyl('culture dish',(-.45+j*.3,0,1.49),.12,.04,cyan,p)
        box('robot microscope base',(0,.16,1.72),(.24,.25,.48),blue,p)
        box('microscope arm',(0,-.02,1.94),(.23,.52,.13),white,p)
def school():
    room(14,17)
    for x in [-3.7,0,3.7]:
        for y in [-2,1.4,4.6]:
            p=table((x,y,0),buildm[2]);p.scale=(.72,.72,.77)
            box('chair',(x,y-1,.32),(.66,.65,.15),dark)
            box('chair back',(x,y-1.28,.65),(.66,.12,.64),blue)
    box('empty chalkboard',(0,9.25,2.2),(6,.12,1.8),green)
    box('schoolyard outside', (5.4,5,.04),(2,4,.08),gold)
# scene geometry and actors
if idx in [0,1,5,11]:
    city(idx==11)
    if idx in [0,1,5]:
        for i,y in enumerate([-6,0,7,16,23]):car(((-1.9 if i%2 else 1.9),y,.02),i)
    if idx in [0,1]:
        for i in range(14):
            side=-1 if i%2 else 1
            person('commuter',(side*(4.55+(i%3)*.24),-6+i*1.6,.18),'man' if i%2==0 else 'woman',i,1,pi if i%3 else 0, i%2==0)
        for i,(p,loc) in enumerate(cars):
            person('driver',(loc.x,loc.y+.05,.26),'man' if i%2==0 else 'woman',i,.65,0,i%2==0)
    elif idx==5:
        for i in range(4):person('remaining resident',(4.7,-5+i*4,.18),'woman',i,1,0)
    elif idx==11:
        for i in range(3):person('aged survivor',(4.7,1+i*5,.18),'elder',i,1,0)
elif idx==2:
    room()
    box('sofa base',(0,3,.4),(3.1,1.1,.8),buildm[2])
    box('sofa back',(0,3.48,.95),(3.1,.23,.9),buildm[2])
    p,a=person('mother',(-1.1,0,0),'woman',1,1,pi)
    a[0].rotation_euler.x=-1.6;phone((0,.05,-.49),a[0])
    p2,a2=person('daughter',(.0,.25,0),'child',3,.62,pi)
    p3,a3=person('empty remembered father',(2,2.3,0),'man',0,1,pi,True)
elif idx==3:
    factory(False)
    for k in range(5):
        box('cargo container',(-5,5+k*1.9,.65),(2.0,1.7,1.3),buildm[k%4])
    person('worker',(2.2,-1,0),'woman',2,1,pi/2)
elif idx==4:
    factory(True)
    for i in range(5):person('operator',((-1 if i%2 else 1)*2.35,-2+i*1.9,0),'woman',i,1,pi/2 if i%2 else -pi/2)
elif idx in [6,8,9]:
    lab(.28 if idx==6 else .16 if idx==8 else .62,idx>=8)
    for i,x in enumerate([-3.5,3.5,0]):
        p,a=person('scientist',(x,-2+i*1.1,0),'woman',5-i,1,0)
    if idx==9:
        # Patients in front of technology access desk
        for i in range(4):person('waiting patient',(-4.5+i*1.3,-4.0,0),'woman',i,1,0)
elif idx==7:
    room()
    box('hospital bed',(0,2,.53),(2.8,1.2,.28),white)
    box('pillow',(1,2,.75),(.65,.7,.18),white)
    box('blanket',(-.3,2,.76),(1.8,1.05,.18),blue)
    mother=root('mother in bed',(0,2,.8));box('resting body',(-.2,0,.12),(1.7,.52,.32),coats[1],mother)
    box('mother head',(1.02,0,.18),(.36,.34,.34),skin[1],mother)
    baby=root('swaddled baby',(.55,1.82,1.1));box('swaddle',(0,0,0),(.43,.27,.23),gold,baby)
    box('baby head',(.23,0,.04),(.20,.21,.20),skin[1],baby)
    person('nurse',(-1.6,.9,0),'woman',5,1,0)
elif idx==10:
    school()
    for i in range(2):person('aged teacher',(-1+i*2,6.7,0),'elder',i,1,pi)
# cinematic lights
bpy.ops.object.light_add(type='SUN')
sun=bpy.context.object;sun.rotation_euler=(.76,-.62,-.34);sun.data.energy=1.6 if idx!=11 else .8;sun.data.color=(1,.79,.56);sun.data.angle=.16
bpy.ops.object.light_add(type='AREA',location=(1,-5,9))
fill=bpy.context.object;fill.data.energy=1000 if idx not in [0,1,5,11] else 750;fill.data.color=(.65,.79,1);fill.data.size=9
if idx in [6,8,9]:
    sun.data.energy=.65;fill.data.energy=1300;fill.data.color=(.66,.88,1)
if idx==11:bg.inputs[1].default_value=.28
# independently moving objects, and per-frame camera motion.
bpy.ops.object.camera_add()
cam=bpy.context.object;s.camera=cam
def key(o,p,f):o.keyframe_insert(data_path=p,frame=f)
def aim(loc,focus,lens,frame):
    cam.location=loc;cam.rotation_euler=(Vector(focus)-cam.location).to_track_quat('-Z','Y').to_euler()
    cam.data.lens=lens;key(cam,'location',frame);key(cam,'rotation_euler',frame);cam.data.keyframe_insert(data_path='lens',frame=frame)
for f in range(1,s.frame_end+1):
    t=(f-1)/fps;u=t/duration
    for j,(p,arms,legs,loc,heading,vanish,kind) in enumerate(people):
        p.location=loc;p.rotation_euler.z=heading
        moving=idx in [0,1,4,5,9,11] and not (idx in [4,9] and j%2==0)
        if idx in [0,1] and j>=14:moving=False
        if moving:
            dist=(.35 if kind=='elder' else .55)*t
            p.location.y+=dist*cos(heading);p.location.x-=dist*sin(heading)
        if vanish and ((idx==0 and t>=4.15) or idx in [1,2]):
            p.scale=(0,0,0)
        for k,l in enumerate(legs):
            l.rotation_euler.x=.38*sin(t*7+j+k*pi) if moving else 0;key(l,'rotation_euler',f)
        for k,a in enumerate(arms):
            if not (idx==2 and j==0 and k==0):
                a.rotation_euler.x=-.38*sin(t*7+j+k*pi) if moving else -.27-.12*sin(t*2+j) if idx in [4,6,8,9] else 0
            key(a,'rotation_euler',f)
        key(p,'location',f);key(p,'rotation_euler',f);key(p,'scale',f)
    for j,(p,loc) in enumerate(cars):
        p.location=loc
        if idx==0:p.location.y+=min(t,4.2)*1.15
        if idx==1:
            p.location.y+=min(t,2.1)*1.45
            p.rotation_euler.z=(.32 if j%2==0 else -.22)*min(1,max(0,t-1.2))
        key(p,'location',f);key(p,'rotation_euler',f)
    for o,loc,kind in props:
        if kind=='belt':o.location.y=-3+((loc.y+3+t*.7)%11.7);key(o,'location',f)
        elif kind=='robot':o.rotation_euler.y=.35*sin(t*2+loc.y);key(o,'rotation_euler',f)
    a=0 if u<.40 else 1 if u<.73 else 2
    if idx in [0,1,5,11]:
        if a==0:aim((8,-17+t*.3,13),(0,9,2.2),32,f)
        elif a==1:aim((2.7,-8+t*.33,3.0),(3.2,5,1.2),35,f)
        else:
            if idx==11:aim((10,-14+t*.20,18),(0,16,2),29,f)
            elif idx==5:aim((-2.8,-6+t*.18,3.4),(1.4,4,1.5),42,f)
            else:aim((2.7,-6+t*.25,2.1),(1.9,2.8,1.0),46,f)
    elif idx==2:
        if a==0:aim((5,-6+t*.15,4),(0,1.8,1.2),35,f)
        elif a==1:aim((2,-4+t*.12,2.2),(-.5,0,1.2),44,f)
        else:aim((-.2,-2.7+t*.08,1.85),(-1.1,0,1.5),53,f)
    elif idx in [3,4]:
        if a==0:aim((6,-8+t*.2,6),(0,3,1.4),31,f)
        elif a==1:aim((-4,-5+t*.1,3),(0,2,1.2),36,f)
        else:aim((3,-3+t*.12,2.5),(0,2,1.5),48,f)
    elif idx in [6,8,9]:
        if a==0:aim((5,-8+t*.2,4.8),(0,2.2,1.1),34,f)
        elif a==1:aim((-2,-4+t*.1,2.7),(0,1.2,1.5),42,f)
        elif idx==6:aim((1.7,1.1+t*.05,1.7),(0,3.8,1.15),49,f)
        elif idx==9:aim((2,-6+t*.07,2.1),(-2,-3.6,1.2),45,f)
        else:aim((1.3,-2.8+t*.07,2.1),(0,-.6,1.55),53,f)
    elif idx==7:
        if a==0:aim((4,-6+t*.13,4),(0,2,1.1),37,f)
        elif a==1:aim((1,-2+t*.08,2.2),(0,2,1),44,f)
        else:aim((1.4,.0+t*.04,1.65),(.55,1.82,1.12),53,f)
    else:
        if a==0:aim((5,-8+t*.2,5),(0,3,1.1),34,f)
        elif a==1:aim((2,-5+t*.12,2.5),(0,4,1.2),40,f)
        else:aim((-2,-3+t*.1,2.5),(0,7,1.5),48,f)
# Linear motion; sudden appearance/disappearance only at intended frames.
for o in s.objects:
    if o.animation_data and o.animation_data.action:
        for fc in o.animation_data.action.fcurves:
            for kp in fc.keyframe_points:kp.interpolation='CONSTANT' if fc.data_path=='scale' else 'LINEAR'
if cam.data.animation_data:
    for fc in cam.data.animation_data.action.fcurves:
        for kp in fc.keyframe_points:kp.interpolation='LINEAR'
os.makedirs('frames',exist_ok=True)
s.frame_set(1);bpy.ops.render.render(animation=True)
