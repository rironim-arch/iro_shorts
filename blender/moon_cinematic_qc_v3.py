import bpy,math,os,random
from mathutils import Vector
from math import sin,cos,pi
random.seed(18)
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
s=bpy.context.scene
s.render.engine='BLENDER_EEVEE_NEXT' if bpy.app.version>=(4,2,0) else 'BLENDER_EEVEE'
s.eevee.taa_render_samples=int(os.getenv('IRO_SAMPLES','16'))
if os.getenv('IRO_CYCLES'):
 s.render.engine='CYCLES';s.cycles.samples=16;s.cycles.use_denoising=False
if bpy.app.version<(4,2,0):s.eevee.use_gtao=True
s.render.resolution_x=int(os.getenv('IRO_W','540'));s.render.resolution_y=int(os.getenv('IRO_H','960'));s.render.resolution_percentage=100;s.render.fps=24;s.frame_start=1;s.frame_end=120
s.render.image_settings.file_format='PNG'
s.view_settings.view_transform='AgX' if bpy.app.version>=(4,0,0) else 'Filmic'
s.world.use_nodes=True
nt=s.world.node_tree;bg=nt.nodes.get('Background');env=nt.nodes.new('ShaderNodeTexEnvironment');env.image=bpy.data.images.load(os.path.abspath('shanghai8k.hdr'));mapping=nt.nodes.new('ShaderNodeMapping');tc=nt.nodes.new('ShaderNodeTexCoord')
nt.links.new(tc.outputs['Generated'] if 'Generated' in tc.outputs else tc.outputs['Normal'],mapping.inputs['Vector']);nt.links.new(mapping.outputs['Vector'],env.inputs['Vector']);nt.links.new(env.outputs['Color'],bg.inputs[0]);bg.inputs[1].default_value=.43
mapping.inputs['Rotation'].default_value[2]=float(os.getenv('IRO_HDR_ROT','3.9'))
def mat(n,base,rough=.5,metal=0,emit=0,noise=0):
 m=bpy.data.materials.new(n);m.use_nodes=True;nt=m.node_tree;p=nt.nodes['Principled BSDF'];p.inputs['Base Color'].default_value=(*base,1);p.inputs['Roughness'].default_value=rough;p.inputs['Metallic'].default_value=metal;p.inputs['Emission Color'].default_value=(*base,1);p.inputs['Emission Strength'].default_value=emit
 if noise:
  tx=nt.nodes.new('ShaderNodeTexNoise');tx.inputs['Scale'].default_value=36;tx.inputs['Detail'].default_value=4
  bump=nt.nodes.new('ShaderNodeBump');bump.inputs['Strength'].default_value=noise;bump.inputs['Distance'].default_value=.04
  nt.links.new(tx.outputs['Fac'],bump.inputs['Height']);nt.links.new(bump.outputs['Normal'],p.inputs['Normal'])
 return m
def cube(n,loc,scale,m,bevel=.015):
 bpy.ops.mesh.primitive_cube_add(size=1,location=loc);o=bpy.context.object;o.name=n;o.dimensions=scale;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);o.data.materials.append(m)
 if bevel:
  q=o.modifiers.new('soft edge','BEVEL');q.width=bevel;q.segments=3;o.modifiers.new('normals','WEIGHTED_NORMAL')
 return o
def sphere(n,loc,scale,m):
 bpy.ops.mesh.primitive_uv_sphere_add(segments=96,ring_count=64,radius=1,location=loc);o=bpy.context.object;o.name=n;o.scale=scale;o.data.materials.append(m);[setattr(f,'use_smooth',True) for f in o.data.polygons];return o
def lamp(kind,loc,energy,color,size=1,target=(0,0,0)):
 bpy.ops.object.light_add(type=kind,location=loc);o=bpy.context.object;o.data.energy=energy;o.data.color=color
 if kind=='AREA':o.data.shape='DISK';o.data.size=size;o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
 if kind=='POINT':o.data.shadow_soft_size=size
 return o
