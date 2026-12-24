import bpy, math, random, os
from mathutils import Vector
random.seed(42)
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
s=bpy.context.scene;s.render.engine='BLENDER_EEVEE';s.eevee.taa_render_samples=16;s.eevee.use_gtao=True;s.eevee.use_bloom=True
s.render.resolution_x=720;s.render.resolution_y=1280;s.render.resolution_percentage=100;s.render.fps=24;s.frame_end=120
s.world.use_nodes=True;s.world.node_tree.nodes['Background'].inputs[0].default_value=(.035,.055,.11,1)
s.world.node_tree.nodes['Background'].inputs[1].default_value=.25
def mat(n,c,r=.5,e=0):
 m=bpy.data.materials.new(n);m.use_nodes=True;p=m.node_tree.nodes['Principled BSDF'];p.inputs['Base Color'].default_value=(*c,1);p.inputs['Roughness'].default_value=r;p.inputs['Emission Color'].default_value=(*c,1);p.inputs['Emission Strength'].default_value=e;return m
def box(n,l,d,m,bevel=0):
 bpy.ops.mesh.primitive_cube_add(size=1,location=l);o=bpy.context.object;o.name=n;o.dimensions=d;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);o.data.materials.append(m)
 if bevel:
  b=o.modifiers.new('edge highlights','BEVEL');b.width=bevel;b.segments=2;o.modifiers.new('normals','WEIGHTED_NORMAL')
 return o
wall=mat('plaster',(.22,.23,.25));wood=mat('walnut',(.16,.085,.045),.35);metal=mat('window aluminum',(.035,.04,.05),.24)
concrete=mat('city facade',(.075,.09,.12));warm=mat('lit apartment',(.85,.49,.19),.4,3);cool=mat('cool apartment',(.32,.56,.8),.4,2)
box('floor',(0,-3,-.15),(10,8,.3),wood);box('ceiling',(0,-3,3.1),(10,8,.2),wall)
for x in [-4.5,4.5]:box('side wall',(x,-3,1.5),(.25,8,3),wall)
box('window sill',(0,0,.55),(9,.65,.18),wood,.035)
for x in [-4.3,-1.45,1.45,4.3]:box('window mullion',(x,0,1.8),(.10,.15,2.5),metal,.015)
for z in [.65,3]:box('window rail',(0,0,z),(8.7,.15,.10),metal,.015)
box('sofa base',(-3,-2,.35),(2.6,1.1,.55),wall,.12);box('sofa back',(-3,-2.5,.85),(2.6,.3,.8),wall,.12)
box('table',(2,-1.5,.6),(1.2,.8,.09),wood,.035)
for x in [-.5,.5]:
 for y in [-.3,.3]:box('table leg',(2+x,-1.5+y,.3),(.07,.07,.6),metal)
for i in range(65):
 x=random.uniform(-65,65);y=random.uniform(18,110);h=random.uniform(5,24);w=random.uniform(3,7)
 box('tower',(x,y,-25+h/2),(w,5,h),concrete)
 for z in range(1,int(h),3):
  for dx in [-.28,.0,.28]:
   if random.random()<.6:box('window',(x+dx*w,y-2.51,-25+z),(.48,.025,.85),random.choice([warm,cool]))
m=mat('moon',(.55,.55,.53),.95,.5);nt=m.node_tree;p=nt.nodes['Principled BSDF'];n=nt.nodes.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=9;n.inputs['Detail'].default_value=5
r=nt.nodes.new('ShaderNodeValToRGB');r.color_ramp.elements[0].position=.22;r.color_ramp.elements[0].color=(.08,.09,.11,1);r.color_ramp.elements[1].position=.8;r.color_ramp.elements[1].color=(.78,.76,.71,1)
nt.links.new(n.outputs['Fac'],r.inputs[0]);nt.links.new(r.outputs[0],p.inputs['Base Color']);nt.links.new(r.outputs[0],p.inputs['Emission Color'])
b=nt.nodes.new('ShaderNodeBump');b.inputs['Strength'].default_value=.32;nt.links.new(n.outputs['Fac'],b.inputs['Height']);nt.links.new(b.outputs[0],p.inputs['Normal'])
bpy.ops.mesh.primitive_uv_sphere_add(segments=96,ring_count=48,radius=9,location=(0,110,21));moon=bpy.context.object;moon.data.materials.append(m)
for poly in moon.data.polygons:poly.use_smooth=True
moon.scale=(.7,)*3;moon.keyframe_insert(data_path='scale',frame=1);moon.scale=(1.25,)*3;moon.keyframe_insert(data_path='scale',frame=120)
def aim(o,p):o.rotation_euler=(Vector(p)-o.location).to_track_quat('-Z','Y').to_euler()
def light(l,power,c,target,size):
 bpy.ops.object.light_add(type='AREA',location=l);o=bpy.context.object;o.data.energy=power;o.data.color=c;o.data.size=size;aim(o,target)
light((0,4,6),500,(.48,.65,1),(0,-3,0),5);light((-3,-4,2.8),70,(1,.6,.3),(0,0,0),2)
bpy.ops.object.camera_add(location=(.3,-5.5,1.65));cam=bpy.context.object;s.camera=cam;cam.data.lens=28;aim(cam,(0,40,6));cam.keyframe_insert(data_path='location',frame=1);cam.keyframe_insert(data_path='rotation_euler',frame=1)
cam.location=(.05,-2.5,1.7);aim(cam,(0,45,8));cam.keyframe_insert(data_path='location',frame=120);cam.keyframe_insert(data_path='rotation_euler',frame=120)
s.render.image_settings.file_format='PNG';s.render.filepath=os.path.abspath('frames/f_');os.makedirs('frames',exist_ok=True);bpy.ops.render.render(animation=True)
