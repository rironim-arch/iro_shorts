import bpy, math, random, os
from mathutils import Vector
from math import sin, cos, pi
random.seed(27)
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)
s=bpy.context.scene
s.render.engine='BLENDER_EEVEE'
s.eevee.taa_render_samples=16
s.eevee.use_gtao=True
s.eevee.gtao_distance=3
s.eevee.gtao_factor=1.2
s.eevee.use_bloom=True
s.eevee.bloom_intensity=.035
s.eevee.use_ssr=True
s.render.resolution_x=int(os.getenv('IRO_WIDTH','540'))
s.render.resolution_y=int(os.getenv('IRO_HEIGHT','960'))
s.render.resolution_percentage=100
fps=int(os.getenv('IRO_FPS','15'))
s.render.fps=fps
s.frame_start=1
s.frame_end=10*fps
s.render.image_settings.file_format='PNG'
s.render.filepath=os.path.abspath('frames/f_')
s.view_settings.view_transform='AgX'
s.world.use_nodes=True
s.world.node_tree.nodes['Background'].inputs[0].default_value=(.16,.23,.34,1)
s.world.node_tree.nodes['Background'].inputs[1].default_value=.5
def material(name,c,rough=.75,metal=0,em=0):
    m=bpy.data.materials.new(name);m.diffuse_color=(*c,1);m.use_nodes=True
    p=m.node_tree.nodes.get('Principled BSDF')
    p.inputs['Base Color'].default_value=(*c,1);p.inputs['Roughness'].default_value=rough;p.inputs['Metallic'].default_value=metal
    p.inputs['Emission Color'].default_value=(*c,1);p.inputs['Emission Strength'].default_value=em
    return m
def cube(name,loc,dim,mat,parent=None,bevel=0):
    bpy.ops.mesh.primitive_cube_add(size=1)
    o=bpy.context.object;o.name=name
    if parent:o.parent=parent
    o.location=loc;o.dimensions=dim
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    o.data.materials.append(mat)
    if bevel:
        mod=o.modifiers.new('soft voxel edges','BEVEL');mod.width=bevel;mod.segments=1
        mod=o.modifiers.new('normals','WEIGHTED_NORMAL')
    return o
def empty(name,loc,parent=None):
    o=bpy.data.objects.new(name,None);s.collection.objects.link(o)
    if parent:o.parent=parent
    o.location=loc;return o
def mesh(name,verts,faces,mat):
    d=bpy.data.meshes.new(name);d.from_pydata(verts,[],faces);d.update()
    o=bpy.data.objects.new(name,d);s.collection.objects.link(o);d.materials.append(mat);return o
earth=material('forest earth',(.055,.085,.047))
road=material('damp asphalt',(.065,.085,.10),.38)
line=material('weathered paint',(.48,.47,.34))
bark=material('bark',(.105,.065,.037))
greens=[material('pine'+str(i),c) for i,c in enumerate([(.035,.09,.055),(.048,.13,.075),(.075,.16,.09)])]
rock=material('stone',(.16,.19,.18))
fur=material('cream fur',(.78,.66,.48))
ear=material('tan ears',(.43,.28,.14))
black=material('nose',(.025,.019,.016))
collar=material('red collar',(.43,.025,.018))
carpaint=material('slate blue',(.10,.18,.25),.28,.35)
glass=material('dark windows',(.05,.095,.13),.2,.45)
tire=material('rubber',(.025,.028,.03))
tail=material('rear lights',(.85,.026,.009),.3,0,2.5)
lamp=material('lamp',(.95,.82,.50),.3,0,1.4)
def rx(y):return 3.5*sin(y*.047)+1.4*sin(y*.093)
def ground(x,y):
    d=max(0,abs(x-rx(y))-3.0)
    return min(d*.13,2.4)+.17*sin(x*.4)*sin(y*.26)*min(1,d/3)
v=[];f=[]
for j in range(61):
    y=-45+j*2
    for i in range(51):
        x=-50+i*2;v.append((x,y,ground(x,y)-.12))
for j in range(60):
    for i in range(50):
        a=j*51+i;f.append((a,a+1,a+52,a+51))