def aim(cam,target):cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler()
def model(n,loc,height,rot=0):
 from mathutils import Matrix
 path=os.path.abspath('models/'+n+'/'+n+'_1k.gltf')
 assert os.path.exists(path),path
 before=set(bpy.data.objects);bpy.ops.import_scene.gltf(filepath=path);objects=set(bpy.data.objects)-before
 meshes=[o for o in objects if o.type=='MESH']
 assert meshes,n
 bpy.context.view_layer.update()
 vs=[o.matrix_world @ Vector(v) for o in meshes for v in o.bound_box]
 lo=Vector([min(v[i] for v in vs) for i in range(3)]);hi=Vector([max(v[i] for v in vs) for i in range(3)])
 root=bpy.data.objects.new(n+' placement',None);s.collection.objects.link(root)
 pivot=Vector(((lo.x+hi.x)/2,(lo.y+hi.y)/2,lo.z));scale=height/(hi.z-lo.z)
 for o in objects:
  if not o.parent or o.parent not in objects:
   matrix=o.matrix_world.copy();o.parent=root;o.matrix_world=matrix
 root.matrix_world=Matrix.Translation(Vector(loc)) @ Matrix.Rotation(rot,4,'Z') @ Matrix.Scale(scale,4) @ Matrix.Translation(-pivot)
 return root
def anim(o,path,a,b):
 setattr(o,path,a);o.keyframe_insert(data_path=path,frame=1);setattr(o,path,b);o.keyframe_insert(data_path=path,frame=120)
steel=mat('window anodized charcoal',(.035,.047,.06),.28,.65)
plaster=mat('warm gray plaster',(.29,.26,.23),.85,noise=.18)
wood=mat('walnut wood',(.15,.079,.037),.38,noise=.28)
concrete=mat('weathered concrete',(.13,.145,.16),.73,noise=.4)
black=mat('black fabric',(.025,.028,.032),.8,noise=.1)
curtain=mat('linen curtains',(.19,.22,.24),.88,noise=.22)
# Moon: a real spherical surface at an effectively infinite background distance.
mm=bpy.data.materials.new('NASA LRO 4096 color');mm.use_nodes=True;nt=mm.node_tree
tx=nt.nodes.new('ShaderNodeTexImage');tx.image=bpy.data.images.load(os.path.abspath('moon_new.tif'));tx.interpolation='Linear'
bs=nt.nodes.get('Principled BSDF');nt.links.new(tx.outputs['Color'],bs.inputs['Base Color']);nt.links.new(tx.outputs['Color'],bs.inputs['Emission Color']);bs.inputs['Emission Strength'].default_value=.55;bs.inputs['Roughness'].default_value=1
# surface texture self-lit to represent full moon. Distance scale represents angle, not physical scene units.
moon=sphere('Moon',(-120,3600,2000),(1,1,1),mm)
moon.rotation_euler=(math.atan2(2000,3600),0,0)
# explicit UV mapping centered on visible near side
uv=moon.data.uv_layers.active.data
for f in moon.data.polygons:
 vals=[]
 for li in f.loop_indices:
  v=moon.data.vertices[moon.data.loops[li].vertex_index].co
  vals.append((.5+math.atan2(v.x,-v.y)/(2*pi),.5+math.asin(max(-1,min(1,v.z)))/pi))
 if max(q[0] for q in vals)-min(q[0] for q in vals)>.5: vals=[(u+1 if u<.5 else u,v) for u,v in vals]
 for li,q in zip(f.loop_indices,vals):uv[li].uv=q
