import bpy,math,os,random
from mathutils import Vector
from math import sin,cos,pi
random.seed(18)
stage=int(os.getenv('IRO_STAGE','0'))
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
s=bpy.context.scene
s.render.engine='BLENDER_EEVEE_NEXT' if bpy.app.version>=(4,2,0) else 'BLENDER_EEVEE'
s.eevee.taa_render_samples=int(os.getenv('IRO_SAMPLES','12'))
if os.getenv('IRO_CYCLES'):
 s.render.engine='CYCLES';s.cycles.samples=16;s.cycles.use_denoising=False
if bpy.app.version<(4,2,0):s.eevee.use_gtao=True
s.render.resolution_x=int(os.getenv('IRO_W','1080'));s.render.resolution_y=int(os.getenv('IRO_H','1920'));s.render.resolution_percentage=100;s.render.fps=24;s.frame_start=1;s.frame_end=120
s.render.image_settings.file_format='PNG'
s.view_settings.view_transform='AgX' if bpy.app.version>=(4,0,0) else 'Filmic'
s.world.use_nodes=True
nt=s.world.node_tree;bg=nt.nodes.get('Background');env=nt.nodes.new('ShaderNodeTexEnvironment');env.image=bpy.data.images.load(os.path.abspath('shanghai8k.hdr' if stage in [0,1,2,7] else 'shanghai.hdr'));mapping=nt.nodes.new('ShaderNodeMapping');tc=nt.nodes.new('ShaderNodeTexCoord')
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
 if kind=='SUN':o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
 return o
def aim(cam,target):cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler()
def model(n,loc,height,rot=0):
 from mathutils import Matrix
 path=os.path.abspath('models/car_concept/CarConcept.glb' if n=='car_concept' else 'models/'+n+'/'+n+'_1k.gltf')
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
 if n=='car_concept':
  for o in meshes:
   if 'License Plate' in o.name or 'Emblem' in o.name:o.hide_render=True
   for sl in o.material_slots:
    if sl.material and 'Tireside' in sl.material.name:sl.material=mat('unbranded tire rubber',(.015,.015,.015),.78)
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
d0,d1=[(384400,360000),(360000,200000),(200000,100000),(100000,70000),(70000,50000),(50000,30000),(30000,18000),(18000,18000),(18000,18000)][stage]
D=Vector(moon.location).length
r0=D*math.tan(math.asin(1737.4/(d0-6371)));r1=D*math.tan(math.asin(1737.4/(d1-6371)))
anim(moon,'scale',(r0,)*3,(r1,)*3)
# Distinct 3D locations; only the far city panorama is reused across waterfront continuity.
from mathutils import Matrix
DURATION_FRAMES=[235,242,224,211,251,233,206,229,329]
font_path=next((p for p in ['/usr/share/fonts/truetype/nanum/NanumGothic.ttf','/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'] if os.path.isfile(p)),None)
font=bpy.data.fonts.load(font_path) if font_path else None
white=mat('chalk white',(.85,.88,.90),.55,emit=.12);warm=mat('amber practical',(.95,.56,.19),.3,emit=4);red=mat('red emergency lamp',(.68,.035,.02),.32,emit=2)
asphalt=mat('rain wet asphalt',(.038,.045,.053),.51,noise=.27);line=mat('worn road marking',(.69,.68,.57),.8,noise=.15)
def flattext(name,string,loc,size,m,rot=(pi/2,0,0)):
 cu=bpy.data.curves.new(name,'FONT');cu.body=string;cu.size=size;cu.align_x='CENTER';cu.align_y='CENTER'
 if font:cu.font=font
 o=bpy.data.objects.new(name,cu);s.collection.objects.link(o);o.location=loc;o.rotation_euler=rot;o.data.materials.append(m);return o
def keyat(o,path,value,f):
 setattr(o,path,value);o.keyframe_insert(data_path=path,frame=f)