mesh('continuous mountain forest floor',v,f,earth)
v=[];f=[]
for j in range(241):
    y=-45+j*.5;x=rx(y)
    v.extend([(x-2.7,y,.04),(x+2.7,y,.04)])
    if j:f.append((2*j-2,2*j-1,2*j+1,2*j))
mesh('winding mountain road',v,f,road)
for y in range(-43,74,5):
    x=rx(y)
    o=cube('dashed road marking',(x,y,.058),(.09,1.8,.012),line)
    o.rotation_euler.z=-math.atan((rx(y+.1)-rx(y-.1))/.2)
# Shared geometry for block pines, no imported assets.
def prototype(mat):
    o=cube('shared cube',(0,0,-50),(1,1,1),mat)
    o.hide_render=True;o.hide_viewport=True;return o.data
trunk_mesh=prototype(bark);leaf_mesh=[prototype(m) for m in greens]
def inst(name,data,loc,scale):
    o=bpy.data.objects.new(name,data);s.collection.objects.link(o);o.location=loc;o.scale=scale;return o
for i in range(390):
    y=random.uniform(-40,74);x=random.uniform(-38,38)
    if abs(x-rx(y))<5.1:continue
    z=ground(x,y);h=random.uniform(2.6,6.5);w=h*random.uniform(.37,.53)
    inst('pine trunk',trunk_mesh,(x,y,z+h*.27),(.22,.22,h*.54))
    for k in range(4):
        b=w*(1-k*.20)
        inst('tiered pine canopy',leaf_mesh[(i+k)%3],(x,y,z+h*(.38+k*.17)),(b,b,h*.24))
# layered distant mountain silhouettes
for j in range(7):
    cx=-54+j*18;cy=70+random.uniform(-3,12)
    vv=[(cx-24,cy-9,0),(cx+24,cy-9,0),(cx+24,cy+14,0),(cx-24,cy+14,0),(cx+random.uniform(-5,5),cy+2,random.uniform(12,25))]
    mesh('distant mountain',vv,[(0,1,4),(1,2,4),(2,3,4),(3,0,4)],greens[j%3])
# dog: local +Y forward, articulated limbs and head
dog=empty('same cream dog',(rx(-1)-3.35,-1,.08))
cube('body',(0,0,.60),(.44,.91,.49),fur,dog,.025)
cube('chest',(0,.31,.68),(.48,.35,.53),fur,dog,.018)
head=empty('head pivot',(0,.41,.86),dog)
cube('head',(0,.13,.12),(.48,.48,.46),fur,head,.022)
cube('muzzle',(0,.39,.02),(.33,.28,.24),fur,head,.015)
cube('nose',(0,.55,.045),(.16,.04,.10),black,head,.008)
for sign in [-1,1]:
    cube('ear',(sign*.23,.06,.08),(.14,.24,.32),ear,head,.012)
    cube('eye',(sign*.175,.364,.18),(.075,.025,.078),black,head,.004)
cube('red collar',(0,.30,.78),(.48,.10,.13),collar,dog)
legs=[]
for x,y in [(-.15,.29),(.15,.29),(-.15,-.29),(.15,-.29)]:
    pivot=empty('leg joint',(x,y,.47),dog);legs.append(pivot)
    cube('leg',(0,0,-.22),(.14,.17,.44),fur,pivot,.01)
    cube('paw',(0,.055,-.41),(.16,.25,.12),fur,pivot,.01)
tailpivot=empty('tail joint',(0,-.45,.78),dog)
cube('tail',(0,-.20,.12),(.13,.42,.13),fur,tailpivot,.015)
# car
car=empty('car',(rx(1)+.7,1,0))
cube('chassis',(0,0,.57),(1.78,3.7,.76),carpaint,car,.05)
cube('cabin',(0,.10,1.12),(1.61,1.99,.63),carpaint,car,.04)
cube('rear window',(0,-.92,1.15),(1.37,.035,.35),glass,car)
cube('front window',(0,1.11,1.15),(1.38,.035,.35),glass,car)
for sign in [-1,1]:
    cube('side windows',(sign*.815,.10,1.20),(.035,1.52,.38),glass,car)
    cube('tail light',(sign*.62,-1.87,.71),(.37,.05,.15),tail,car)
    cube('headlamp',(sign*.62,1.87,.73),(.37,.05,.15),lamp,car)