stage=int(os.getenv('IRO_STAGE','0'))
# angular radius as seen from facing surface; moon at distant scene-space position
d0,d1=[(70000,50000),(50000,30000),(30000,18000)][stage]
D=Vector(moon.location).length
r0=D*math.tan(math.asin(1737.4/(d0-6371)));r1=D*math.tan(math.asin(1737.4/(d1-6371)))
anim(moon,'scale',(r0,)*3,(r1,)*3)
if stage==0:
 # genuine foreground geometry with parallax: apartment full-height opening, warm lamp, wood floor, radiator and folded linen.
 cube('floor',(0,-2,-.08),(6,6,.16),wood)
 for i in range(-14,15):
  cube('plank seam',(i*.2,-2,.003),(.009,5.8,.005),black,0)
 cube('wall left',(-2.35,.1,1.5),(1.7,.24,3),plaster);cube('wall right',(2.35,.1,1.5),(1.7,.24,3),plaster)
 cube('header',(0,.1,3.2),(3.0,.24,.27),plaster);cube('sill',(0,-.17,.44),(3.2,.80,.15),wood)
 for x in [-1.48,1.48]:cube('vertical jamb',(x,.0,1.65),(.075,.18,2.47),steel)
 for z in [.54,3.08]:cube('horizontal frame',(0,.01,z),(3,.18,.08),steel)
 cube('ceiling',(0,-2.25,3.40),(6,5,.12),plaster)
 # partially open curtain meshes; cloth waves physically modeled, not a flat plane
 for sign in [-1,1]:
  vs=[];fs=[];nx=40;nz=36
  for iz in range(nz+1):
   z=.15+2.69*iz/nz
   for ix in range(nx+1):
    u=ix/nx;x=sign*(1.27+.78*u);y=-.28+.10*sin(9*pi*u+.8*z)+.025*sin(3*z)
    vs.append((x,y,z))
  for iz in range(nz):
   for ix in range(nx):
    k=iz*(nx+1)+ix;fs.append((k,k+1,k+nx+2,k+nx+1))
  m=bpy.data.meshes.new('curtain');m.from_pydata(vs,[],fs);m.update();o=bpy.data.objects.new('folded curtain',m);s.collection.objects.link(o);o.data.materials.append(curtain)
  for f in m.polygons:f.use_smooth=True
  q=o.modifiers.new('cloth thickness','SOLIDIFY');q.thickness=.007
 # Small real-world scanned asset establishes foreground depth and parallax.
 model('potted_plant_01',(.46,-.12,.52),.85,-.28)
 # radiator under sill, balcony visible through window
 for i in range(16):cube('radiator fin',(-1.1+i*.14,-.19,.23),(.10,.086,.38),steel,.012)
 lamp('AREA',(-2,-3,2.8),125,(1,.57,.26),2,(0,0,1))
 camera_start=(.30,-1.72,1.58);camera_end=(.05,-1.28,1.68);target=(0,10,4.2);lens=24
