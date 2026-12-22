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
    if abs(x-rx(y))<4.0:continue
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
# three deliberate wide angles, no close-ups
bpy.ops.object.camera_add()
cam=bpy.context.object;s.camera=cam
cam.data.lens=36
def key(obj,prop,frame):obj.keyframe_insert(data_path=prop,frame=frame)
def camera(t,loc,target,lens):
    frame=round(t*fps)+1
    cam.location=loc;cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler()
    cam.data.lens=lens
    key(cam,'location',frame);key(cam,'rotation_euler',frame);cam.data.keyframe_insert(data_path='lens',frame=frame)
# Clear foreground pine only where it blocks the camera; look from road corridor.
camera(0,(-7,-17,12),(0,9,.5),31)
camera(3.0,(-6,-16,12),(0,10,.5),31)
camera(3.0+1/fps,(9,-9,8),(0,14,.4),29)
camera(6.8,(10,-7,8.5),(1,18,.4),29)
camera(6.8+1/fps,(-9,-11,7),(rx(3)-2,5,.4),37)
camera(9.94,(-10,-11,7.5),(rx(3)-2,5,.4),37)
for i in range(1,s.frame_end+1):
    t=(i-1)/fps
    cy=1+(.38*t*t if t<3 else 3.42+5*(t-3)+.38*(t-3)**2)
    cx=rx(cy)+.7
    car.location=(cx,cy,.035)
    car.rotation_euler.z=-math.atan((rx(cy+.1)-rx(cy-.1))/.2)
    key(car,'location',i);key(car,'rotation_euler',i)
    for wheel in wheels:wheel.rotation_euler.x=cy/.34;key(wheel,'rotation_euler',i)
    if t<.8:dy=-1
    elif t<4.7:dy=-1+(t-.8)*1.4
    else:dy=4.46
    dx=rx(dy)-3.35
    walking=.8<t<4.7
    dog.location=(dx,dy,.08+(.045*abs(sin(t*19)) if walking else 0))
    dog.rotation_euler.z=-math.atan((rx(dy+.1)-rx(dy-.1))/.2)
    key(dog,'location',i);key(dog,'rotation_euler',i)
    for j,p in enumerate(legs):
        p.rotation_euler.x=.58*sin(t*19+(0 if j in [0,3] else pi)) if walking else 0
        key(p,'rotation_euler',i)
    head.rotation_euler.x=-.09+(.08*sin(t*14) if walking else -.10*max(0,t-7)/3)
    tailpivot.rotation_euler.x=.15+.3*max(0,t-4.7)/5
    tailpivot.rotation_euler.z=.13*sin(t*7)*max(.15,1-t/6)
    key(head,'rotation_euler',i);key(tailpivot,'rotation_euler',i)
# Linear interpolation for smooth continuous motion, camera cuts occur one frame apart.
for ob in [car,dog,head,tailpivot,cam,*legs,*wheels]:
    if ob.animation_data and ob.animation_data.action:
        for fc in ob.animation_data.action.fcurves:
            for kp in fc.keyframe_points:kp.interpolation='LINEAR'
if cam.data.animation_data:
    for fc in cam.data.animation_data.action.fcurves:
        for kp in fc.keyframe_points:kp.interpolation='LINEAR'
os.makedirs('out',exist_ok=True);os.makedirs('frames',exist_ok=True)
s.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('out/dog_pilot.blend'))
# Native Blender render, not scaled image motion.
bpy.ops.render.render(animation=True)