wheels=[]
for x in [-.92,.92]:
    for y in [-1.17,1.17]:
        p=empty('wheel axle',(x,y,.36),car);wheels.append(p)
        bpy.ops.mesh.primitive_cylinder_add(vertices=16,radius=.34,depth=.21)
        o=bpy.context.object;o.name='wheel';o.parent=p;o.location=(0,0,0);o.rotation_euler=(0,pi/2,0);o.data.materials.append(tire)
# cinematic dusk: warm low sun with cool fill
bpy.ops.object.light_add(type='SUN',location=(0,0,15))
o=bpy.context.object;o.rotation_euler=(.68,-.80,-.40);o.data.energy=2.0;o.data.color=(1,.76,.48);o.data.angle=.13
bpy.ops.object.light_add(type='AREA',location=(-5,-5,10))
o=bpy.context.object;o.data.energy=800;o.data.color=(.56,.73,1);o.data.size=10
# Full episode: isolated scene renders, original pilot assets and Eevee.
idx=int(os.environ.get('IRO_SCENE','0'))
durations=[8,8,8,9,9,9,10,9,9,5,6]
duration=durations[idx]
s.frame_end=duration*fps
s.render.filepath=os.path.abspath('frames/f_')
sun=next(o for o in s.objects if o.type=='LIGHT' and o.data.type=='SUN')
fill=next(o for o in s.objects if o.type=='LIGHT' and o.data.type=='AREA')
def recolor(mat,c):
    mat.diffuse_color=(*c,1)
    mat.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=(*c,1)
def hide_tree_near_camera():
    # maintain forest, leave viewing corridors open on the road shoulder
    for o in s.objects:
        if (o.name.startswith('pine trunk') or o.name.startswith('tiered pine canopy')) and -10<o.location.y<13 and abs(o.location.x)<8:
            o.hide_render=True
hide_tree_near_camera()
# Lighting, weather and body condition evolve in the hypothetical story.
if idx in [2,3]:
    sun.data.energy=.10 if idx==3 else .38
    sun.data.color=(.46,.60,1)
    fill.data.energy=110 if idx==3 else 280
    s.world.node_tree.nodes['Background'].inputs[1].default_value=.18 if idx==3 else .3
elif idx in [4,6]:
    sun.data.energy=.65;sun.data.color=(.63,.76,.91);fill.data.energy=350
elif idx==8:
    sun.data.energy=.65;sun.data.color=(.72,.83,1);fill.data.energy=400
    recolor(earth,(.62,.69,.72))
    for mat,c in zip(greens,[(.15,.24,.21),(.19,.29,.25),(.25,.35,.30)]):recolor(mat,c)
    snow=material('snow banks',(.78,.84,.88),.82)
    for j in range(40):
        yy=-15+j*.8
        for sign in [-1,1]:
            xx=rx(yy)+sign*random.uniform(3.0,4.4)
            cube('snow bank',(xx,yy,ground(xx,yy)+.035),(random.uniform(.6,1.8),.8,.14),snow,None,.035)
if idx>=4:
    shade=[(.78,.66,.48),(.72,.60,.42),(.61,.51,.36),(.50,.41,.29),(.44,.38,.27),(.39,.34,.26),(.37,.32,.24)]
    recolor(fur,shade[min(idx-3,6)])
if 5<=idx<=9:
    mud=material('mud and matted coat',(.24,.19,.12))
    for j in range(12+4*(idx-5)):
        yy=random.uniform(-.42,.42);xx=random.choice([-1,1])*random.uniform(.17,.24)
        zz=random.uniform(.46,.82)
        tuft=cube('matted fur',(xx,yy,zz),(.09,random.uniform(.07,.18),random.uniform(.08,.18)),mud if j%3==0 else fur,dog,.008)
        tuft.rotation_euler=(random.uniform(-.3,.3),random.uniform(-.3,.3),random.uniform(-.5,.5))
    shrink=max(.63,1-.085*(idx-5))
    for name in ['body','chest']:
        ob=bpy.data.objects.get(name);ob.scale.x*=shrink;ob.scale.z*=max(.78,shrink)