def clone(root,loc,rot=0,scale=1):
 from mathutils import Matrix
 def cp(o,parent):
  n=o.copy();n.data=o.data;s.collection.objects.link(n);n.parent=parent;n.matrix_parent_inverse=o.matrix_parent_inverse.copy();n.matrix_basis=o.matrix_basis.copy()
  for ch in o.children:cp(ch,n)
  return n
 n=cp(root,None)
 orig=root.matrix_world.copy();n.matrix_world=Matrix.Translation(Vector(loc))@Matrix.Rotation(rot,4,'Z')@Matrix.Scale(scale,4)@Matrix.Translation(-root.location)@orig
 return n
def shell_room(width=7,length=16,height=3.7):
 cube('room floor',(0,length/2-4,-.11),(width,length,.22),concrete)
 cube('wall left',(-width/2,length/2-4,height/2),(.18,length,height),plaster)
 cube('wall right',(width/2,length/2-4,height/2),(.18,length,height),plaster)
 cube('ceiling',(0,length/2-4,height),(width,length,.16),plaster)
 for x in [-width/2+.1,width/2-.1]:cube('baseboard',(x,length/2-4,.10),(.06,length,.18),steel)
 for y in range(-3,int(length)-4,2):cube('concrete floor seam',(0,y,.001),(width,.013,.009),black,0)
def sky_dark():
 # Real distant HDR provides ambient reflections; a dark sky is used for enclosed/space shots.
 bg.inputs[1].default_value=.016
def rail_and_pavement():
 cube('promenade base',(0,14,-.20),(45,45,.4),concrete)
 for x in range(-7,8):cube('drain channel',(x,6,.006),(.012,12,.01),black,0)
 for x in range(-8,9,2):cube('steel railing post',(x,9,.53),(.08,.10,1.1),steel)
 for z in [.35,.71,1.03]:cube('railing',(0,9,z),(17,.07,.075),steel)
 model('street_lamp_01',(-1.8,6.2,0),3.8,.12)
 lamp('POINT',(-1.8,6.2,3.25),85,(1,.72,.32),.28)
 for x in [-4,4]:cube('bollard',(x,3,.38),(.23,.23,.76),steel,.04)
 lamp('AREA',(-3,4,4),330,(.33,.55,1),4,(0,6,0));lamp('AREA',(5,-2,3),175,(1,.48,.17),2,(0,5,0))
def flood(start,end):
 wm=mat('flood water, moving chop',(.019,.042,.051),.21,.15,0,.20)
 nt=wm.node_tree;pr=nt.nodes.get('Principled BSDF');pr.inputs['IOR'].default_value=1.333
 tc=nt.nodes.new('ShaderNodeTexCoord');tn=nt.nodes.new('ShaderNodeTexNoise');tn.inputs['Scale'].default_value=4.8;tn.inputs['Detail'].default_value=6;nt.links.new(tc.outputs['Object'],tn.inputs['Vector'])
 bump=nt.nodes.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.38;bump.inputs['Distance'].default_value=.10;nt.links.new(tn.outputs['Fac'],bump.inputs['Height']);nt.links.new(bump.outputs['Normal'],pr.inputs['Normal'])
 # camera-visible near surface and wide horizon extension, both rise together.
 far=cube('distant flood continuation',(0,140,start-.30),(500,400,.02),wm,0);anim(far,'location',(0,140,start-.22),(0,140,end-.22))
 n=112;vs=[];fs=[]
 for j in range(n+1):
  for i in range(n+1):
   x=-28+56*i/n;y=-16+80*j/n;vs.append((x,y,0))
 for j in range(n):
  for i in range(n):
   k=j*(n+1)+i;fs.append((k,k+1,k+n+2,k+n+1))
 mesh=bpy.data.meshes.new('wave geometry');mesh.from_pydata(vs,[],fs);mesh.update();o=bpy.data.objects.new('rising flood surface',mesh);s.collection.objects.link(o);o.data.materials.append(wm)
 for f in mesh.polygons:f.use_smooth=True
 o.shape_key_add(name='Basis')
 for m,phase in enumerate([0,pi/2,pi,3*pi/2,2*pi]):
  k=o.shape_key_add(name='wave '+str(m))
  for v,(x,y,z) in zip(k.data,vs):v.co.z=.10*sin(x*1.45+y*.43+phase)+.055*sin(y*2.1-x*.9-phase)+.13*sin(.35*y+phase*.7)
  f=1+m*29;k.value=1;k.keyframe_insert(data_path='value',frame=f);k.value=0
  if f>1:k.keyframe_insert(data_path='value',frame=f-29)
  if f<120:k.keyframe_insert(data_path='value',frame=min(f+29,120))
 anim(o,'location',(0,0,start),(0,0,end))
 return o