else:
 # waterfront foreground: railing and pavement with actual water geometry motion obscuring lower rail.
 cube('promenade base',(0,14,-.20),(45,45,.4),concrete)
 for x in range(-7,8):
  cube('drain channel',(x*1.0,6,.006),(.012,12,.01),black,0)
 for x in range(-8,9,2):cube('steel railing post',(x,9,.53),(.08,.10,1.1),steel)
 for z in [.35,.71,1.03]:cube('railing',(0,9,z),(17,.07,.075),steel)
 model('street_lamp_01',(-1.8,6.2,0),3.8,.12)
 lamp('POINT',(-1.8,6.2,3.25),115,(1,.72,.32),.28)
 for x in [-4,4]:
  cube('bollard',(x,3,.38),(.23,.23,.76),steel,.04)
  cube('reflective cap',(x,3,.73),(.24,.24,.06),mat('reflector '+str(x),(.8,.6,.2),.25,.5,.25))
 lamp('AREA',(-3,4,4),380,(.33,.55,1),4,(0,6,0));lamp('AREA',(5,-2,3),250,(1,.48,.17),2,(0,5,0))
 wm=mat('flood water with wind chop',(.028,.057,.079),.26,.25,0,.35)
 nt=wm.node_tree;pr=nt.nodes.get('Principled BSDF');pr.inputs['IOR'].default_value=1.333
 # fine surface chop, broad foam-like turbulence
 tc=nt.nodes.new('ShaderNodeTexCoord');tn=nt.nodes.new('ShaderNodeTexNoise');tn.inputs['Scale'].default_value=4.8;tn.inputs['Detail'].default_value=6;nt.links.new(tc.outputs['Object'],tn.inputs['Vector'])
 bump=nt.nodes.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.27;bump.inputs['Distance'].default_value=.10;nt.links.new(tn.outputs['Fac'],bump.inputs['Height']);nt.links.new(bump.outputs['Normal'],pr.inputs['Normal'])
 far=cube('distant flood continuation',(0,120,-.35),(300,300,.02),wm,0)
 anim(far,'location',(0,120,-.27 if stage==1 else .42),(0,120,.66 if stage==1 else 1.26))
 # wave surface, not cube. frame-invariant topology with moving phase through shape keys.
 n=100;vs=[];fs=[]
 for j in range(n+1):
  for i in range(n+1):
   x=-25+50*i/n;y=-18+65*j/n;vs.append((x,y,0))
 for j in range(n):
  for i in range(n):
   k=j*(n+1)+i;fs.append((k,k+1,k+n+2,k+n+1))
 mesh=bpy.data.meshes.new('water mesh');mesh.from_pydata(vs,[],fs);mesh.update();o=bpy.data.objects.new('moving flood surface',mesh);s.collection.objects.link(o);o.data.materials.append(wm)
 for f in mesh.polygons:f.use_smooth=True
 base=o.shape_key_add(name='Basis')
 for m,phase in enumerate([0,pi/2,pi,3*pi/2,2*pi]):
  k=o.shape_key_add(name='wave phase '+str(m))
  for v,(x,y,z) in zip(k.data,vs):v.co.z=.07*sin(x*1.5+y*.43+phase)+.032*sin(y*2.7-x*.9-phase)+.09*sin(.35*y+phase*.7)
  f=1+m*29;k.value=1;k.keyframe_insert(data_path='value',frame=f);k.value=0
  if f>1:k.keyframe_insert(data_path='value',frame=f-29)
  if f<120:k.keyframe_insert(data_path='value',frame=min(f+29,120))
 anim(o,'location',(0,0,-.14 if stage==1 else .55),(0,0,.8 if stage==1 else 1.40))
 camera_start=(.4,-2,1.66 if stage==1 else 2.45);camera_end=(-.2,-.9,1.68 if stage==1 else 2.6);target=(0,14,7.4);lens=28
bpy.ops.object.camera_add(location=camera_start);cam=bpy.context.object;s.camera=cam;cam.data.lens=lens;cam.data.clip_end=10000
aim(cam,target);cam.keyframe_insert(data_path='rotation_euler',frame=1);anim(cam,'location',camera_start,camera_end);aim(cam,target);cam.keyframe_insert(data_path='rotation_euler',frame=120)
# mild light glow via compositor, not burned out.
s.use_nodes=True;nt=s.node_tree;nt.nodes.clear();rl=nt.nodes.new('CompositorNodeRLayers');g=nt.nodes.new('CompositorNodeGlare');g.glare_type='FOG_GLOW';g.threshold=1.5;g.quality='HIGH';g.size=7;co=nt.nodes.new('CompositorNodeComposite');nt.links.new(rl.outputs['Image'],g.inputs['Image']);nt.links.new(g.outputs['Image'],co.inputs['Image'])
if os.getenv('IRO_FRAME'):
 s.frame_set(int(os.getenv('IRO_FRAME')));s.render.filepath=os.path.abspath('v3_'+str(stage)+'_'+os.getenv('IRO_FRAME')+'.png');bpy.ops.render.render(write_still=True)
else:
 count=int(os.getenv('IRO_FRAMES','120'));out='frames_'+str(stage);os.makedirs(out,exist_ok=True)
 for i in range(count):
  s.frame_set(1+(i*119/(count-1) if count>1 else 0).__round__());s.render.filepath=os.path.abspath(out+'/f_%04d.png'%(i+1));bpy.ops.render.render(write_still=True)