# environment props
water=material('rain puddle',(.07,.15,.20),.14,.45)
paper=material('old paper',(.51,.45,.31))
food=material('food scraps',(.42,.22,.075))
binmat=material('waste container',(.075,.13,.115))
stone=rock
dy0=0.0
dx0=rx(dy0)-3.3
if idx==4:
    cube('shallow rain puddle',(dx0,1.03,.025),(1.65,.94,.035),water,None,.016)
    for j in range(8):
        cube('wet stone',(dx0+random.uniform(-.85,.85),1.05+random.uniform(-.4,.4),.035),(.13,.1,.04),rock,None,.01)
if idx in [5,7]:
    for j in range(9):
        cube('food scrap',(dx0+random.uniform(-.3,.3),1.0+random.uniform(-.35,.35),.045),(.13,.13,.07),food,None,.008)
        o=cube('discarded wrapping',(dx0+random.uniform(-.5,.5),1.1+random.uniform(-.5,.5),.03),(.2,.25,.025),paper)
        o.rotation_euler.z=random.random()*pi
if idx==7:
    cube('roadside waste bin',(dx0-1.05,1.3,.47),(.68,.72,.94),binmat,None,.035)
    cube('bin lid',(dx0-1.05,1.3,.96),(.76,.81,.12),binmat,None,.022)
    cube('village wall',(-7,9,.9),(.4,9,1.8),rock)
    house=material('house',(.38,.35,.28))
    cube('distant rural house',(-10,15,1.4),(5,5,2.8),house)
    cube('rural roof',(-10,15,3),(5.5,5.4,.35),ear)
if idx==8:
    cube('sheltering boulder',(dx0-1.1,.2,.45),(1.6,2.4,1.0),rock,None,.10)
    cube('fallen branch',(dx0-.85,-.5,.32),(.25,2.4,.3),bark,None,.03)
if idx==9:
    human=empty('distant passerby',(rx(4)-1,4,0))
    coat=material('coat',(.12,.17,.24))
    cube('torso',(0,0,1.1),(.42,.25,.66),coat,human,.015)
    cube('head',(0,0,1.65),(.26,.25,.28),fur,human,.02)
    for sign in [-1,1]:
        cube('arm',(sign*.29,0,1.06),(.13,.15,.58),coat,human,.012)
        cube('leg',(sign*.11,0,.39),(.16,.19,.73),coat,human,.012)
# Rain in actual 3D geometry (only local camera corridor).
drops=[]
if idx in [4,6]:
    rainmat=material('rain streaks',(.40,.54,.68),.3)
    rainmesh=prototype(rainmat)
    for j in range(100):
        x=random.uniform(-9,6);y=random.uniform(-8,15);z=random.uniform(0,10)
        o=inst('rain streak',rainmesh,(x,y,z),(.012,.012,.23))
        drops.append((o,z))
bpy.ops.object.camera_add()
cam=bpy.context.object;s.camera=cam
def key(obj,prop,frame):obj.keyframe_insert(data_path=prop,frame=frame)
def camera(loc,target,lens):
    cam.location=loc;cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.lens=lens
def view(kind,x,y,t):
    # Wide establishes isolation, medium shows behavior, close reveals condition.
    if kind=='wide':
        return ((x+7.5,y-12+t*.35,8.5),(x+1.4,y+3.8,1.4),31)
    if kind=='aerial':
        return ((x+10,y-18+t*.5,15),(x+2,y+7,0.5),29)
    if kind=='medium':
        return ((x+3.3,y-4.7+t*.13,2.7),(x,y+.1,.95),41)
    if kind=='close':
        return ((x+1.6,y+2.3-t*.07,1.4),(x,y+.25,.92),49)
    return ((x-3.8,y+4,2.3),(x,y,.9),37)