def phone(alert=False):
 # Screen geometry in the foreground; it reveals the fictional notice, not a screenshot of a real alert.
 loc=Vector((.16,-.30,1.77)) if alert else Vector((.23,.30,1.72));r=bpy.data.objects.new('handheld phone rig',None);s.collection.objects.link(r);r.location=loc
 body=cube('phone frame',(0,0,0),(.23,.025,.43),steel,.012);body.parent=r;body.location=(0,0,0)
 screen=cube('phone display',(0,0,0),(.211,.004,.397),mat('screen glass',(.058,.08,.11),.23,emit=.8),.008);screen.parent=r;screen.location=(0,-.015,0)
 if alert:
  panel=cube('emergency banner',(0,0,0),(.198,.002,.17),mat('screen paper',(.66,.68,.67),.7,emit=.7),.005);panel.parent=r;panel.location=(0,-.018,.055)
  for msg,z,size,m in [('긴급재난문자',.105,.033,red),('해안 침수 위험',.052,.030,black),('안전한 곳으로 대피',.006,.025,black),('가상 시나리오',-.12,.024,white)]:
   t=flattext('phone text',msg,(0,0,0),size,m);t.parent=r;t.location=(0,-.020,z)
 else:
  t=flattext('camera icon','●  사진 촬영',(0,0,0),.020,white);t.parent=r;t.location=(0,-.020,-.115)
 keyat(r,'location',(loc.x,loc.y-.70,.84),1);keyat(r,'location',(loc.x,loc.y-.30,loc.z-.10),72);keyat(r,'location',(loc.x-.04,loc.y,loc.z),120)
 return r
def earth_material():
 m=bpy.data.materials.new('Earth NASA VIIRS');m.use_nodes=True;nt=m.node_tree;p=nt.nodes.get('Principled BSDF');tx=nt.nodes.new('ShaderNodeTexImage');tx.image=bpy.data.images.load(os.path.abspath('earth2k.png'));nt.links.new(tx.outputs['Color'],p.inputs['Base Color']);nt.links.new(tx.outputs['Color'],p.inputs['Emission Color']);p.inputs['Emission Strength'].default_value=.12;p.inputs['Roughness'].default_value=.62;return m
def space_bg():
 # No city panorama in outer space. Dark sky with small emissive 3D stars.
 nt=s.world.node_tree;bg=nt.nodes.get('Background')
 for link in list(bg.inputs[0].links):nt.links.remove(link)
 bg.inputs[0].default_value=(.006,.010,.022,1);bg.inputs[1].default_value=.15
 sm=mat('distant stars',(.46,.65,1),.5,emit=1.7)
 # one mesh for small star points; no flicker or random cuts.
 v=[];faces=[]
 for i in range(430):
  u=random.uniform(-1,1);ang=random.random()*2*pi;r=150;v0=Vector((r*math.sqrt(1-u*u)*cos(ang),r*math.sqrt(1-u*u)*sin(ang),r*u))
  a=len(v);w=random.uniform(.025,.11);v.extend([v0+Vector((-w,0,0)),v0+Vector((w,0,0)),v0+Vector((0,0,w))]);faces.append((a,a+1,a+2))
 me=bpy.data.meshes.new('stars');me.from_pydata(v,[],faces);me.materials.append(sm);obj=bpy.data.objects.new('star field',me);s.collection.objects.link(obj)
def rock_mesh():
 bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2,radius=1);obj=bpy.context.object
 for v in obj.data.vertices:v.co*=random.uniform(.68,1.26)
 m=mat('lunar rock',(.23,.21,.19),.91,noise=.9);obj.data.materials.append(m);mesh=obj.data; bpy.data.objects.remove(obj,do_unlink=True);return mesh
def rock(mesh,loc,scale):
 o=bpy.data.objects.new('irregular lunar debris',mesh);s.collection.objects.link(o);o.location=loc;o.scale=scale;o.rotation_euler=(random.random()*pi,random.random()*pi,random.random()*pi);return o
def easy_car_mesh(root):
 # Preserve the high-quality exterior shape, fuse mesh geometry and remove costly unseen interior.
 objs=[o for o in root.children_recursive if o.type=='MESH' and (o.name.startswith('Body') or o.name.startswith('Wheel') or o.name.startswith('Axles')) and not o.hide_render]
 bpy.context.view_layer.update()
 coords=[o.matrix_world@Vector(v) for o in objs for v in o.bound_box]
 lo=Vector([min(v[i] for v in coords) for i in range(3)]);hi=Vector([max(v[i] for v in coords) for i in range(3)])
 pivot=Vector(((lo.x+hi.x)/2,(lo.y+hi.y)/2,lo.z))
 def center(name):
  o=next((x for x in objs if x.name.startswith(name)),None)
  return sum((o.matrix_world@Vector(v) for v in o.bound_box),Vector((0,0,0)))/8 if o else pivot.copy()
 direct=center('BodyHeadlights')-center('BodyTaillights')
 angle=math.atan2(direct.x,direct.y)
 rm=Matrix.Rotation(angle,3,'Z')
 paint=mat('gloss deep graphite car',(.047,.077,.105),.22,.64)
 glass=mat('dark window glass',(.025,.053,.067),.17,.22)
 rubber=mat('unbranded tire',(.012,.014,.014),.82)
 chrome=mat('alloy wheels',(.35,.38,.40),.28,.82)
 mats=[paint,glass,rubber,chrome,red,white]
 v=[];f=[];mi=[]
 for o in objs:
  k=len(v);v.extend([rm@(o.matrix_world@q.co-pivot) for q in o.data.vertices])
  for poly in o.data.polygons:
   f.append(tuple(k+i for i in poly.vertices))
   name=(o.material_slots[poly.material_index].material.name if poly.material_index<len(o.material_slots) and o.material_slots[poly.material_index].material else '').lower()
   if 'brakelight' in name or 'signallight' in name or 'taillight' in o.name.lower():m=4
   elif 'headlight' in name:m=5
   elif 'glass' in name or 'window' in o.name.lower():m=1
   elif 'tire' in name or 'gasket' in o.name.lower() or 'tread' in name:m=2
   elif 'rim' in name or 'mirror' in name or 'disc' in name or 'mechanical' in name:m=3
   else:m=0
   mi.append(m)
 me=bpy.data.meshes.new('fused realistic exterior');me.from_pydata(v,[],f);me.update()
 for m in mats:me.materials.append(m)
 for poly,i in zip(me.polygons,mi):poly.material_index=i;poly.use_smooth=True
 # remove all imported scene objects after harvesting visible mesh
 for o in list(root.children_recursive)[::-1]:
  if o.name in bpy.data.objects:bpy.data.objects.remove(o,do_unlink=True)
 bpy.data.objects.remove(root,do_unlink=True)
 return me
def car_group(mesh,loc,rot=0,variant=0):
 o=bpy.data.objects.new('evacuation vehicle',mesh);s.collection.objects.link(o);o.location=loc;o.rotation_euler.z=rot
 if variant:
  sl=o.material_slots[0];sl.link='OBJECT';sl.material=mat('car paint '+str(variant),[(.16,.045,.028),(.38,.39,.40),(.055,.065,.09)][variant%3],.26,.64)
 return o