# At least two deliberate camera angles per narrative beat, close only in emotional scenes.
shots=[('aerial','wide'),('wide','medium'),('wide','close'),('wide','medium'),('medium','close'),('wide','medium'),('medium','close'),('wide','medium'),('wide','close'),('medium','wide'),('wide','wide')]
for frame in range(1,s.frame_end+1):
    t=(frame-1)/fps;u=t/duration
    dy=dy0;dx=dx0;walk=False;crouch=False;headangle=-.06;tailangle=.08
    car.location=(0,1000,0)
    if idx==0:
        cy=1+max(0,t-.5)**2*.68
        car.location=(rx(cy)+.7,cy,.035);car.rotation_euler.z=-math.atan((rx(cy+.1)-rx(cy-.1))/.2)
        dy=-1+max(0,min(t-.8,3.5))*1.35;dx=rx(dy)-3.3;walk=.8<t<4.3
    elif idx==1:
        dy=-1+min(t,4.5)*1.12;dx=rx(dy)-3.3;walk=t<4.5
        if t<3:
            cy=12+6*t;car.location=(rx(cy)+.7,cy,.035);car.rotation_euler.z=-math.atan((rx(cy+.1)-rx(cy-.1))/.2)
        headangle=-.08;tailangle=.23
    elif idx==2:
        headangle=.08*sin(t*2);tailangle=.28
        if 2<t<4:
            cy=-8+(t-2)*12;car.location=(rx(cy)+.7,cy,.035);car.rotation_euler.z=-math.atan((rx(cy+.1)-rx(cy-.1))/.2)
    elif idx==3:
        crouch=True;headangle=-.38;tailangle=.35
    elif idx in [4,5,7]:
        dy=-1+min(t,2.5)*.55;dx=dx0;walk=t<2.5
        headangle=-.62 if t>=2.5 else -.15;tailangle=.30
        if idx==5 and t>6:
            cy=-7+(t-6)*9;car.location=(rx(cy)+.7,cy,.035)
    elif idx==6:
        dy=-1+min(t,5)*.28;dx=rx(dy)-3.3;walk=t<5
        crouch=t>6.2;headangle=-.27 if not crouch else -.48;tailangle=.49
    elif idx==8:
        crouch=True;headangle=-.5;tailangle=.5
    elif idx==9:
        dy=-max(0,t-1.2)*.6;dx=rx(dy)-3.3;walk=t>1.2;headangle=-.20;tailangle=.48
    if idx==10:
        dog.location=(0,-1000,0)
    else:
        speed=12 if idx<5 else 8
        bob=(.034*abs(sin(t*speed)) if walk else .009*sin(t*3))
        shiver=.014*sin(t*32) if idx==8 else 0
        dog.location=(dx+shiver,dy,.08+bob-(.20 if crouch else 0))
        dog.rotation_euler=(0,0,pi if idx==9 and t>1.2 else -math.atan((rx(dy+.1)-rx(dy-.1))/.2))
        for j,p in enumerate(legs):
            p.rotation_euler.x=(.52*sin(t*speed+(0 if j in [0,3] else pi))*(.55 if idx>=6 and j==0 else 1) if walk else (.80 if j<2 else -.72) if crouch else 0)
            key(p,'rotation_euler',frame)
        head.rotation_euler.x=headangle+(.035*sin(t*12) if walk else .012*sin(t*4))
        tailpivot.rotation_euler.x=tailangle;tailpivot.rotation_euler.z=.12*sin(t*7)*(1 if idx<2 else .15)
    for obj in [dog,car]:
        key(obj,'location',frame);key(obj,'rotation_euler',frame)
    for obj in [head,tailpivot]:key(obj,'rotation_euler',frame)
    for wheel in wheels:
        wheel.rotation_euler.x=t*5;key(wheel,'rotation_euler',frame)
    for obj,z in drops:
        obj.location.z=(z-t*9)%10;key(obj,'location',frame)
    a,b=shots[idx]
    kind=a if u<.55 else b
    if idx==10:
        camera((7,-12+t*.25,10),(0,7,.5),32)
    else:
        camera(*view(kind,dx,dy,t))
    key(cam,'location',frame);key(cam,'rotation_euler',frame);cam.data.keyframe_insert(data_path='lens',frame=frame)
for ob in [car,dog,head,tailpivot,cam,*legs,*wheels,*[o for o,z in drops]]:
    if ob.animation_data and ob.animation_data.action:
        for fc in ob.animation_data.action.fcurves:
            for kp in fc.keyframe_points:kp.interpolation='LINEAR'
if cam.data.animation_data:
    for fc in cam.data.animation_data.action.fcurves:
        for kp in fc.keyframe_points:kp.interpolation='LINEAR'
os.makedirs('frames',exist_ok=True)
s.frame_set(1)
bpy.ops.render.render(animation=True)