# 0. A familiar window, the Moon still at normal apparent scale.
if stage==0:
 cube('floor',(0,-2,-.08),(6,6,.16),wood)
 for i in range(-14,15):cube('plank seam',(i*.2,-2,.003),(.009,5.8,.005),black,0)
 cube('wall left',(-2.35,.1,1.5),(1.7,.24,3),plaster);cube('wall right',(2.35,.1,1.5),(1.7,.24,3),plaster)
 cube('header',(0,.1,3.2),(3.0,.24,.27),plaster);cube('sill',(0,-.17,.44),(3.2,.80,.15),wood)
 for x in [-1.48,1.48]:cube('vertical jamb',(x,.0,1.65),(.075,.18,2.47),steel)
 for z in [.54,3.08]:cube('horizontal frame',(0,.01,z),(3,.18,.08),steel)
 cube('ceiling',(0,-2.25,3.40),(6,5,.12),plaster)
 model('potted_plant_01',(.46,-.12,.52),.85,-.28)
 for i in range(16):cube('radiator fin',(-1.1+i*.14,-.19,.23),(.10,.086,.38),steel,.012)
 lamp('AREA',(-2,-3,2.8),125,(1,.57,.26),2,(0,0,1))
 camera_start=(.30,-1.72,1.58);camera_end=(.05,-1.28,1.68);target=(0,10,4.2);lens=24
# 1. Riverside, phone filming and slight tidal rise.
elif stage==1:
 rail_and_pavement()
 flood(-.20,-.08)
 phone()
 camera_start=(0,-1.1,1.65);camera_end=(.15,-.3,1.7);target=(0,14,5.2);lens=31
# 2. Flooding, visible waterline and emergency message.
elif stage==2:
 rail_and_pavement();flood(-.16,1.23);phone(True)
 camera_start=(.35,-1.8,1.65);camera_end=(.03,-1.0,1.88);target=(0,14,4.3);lens=28
# 3. Evacuation highway as moving traffic packs together. Actual glTF car with branding removed.
elif stage==3:
 sky_dark()
 cube('wet elevated highway',(0,35,-.16),(13,105,.32),asphalt)
 for x in [-5.9,5.9]:cube('concrete barrier',(x,35,.43),(.35,105,.86),concrete)
 for y in range(-13,86,6):cube('lane stripes',(0,y,.008),(.10,2.8,.016),line,0)
 for x in [-5.2,5.2]:cube('road shoulder',(x,35,.01),(.10,100,.015),line,0)
 # Source at remote out-of-frustum location; clone preserves all mesh/material hierarchy.
 prototype=easy_car_mesh(model('car_concept',(0,-65,-3),1.33,0))
 # Imported asset forward axis inspected in local test; rotate rear toward camera if needed.
 for j in range(10):
  x=(-2.75,2.75)[j%2];y=5.8+(j//2)*8.0
  c=car_group(prototype,(x,y,0),0,j%3)
  # cars accelerate/decelerate by lane to build the jam
  a=c.location.copy();keyat(c,'location',a+Vector((0,-1.3 if j%3 else -3,0)),1);keyat(c,'location',a+Vector((0,1.05 if j%2 else .4,0)),120)
  lamp('POINT',(x,y-1.9,.65),8,(1,.04,.025),.22)
 for y in [4,23,43,63]:
  lamp('AREA',(5,y,6),340,(.56,.68,1),2,(0,y,0))
  cube('highway lamp post',(5.5,y,2.8),(.09,.09,5.6),steel)
  cube('lamp arm',(4.8,y,5.6),(1.5,.09,.09),steel)
  cube('light',(4.05,y,5.52),(.40,.2,.08),warm)
 lamp('AREA',(0,-3,3),160,(.65,.72,1),3,(0,15,0))
 cube('vehicle hood',(0,-2.0,.64),(2.2,2.5,.31),mat('hood metallic paint',(.045,.065,.08),.22,.65),.15)
 camera_start=(-.6,-2.05,1.47);camera_end=(-.6,-.8,1.48);target=(0,32,3.5);lens=32
# 4. Empty shelves as the power fails. Real scanned shelves and cartons.
elif stage==4:
 moon.hide_render=True;sky_dark();shell_room(5.1,18,3.5)
 cube('back wall',(0,13.82,1.75),(5.1,.22,3.5),plaster)
 shelf=model('steel_frame_shelves_02',(-1.7,0,0),2.35,pi/2)
 for side in [-1,1]:
  for row,y in enumerate([0,2.7,5.4,8.1,10.8]):
   if side==-1 and row==0:continue
   clone(shelf,(side*1.7,y,0),pi if side==1 else 0)
 box0=model('cardboard_box_01',(-.7,2.4,0),.30,.1)
 clone(box0,(1.1,5.4,0),.5);clone(box0,(-1.0,7.8,0),.8,.72)
 for y in [0,4,8,12]:
  tube=cube('fluorescent strip',(0,y,3.35),(1.8,.11,.06),white);l=lamp('AREA',(0,y,3.25),190,(.70,.84,1),1.4,(0,y,0))
  for f,power in [(1,190),(35,120),(39,0),(43,75),(48,0),(120,0)]:keyat(l.data,'energy',power,f)
  for f,em in [(1,.8),(35,.5),(39,0),(43,.3),(48,0),(120,0)]:keyat(tube.data.materials[0].node_tree.nodes.get('Principled BSDF').inputs['Emission Strength'],'default_value',em,f)
 lamp('AREA',(0,12,2.8),100,(.50,.72,1),3,(0,5,0))
 lamp('AREA',(.5,1.0,2.55),85,(.55,.70,1),2.0,(0,5,1))
 lamp('POINT',(0,6,2.5),35,(1,.16,.065),.19)
 # A few last cans and cartons, but most shelves are empty.
 for j in range(5):
  bpy.ops.mesh.primitive_cylinder_add(vertices=24,radius=.067,depth=.16,location=(-1.5,2.6+j*.19,.63));o=bpy.context.object;o.data.materials.append(steel)

 flattext('shop sign','식량 · 생수',(0,13.68,2.6),.24,white)
 camera_start=(-.28,-1.8,1.59);camera_end=(.40,3.0,1.61);target=(.1,9.5,1.55);lens=30
# 5. Shelter corridor, warm emergency lights and a door looking out into a huge lunar sky.
elif stage==5:
 sky_dark();shell_room(5.5,14,3.55)
 for link in list(bg.inputs[0].links):s.world.node_tree.links.remove(link)
 bg.inputs[0].default_value=(.012,.020,.043,1);bg.inputs[1].default_value=.32
 cube('exterior landing',(0,17,-.1),(8,14,.2),concrete)
 for x in [-3,3]:cube('exterior parapet',(x,17,.45),(.23,14,.9),concrete)
 moon.location=(0,3600,380);moon.rotation_euler.x=math.atan2(380,3600)
 D2=Vector(moon.location).length
 anim(moon,'scale',(D2*math.tan(math.asin(1737.4/(50000-6371))),)*3,(D2*math.tan(math.asin(1737.4/(30000-6371))),)*3)
 # End wall with a wide opening (the Moon outside remains real 3D).
 for x in [-2.0,2.0]:cube('end jamb',(x,9.85,1.78),(1.5,.25,3.55),plaster)
 cube('end lintel',(0,9.85,3.27),(2.6,.22,.55),plaster)
 bench=model('painted_wooden_bench',(-1.8,.5,0),.55,pi/2)
 for y in [2.8,5.2,7.1]:clone(bench,(-1.8,y,0));clone(bench,(1.8,y,0),pi)
 for y in [0,4,8]:
  lamp('AREA',(0,y,3.35),95,(1,.70,.35),1.4,(0,y,0))
  cube('emergency light',(0,y,3.39),(.24,.1,.08),red)
 lamp('AREA',(0,7.5,2.6),62,(.28,.55,1),2.5,(0,3.5,1))
 for side in [-1,1]:
  for y in [0,3.0,6.0]:
   cube('concrete support pier',(side*2.47,y,1.75),(.22,.38,3.5),concrete)
  cube('metal grab rail',(side*2.4,3,1.02),(.045,11,.05),steel)
 for y in [-1,1.5,4,6.5]:
  cube('floor direction mark',(0,y,.01),(.10,.65,.016),line,0)
  for side in [-1,1]:
   ob=cube('arrow tip',(side*.09,y+.30,.01),(.06,.25,.018),line,0);ob.rotation_euler.z=side*.65
 panel=cube('exit sign',(0,9.65,2.92),(.85,.08,.19),mat('green exit sign',(.018,.24,.16),.4,emit=1.1));flattext('exit text','대피소',(0,9.59,2.92),.13,white)
 camera_start=(.06,-2,1.58);camera_end=(.24,3.4,1.56);target=(0,11,2.4);lens=29
# 6. Orbital view of the Moon approaching Roche limit; possible, not prediction.
elif stage==6:
 space_bg();moon.hide_render=True
 em=earth_material();earth=sphere('Earth',(-3.8,3.4,-3.9),(6.2,6.2,6.2),em);earth.rotation_euler.z=.4;anim(earth,'rotation_euler',(0,0,.4),(0,0,.65))
 lm=sphere('distorted Moon',(2,6,2),(1.7,1.7,1.7),mm)
 anim(lm,'scale',(1.7,1.7,1.7),(2.12,1.65,1.55))
 mesh=rock_mesh()
 for j in range(28):
  ang=random.random()*2*pi;z=random.uniform(-1,1);v=Vector((cos(ang)*math.sqrt(1-z*z),sin(ang)*math.sqrt(1-z*z),z))
  loc=lm.location+v*1.71;o=rock(mesh,loc,(.07,.09,.10))
  keyat(o,'location',loc,1);keyat(o,'location',loc,62);keyat(o,'location',loc+v*random.uniform(.65,2),120)
 lamp('SUN',(0,-10,8),2.4,(1,.94,.82),1,(0,0,0))
 camera_start=(8,-19,9);camera_end=(6,-18,8);target=(0,4,-.2);lens=43
# 7. From ground, debris streaks and inundation. Vary camera and lighting from previous waterfront.
elif stage==7:
 moon.hide_render=True;rail_and_pavement();flood(.85,1.9);bg.inputs[1].default_value=.10
 # dark skyline under red/orange meteor light. Actual objects travel through the 3D sky.
 fire=mat('hot debris',(.95,.25,.045),.5,emit=6)
 trail=mat('meteor trail',(.88,.17,.03),.66,emit=2)
 for j in range(24):
  x=random.uniform(-160,160);y=random.uniform(600,900);z=random.uniform(80,450);start=Vector((x-70,y,z+120));end=Vector((x+50,y-60,z-80))
  head=sphere('meteor head',start,(1.2,1.2,1.2),fire);f0=random.randint(1,85);f1=f0+random.randint(19,43)
  keyat(head,'location',start,f0);keyat(head,'location',end,min(120,f1));keyat(head,'scale',(0.,0.,0.),max(0,f0-1));keyat(head,'scale',(1.2,1.2,1.2),f0);keyat(head,'scale',(0.,0.,0.),min(121,f1+1))
  # Elongated physical emission path that follows the debris.
  bpy.ops.mesh.primitive_cone_add(vertices=10,radius1=0,radius2=1.2,depth=22);t=bpy.context.object;t.name='meteor emission wake';t.data.materials.append(trail);t.rotation_euler=(end-start).to_track_quat('Z','Y').to_euler();t.parent=head;t.location=Vector((0,0,0))-(end-start).normalized()*10
 lamp('AREA',(-3,5,5),270,(1,.25,.055),4,(0,4,0))
 camera_start=(1.6,-2.4,2.42);camera_end=(.45,-1.2,2.58);target=(0,25,12);lens=24
# 8. Orbital ring possibility: a genuine mesh disk made of individually placed irregular fragments.
else:
 space_bg();moon.hide_render=True
 earth=sphere('Earth',(0,0,0),(4.0,4.0,4.0),earth_material());anim(earth,'rotation_euler',(0,.1,-.4),(0,.1,.35))
 # rings lie in tilted plane; no solid flat board.
 mesh=rock_mesh()
 tilt=Matrix.Rotation(math.radians(12),4,'X')
 ring=bpy.data.objects.new('unbound debris ring',None);s.collection.objects.link(ring)
 vs=[];fs=[];template=[v.co.copy() for v in mesh.vertices];templatefaces=[tuple(q.vertices) for q in mesh.polygons]
 for j in range(2200):
  ang=random.random()*2*pi;rad=random.choice([random.uniform(5.0,5.8),random.uniform(6.0,7.1),random.uniform(7.5,8.5)])
  loc=tilt@Vector((rad*cos(ang),rad*sin(ang),random.uniform(-.07,.07)));a=random.uniform(.009,.045)
  k=len(vs);vs.extend([loc+Vector((v.x*a,v.y*a*random.uniform(.65,1.4),v.z*a*.84)) for v in template]);fs.extend([tuple(k+x for x in q) for q in templatefaces])
 me=bpy.data.meshes.new('thousand irregular fragments');me.from_pydata(vs,[],fs);me.update();me.materials.append(mesh.materials[0]);o=bpy.data.objects.new('real ring fragments',me);s.collection.objects.link(o);o.parent=ring
 anim(ring,'rotation_euler',(0,0,0),(0,0,.24))
 # faint fine debris bands as real annulus mesh, no artificial Saturn-like opaque solid plate.
 for j,(r0,r1) in enumerate([(5.05,5.75),(6.05,7.05),(7.52,8.38)]):
  vs=[];fs=[];n=180
  for i in range(n):
   a=i*2*pi/n;vs.extend([tilt@Vector((r0*cos(a),r0*sin(a),0)),tilt@Vector((r1*cos(a),r1*sin(a),0))])
  for i in range(n):fs.append((2*i,2*i+1,2*((i+1)%n)+1,2*((i+1)%n)))
  m=bpy.data.meshes.new('dust annulus');m.from_pydata(vs,[],fs);m.update()
  rm=mat('thin dusty ring '+str(j),(.30,.26,.20),.95,emit=.06);nt=rm.node_tree;pr=nt.nodes['Principled BSDF'];pr.inputs['Alpha'].default_value=.16
  if bpy.app.version<(4,2,0):rm.blend_method='BLEND'
  m.materials.append(rm);o=bpy.data.objects.new('diffuse dust band',m);s.collection.objects.link(o);o.parent=ring
 lamp('SUN',(1,-10,9),2.7,(1,.93,.79),1,(0,0,0));lamp('AREA',(-6,-10,3),1700,(.25,.45,1),7,(0,0,0))
 camera_start=(7,-21,11);camera_end=(5,-20,8);target=(0,0,0);lens=41
# Human-height camera moves; actual scene-space changes are rendered on every frame.
bpy.ops.object.camera_add(location=camera_start);cam=bpy.context.object;s.camera=cam;cam.data.lens=lens;cam.data.clip_end=10000
aim(cam,target);cam.keyframe_insert(data_path='rotation_euler',frame=1);anim(cam,'location',camera_start,camera_end);aim(cam,target);cam.keyframe_insert(data_path='rotation_euler',frame=120)
s.use_nodes=True;nt=s.node_tree;nt.nodes.clear();rl=nt.nodes.new('CompositorNodeRLayers');g=nt.nodes.new('CompositorNodeGlare');g.glare_type='FOG_GLOW';g.threshold=1.6;g.quality='HIGH';g.size=7;co=nt.nodes.new('CompositorNodeComposite');nt.links.new(rl.outputs['Image'],g.inputs['Image']);nt.links.new(g.outputs['Image'],co.inputs['Image'])
if os.getenv('IRO_FRAME'):
 s.frame_set(int(os.getenv('IRO_FRAME')));s.render.filepath=os.path.abspath('fulltest_%d_%s.png'%(stage,os.getenv('IRO_FRAME')));bpy.ops.render.render(write_still=True)
else:
 count=int(os.getenv('IRO_TEST_FRAMES',DURATION_FRAMES[stage]));out='frames_'+str(stage);os.makedirs(out,exist_ok=True)
 factor=(count-1)/119
 for act in bpy.data.actions:
  for fc in act.fcurves:
   for k in fc.keyframe_points:
    k.co.x=1+(k.co.x-1)*factor;k.handle_left.x=1+(k.handle_left.x-1)*factor;k.handle_right.x=1+(k.handle_right.x-1)*factor
   fc.update()
 s.frame_start=1;s.frame_end=count;s.render.filepath=os.path.abspath(out+'/f_')
 bpy.ops.render.render(animation=True)
