"""Original cinematic chicken documentary, same Blender lighting/render workflow as Moon V4."""
import bpy, math, random, os, sys
from pathlib import Path
from mathutils import Vector, Matrix
from math import sin,cos,pi
random.seed(719)
ROOT=Path(__file__).resolve().parent
ASSETS=ROOT/'assets'
stage=int(os.getenv('IRO_STAGE','0')); D=[288,216,288,288,264,264,216,336]; N=D[stage]
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
s=bpy.context.scene
s.render.engine='BLENDER_EEVEE_NEXT' if bpy.app.version>=(4,2,0) else 'BLENDER_EEVEE'
s.eevee.taa_render_samples=int(os.getenv('IRO_SAMPLES','8'))
if bpy.app.version<(4,2,0):s.eevee.use_gtao=True
s.render.resolution_x=int(os.getenv('IRO_W','1080'));s.render.resolution_y=int(os.getenv('IRO_H','1920'))
s.render.resolution_percentage=100;s.render.fps=24;s.frame_start=1;s.frame_end=N
s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB'
s.view_settings.view_transform='AgX' if bpy.app.version>=(4,0,0) else 'Filmic'
try:s.view_settings.look='AgX - Medium High Contrast'
except:pass
s.world.use_nodes=True;nt=s.world.node_tree;bg=nt.nodes.get('Background')
bg.inputs[0].default_value=(.22,.30,.42,1);bg.inputs[1].default_value=.30
hdri=ASSETS/('rural_asphalt_road.hdr' if stage==4 else 'studio_small_09.hdr')
if hdri.exists():
 env=nt.nodes.new('ShaderNodeTexEnvironment');env.image=bpy.data.images.load(str(hdri))
 nt.links.new(env.outputs['Color'],bg.inputs[0]);bg.inputs[1].default_value=.30 if stage!=4 else .65
def mat(n,col,rough=.58,metal=0,noise=.0,scale=35,emit=0,variation=.16):
 m=bpy.data.materials.new(n);m.diffuse_color=(*col,1);m.use_nodes=True;nt=m.node_tree;p=nt.nodes.get('Principled BSDF')
 p.inputs['Base Color'].default_value=(*col,1);p.inputs['Roughness'].default_value=rough;p.inputs['Metallic'].default_value=metal
 p.inputs['Emission Color'].default_value=(*col,1);p.inputs['Emission Strength'].default_value=emit
 if noise:
  tx=nt.nodes.new('ShaderNodeTexNoise');tx.inputs['Scale'].default_value=scale;tx.inputs['Detail'].default_value=3.3;tx.inputs['Roughness'].default_value=.68
  tc=nt.nodes.new('ShaderNodeTexCoord');nt.links.new(tc.outputs['Object'],tx.inputs['Vector'])
  ramp=nt.nodes.new('ShaderNodeValToRGB');ramp.color_ramp.elements[0].position=.18;ramp.color_ramp.elements[0].color=tuple(max(0,x*(1-variation)) for x in col)+(1,);ramp.color_ramp.elements[1].position=.85;ramp.color_ramp.elements[1].color=tuple(min(1,x*(1+variation)) for x in col)+(1,)
  nt.links.new(tx.outputs['Fac'],ramp.inputs[0]);nt.links.new(ramp.outputs['Color'],p.inputs['Base Color'])
  bump=nt.nodes.new('ShaderNodeBump');bump.inputs['Strength'].default_value=noise;bump.inputs['Distance'].default_value=.025
  nt.links.new(tx.outputs['Fac'],bump.inputs['Height']);nt.links.new(bump.outputs['Normal'],p.inputs['Normal'])
 return m
steel=mat('Brushed cold steel',(.19,.23,.25),.35,.72,.10,90)
black=mat('Dark anodized metal',(.018,.023,.028),.42,.52,.10,55)
plastic=mat('Grey molded plastic',(.15,.20,.21),.46,0,.1,70)
wall=mat('Weathered grey plaster',(.32,.34,.34),.83,0,.22,8,variation=.31)
concrete=mat('Polished concrete aggregate',(.145,.16,.17),.65,.05,.32,32,variation=.4)
wood=mat('Weathered timber',(.22,.134,.071),.65,0,.27,23,variation=.35)
wooddark=mat('Walnut restaurant furniture',(.095,.048,.025),.44,0,.18,48,variation=.3)
straw=mat('Dry golden straw',(.43,.28,.115),.85,0,.16,55)
card=mat('Recycled rough cardboard',(.40,.295,.174),.86,0,.25,42,variation=.25)
white=mat('Porcelain',(.76,.77,.73),.23,.02,.04,110)
cream=mat('White paper packaging',(.68,.67,.60),.67,0,.10,45)
eggwhite=mat('Eggshell natural cream',(.76,.66,.48),.58,0,.18,100)
brown=mat('Brown eggshell',(.43,.23,.12),.61,0,.14,100)
yolk=mat('Rich amber yolk',(.90,.38,.025),.28,0,.10,80)
teal=mat('Deep cyan sign',(.019,.145,.19),.47,0,.08,45)
red=mat('Muted warning red',(.40,.025,.018),.45,0,.08,45)
amber=mat('Warm practical',(.95,.61,.24),.3,0,0,1,4)
lightwhite=mat('Cool LED practical',(.64,.82,1),.32,0,0,1,4.5)
glass=mat('Dark blue glazing',(.037,.082,.108),.22,.22,.08,80)
green=mat('Muted grass',(.12,.23,.085),.86,0,.22,15)
soil=mat('Packed litter / ground',(.12,.081,.042),.89,0,.35,20,variation=.5)
rice=mat('Rice fine texture',(.79,.76,.68),.57,0,.4,135)
nori=mat('Wrinkled seaweed',(.017,.035,.023),.58,0,.35,150)
carrot=mat('Carrot filling',(.67,.23,.032),.56,0,.16,75)
veg=mat('Vegetable filling',(.075,.22,.045),.65,0,.18,80)
bread=mat('Golden bread crust',(.34,.145,.039),.61,0,.27,80)
water=mat('Pond dark rippling surface',(.033,.10,.13),.19,.25,.36,5)
def cube(n,p,d,m,bevel=.012,parent=None):
 bpy.ops.mesh.primitive_cube_add(size=1,location=p);o=bpy.context.object;o.name=n;o.dimensions=d;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);o.data.materials.append(m)
 if bevel:
  q=o.modifiers.new('Subtle rounded edge','BEVEL');q.width=bevel;q.segments=2;o.modifiers.new('Weighted normals','WEIGHTED_NORMAL')
 if parent:o.parent=parent
 return o
def sph(n,p,d,m,seg=24,rings=16,parent=None):
 bpy.ops.mesh.primitive_uv_sphere_add(segments=seg,ring_count=rings,location=p);o=bpy.context.object;o.name=n;o.scale=d;o.data.materials.append(m)
 for f in o.data.polygons:f.use_smooth=True
 if parent:o.parent=parent
 return o
def rod(n,a,b,r1,m,r2=None,vertices=12,parent=None):
 a,b=Vector(a),Vector(b);d=b-a;bpy.ops.mesh.primitive_cone_add(vertices=vertices,radius1=r1,radius2=r1 if r2 is None else r2,depth=d.length,location=(a+b)/2)
 o=bpy.context.object;o.name=n;o.rotation_euler=d.to_track_quat('Z','Y').to_euler();o.data.materials.append(m)
 if parent:o.parent=parent
 return o
def mesh(n,vs,fs,m,parent=None):
 me=bpy.data.meshes.new(n);me.from_pydata(vs,[],fs);me.update();o=bpy.data.objects.new(n,me);s.collection.objects.link(o);me.materials.append(m)
 if parent:o.parent=parent
 return o
def root(n,p=(0,0,0)):
 o=bpy.data.objects.new(n,None);s.collection.objects.link(o);o.location=p;return o
def lamp(kind,p,power,col=(1,1,1),size=2,tar=(0,0,0)):
 bpy.ops.object.light_add(type=kind,location=p);o=bpy.context.object;o.data.energy=power;o.data.color=col
 if kind=='AREA':o.data.shape='DISK';o.data.size=size;o.rotation_euler=(Vector(tar)-o.location).to_track_quat('-Z','Y').to_euler()
 if kind=='SUN':o.rotation_euler=(Vector(tar)-o.location).to_track_quat('-Z','Y').to_euler();o.data.angle=.15
 if kind=='POINT':o.data.shadow_soft_size=size
 return o
def key(o,path,val,f):
 setattr(o,path,val);o.keyframe_insert(data_path=path,frame=f)
def animation(o,path,a,b):
 key(o,path,a,1);key(o,path,b,N)
def clone(o,p,rot=0,scale=1):
 def cp(a,parent):
  b=a.copy();b.data=a.data;s.collection.objects.link(b);b.parent=parent;b.matrix_parent_inverse=a.matrix_parent_inverse.copy();b.matrix_basis=a.matrix_basis.copy()
  for ch in a.children:cp(ch,b)
  return b
 c=cp(o,None);c.location=p;c.rotation_euler=(0,0,rot);c.scale=(scale,)*3;return c
def model(n,p,height,rot=0):
 path=ASSETS/'models'/n/(n+'_1k.gltf')
 if not path.exists():return None
 before=set(bpy.data.objects);bpy.ops.import_scene.gltf(filepath=str(path));objects=set(bpy.data.objects)-before;meshes=[o for o in objects if o.type=='MESH']
 if not meshes:return None
 bpy.context.view_layer.update()
 vs=[o.matrix_world@Vector(v) for o in meshes for v in o.bound_box];lo=Vector([min(v[i] for v in vs) for i in range(3)]);hi=Vector([max(v[i] for v in vs) for i in range(3)])
 r=root(n);pivot=Vector(((lo.x+hi.x)/2,(lo.y+hi.y)/2,lo.z));sc=height/(hi.z-lo.z)
 for o in objects:
  if not o.parent or o.parent not in objects:
   ma=o.matrix_world.copy();o.parent=r;o.matrix_world=ma
 r.matrix_world=Matrix.Translation(Vector(p))@Matrix.Rotation(rot,4,'Z')@Matrix.Scale(sc,4)@Matrix.Translation(-pivot);return r
FONT=next((p for p in ['/usr/share/fonts/truetype/nanum/NanumGothic.ttf','/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'] if os.path.exists(p)),None)
font=bpy.data.fonts.load(FONT) if FONT else None
def label(n,txt,p,size,m,rot=(pi/2,0,0),align='CENTER'):
 cu=bpy.data.curves.new(n,'FONT');cu.body=txt;cu.size=size;cu.align_x=align;cu.align_y='CENTER'
 if font:cu.font=font
 o=bpy.data.objects.new(n,cu);s.collection.objects.link(o);o.location=p;o.rotation_euler=rot;cu.materials.append(m);return o
def floor(w,d,m=concrete,z=0):
 cube('Structural floor',(0,3,z-.09),(w,d,.18),m,.01)
def room(w=8,d=17,h=3.7,wallmat=wall,roof=True):
 floor(w,d)
 cube('Wall left',(-w/2,3,h/2),(.20,d,h),wallmat,.01);cube('Wall right',(w/2,3,h/2),(.20,d,h),wallmat,.01);cube('Far end wall',(0,3+d/2,h/2),(w,.18,h),wallmat,.01)
 if roof:cube('Ceiling',(0,3,h),(w,d,.18),wallmat,.01)
 for x in [-w/2+.10,w/2-.10]:cube('Skirting',(x,3,.105),(.08,d,.21),black,.005)
 for y in range(-int(d/2)+3,int(d/2)+3,2):cube('Expansion joint',(0,y,.002),(w-.2,.012,.003),black,0)
def ceiling(w=8,ys=(-3,1,5,9),z=3.5,energy=380):
 for y in ys:
  for x in [-w*.25,w*.25]:
   cube('Light channel',(x,y,z+.075),(.20,1.65,.13),black,.015);cube('Diffused fluorescent strip',(x,y,z),(.15,1.52,.044),lightwhite,.009)
   lamp('AREA',(x,y,z-.06),energy,(.80,.9,1),1.45,(x,y,0))
def shelf(p=(0,0,0),height=2.15,l=3.1):
 x,y,z=p;r=root('Powder-coated shelving',p)
 for xx in [-.40,.40]:
  for yy in [-l/2,l/2]:cube('Upright',(xx,yy,height/2),(.055,.055,height),steel,.004,r)
 for h in [.20,.65,1.10,1.55,2.0]:
  cube('Shelf plate',(0,0,h),(.83,l,.035),steel,.008,r)
  cube('Shelf fascia',(-.43,0,h+.02),(.045,l,.075),teal,.005,r)
 return r
def carton(p,filled=True,eggmat=brown,scale=1,rot=0,cols=5,rows=2):
 r=root('Molded pulp egg carton',p)
 cube('Carton base',(0,0,.045),(cols*.105+.035,rows*.112+.04,.07),card,.026,r)
 vs=[];fs=[];n=12
 # individual cup rims and concave divots, tapered interior
 for j in range(rows):
  for k in range(cols):
   cx=(k-(cols-1)/2)*.105;cy=(j-(rows-1)/2)*.112
   start=len(vs)
   for rad,z in [(.052,.07),(.041,.105),(.029,.038)]:
    for l in range(n):
     q=l*2*pi/n;vs.append((cx+rad*cos(q),cy+rad*sin(q),z))
   for m in range(2):
    for l in range(n):a=start+m*n+l;b=start+m*n+(l+1)%n;fs.append((a,b,b+n,a+n))
   if filled:sph('Individual egg',(cx,cy,.106),(.043,.042,.060),eggmat,16,12,r)
 mesh('Pulp cups',vs,fs,card,r);r.scale=(scale,)*3;r.rotation_euler=(0,0,rot);return r
def package(p,d=(.34,.24,.11),col=cream,details=True):
 r=root('Paper package',p);cube('Pack',(0,0,0),d,col,.018,r)
 if details:
  cube('Front label',(0,-d[1]/2-.001,0),(d[0]*.82,.003,d[2]*.55),white,.002,r)
  cube('Color stripe',(0,0,d[2]/2+.001),(d[0]*.80,d[1]*.27,.002),teal,0,r)
 return r
def table(p=(0,0,0),w=1.55,d=.86,h=.78,m=wooddark):
 r=root('Table',p);cube('Top',(0,0,h),(w,d,.065),m,.022,r)
 for x in [-w*.39,w*.39]:
  for y in [-d*.39,d*.39]:cube('Leg',(x,y,h/2),(.055,.055,h),black,.007,r)
 return r
def chair(p=(0,0,0),ang=0):
 r=root('Restaurant chair',p)
 cube('Seat',(0,0,.43),(.43,.42,.055),wooddark,.025,r)
 cube('Back',(0,.185,.75),(.43,.055,.42),wooddark,.036,r)
 for x in [-.18,.18]:
  for y in [-.16,.16]:rod('Steel leg',(x,y,.03),(x,y,.43),.018,black,parent=r)
 r.rotation_euler=(0,0,ang);return r
def plate(p,rad=.19):
 r=root('Porcelain plate',p);sph('Plate body',(0,0,.008),(rad,rad,.018),white,32,12,r)
 return r
def toast(p,egg=False):
 r=plate(p);cube('Toast',(0,0,.027),(.23,.21,.028),bread,.03,r)
 if egg:
  sph('Plant-protein patty',(0,0,.055),(.075,.062,.021),yolk,24,12,r)
 return r
def gimbap(p):
 r=root('Gimbap roll',p)
 rod('Seaweed cylinder',(0,0,0),(0,0,.049),.057,nori,vertices=32,parent=r)
 rod('Rice cross section',(0,0,.049),(0,0,.052),.049,rice,vertices=32,parent=r)
 for x,y,m,rad in [(-.019,.01,carrot,.013),(.015,.016,veg,.014),(.016,-.018,brown,.012),(-.018,-.017,cream,.011)]:
  rod('Visible filling',(x,y,.052),(x,y,.054),rad,m,vertices=12,parent=r)
 return r
# Original bird anatomy: tapered natural neck, narrow comb, tiny eyes, feather layers.
feather=mat('Warm ivory plumage',(.70,.63,.48),.65,0,.32,145,variation=.20)
feather2=mat('Brown shadow feathers',(.31,.19,.10),.66,0,.28,140,variation=.27)
redskin=mat('Comb and wattle epidermis',(.37,.039,.019),.52,0,.20,100,variation=.26)
beak=mat('Horn beak and keratin',(.43,.25,.058),.49,0,.15,95)
eye=mat('Dark iris',(.014,.009,.004),.22,.03,.02,100)
eyering=mat('Golden iris ring',(.49,.22,.025),.36,0,.04,100)
chickmat=mat('Soft golden down',(.67,.47,.16),.89,0,.50,200,variation=.22)
chickshade=mat('Down shaded wing',(.48,.32,.09),.87,0,.5,160)
duckmat=mat('Duck gray-brown plumage',(.27,.23,.16),.65,0,.28,150)
duckhead=mat('Mallard green feathers',(.031,.12,.055),.42,.15,.19,150)
taildark=mat('Rooster iridescent tail',(.026,.059,.041),.46,.14,.21,145)
def feathers_patch(parent,center,extent,kind,m,n=120):
 # Curved tapered feather surfaces on the bird ellipsoid, oriented along flank, tiny layered geometry.
 vs=[];fs=[];rng=random.Random(821+int(sum(center)*480))
 for q in range(n):
  az=rng.uniform(0,2*pi);el=rng.uniform(-1.0,1.05)
  x=center[0]+extent[0]*cos(el)*cos(az);y=center[1]+extent[1]*cos(el)*sin(az);z=center[2]+extent[2]*sin(el)
  normal=Vector((cos(el)*cos(az)/extent[0],cos(el)*sin(az)/extent[1],sin(el)/extent[2])).normalized()
  forward=Vector((0,1,-.24));along=(forward-normal*forward.dot(normal))
  if along.length<.01:along=Vector((1,0,0))
  along.normalize();side=normal.cross(along).normalized()
  wide=rng.uniform(.017,.034) if kind!='chick' else rng.uniform(.009,.016);length=rng.uniform(.070,.125) if kind!='chick' else rng.uniform(.018,.035)
  p=Vector((x,y,z))+normal*.006;idx=len(vs)
  for a,b,h in [(-.44,0,0),(0,-.50,.008),(.57,-.22,.011),(1.0,0,.006),(.57,.22,.011),(0,.50,.008),(.24,0,.019)]:
   vs.append(tuple(p+along*(a*length)+side*(b*wide)+normal*h))
  for k in range(6):fs.append((idx+k,idx+(k+1)%6,idx+6))
 o=mesh('Layered overlapping feather vanes',vs,fs,m,parent)
 for f in o.data.polygons:f.use_smooth=True
 return o
def bird_asset(kind):
 r=root(kind+' articulated bird')
 chick=kind=='chick';duck=kind=='duck';rooster=kind=='rooster'
 bm=chickmat if chick else duckmat if duck else feather2 if rooster else feather
 wm=chickshade if chick else duckmat if duck else feather2 if rooster else feather
 # shape natural (forward -Y) scale coordinates adult hen ≈0.53 m tall
 sph('Full feathered torso',(0,.016,.248),(.132,.218,.151),bm,32,20,r)
 feathers_patch(r,(0,.016,.248),(.133,.22,.152),kind,bm,140)
 for side in [-1,1]:
  wing=sph('Folded wing',(side*.096,.045,.258),(.058,.155,.091),wm,28,16,r);wing.rotation_euler.x=.18
  for k in range(8):
   v=sph('Long overlapping flight feather',(side*(.127-.003*k),.068+.016*k,.25-.007*k),(.018,.093,.024),wm,16,10,r);v.rotation_euler.x=.16
 # slender legs/feet with toe claws; rigid joints animated modestly
 for side in [-1,1]:
  x=side*.053
  rod('Leg shank',(x,.015,.16),(x,.012,.028),.013,beak,.008,12,r)
  for a in [-1,0,1]:
   rod('Toe',(x,.012,.023),(x+a*.029,-.047,.013),.007,beak,.003,8,r)
  rod('Rear toe',(x,.013,.025),(x,.047,.011),.006,beak,.003,8,r)
 neckroot=root('Neck flex joint');neckroot.parent=r;neckroot.location=(0,-.104,.286)
 sph('Tapered neck',(0,-.038,.055),(.069,.086,.129),duckhead if duck else bm,28,18,neckroot)
 sph('Head',(0,-.088,.148),(.060,.066,.066),duckhead if duck else bm,28,18,neckroot)
 if duck:
  sph('Flattened natural bill',(0,-.162,.116),(.049,.069,.020),beak,24,12,neckroot)
 else:
  rod('Pointed horn beak',(0,-.143,.143),(0,-.218,.129),.026,beak,.002,12,neckroot)
  if not chick:
   # single thin crest with scalloped crown, not a set of balls
   vs=[];fs=[];points=[(-.135,.193),(-.125,.217),(-.106,.205),(-.084,.231),(-.070,.207),(-.048,.222),(-.032,.195),(-.016,.181)]
   for x in [-.012,.012]:vs.extend([(x,y,z) for y,z in points])
   m=len(points);fs=[tuple(range(m)),tuple(range(m,2*m))[::-1]]
   for k in range(m):j=(k+1)%m;fs.append((k,j,j+m,k+m))
   crest=mesh('Serrated comb',vs,fs,redskin,neckroot);q=crest.modifiers.new('Soft edge','BEVEL');q.width=.005;q.segments=2
   for side in [-1,1]:sph('Small pendant wattle',(side*.022,-.137,.092),(.018,.022,.034),redskin,20,12,neckroot)
 for side in [-1,1]:
  sph('Orbital skin',(side*.055,-.103,.156),(.010,.017,.017),eyering,20,12,neckroot)
  sph('Round dark pupil',(side*.061,-.104,.156),(.006,.011,.011),eye,20,12,neckroot)
 for k in range(7):
  a=(k-3)*.017
  o=sph('Curved tail feather',(a,.196,.317+abs(a)*.35),(.018,.047,.118 if rooster else .073),taildark if rooster else bm,18,12,r);o.rotation_euler.x=-.67;o.rotation_euler.y=a*4
 if chick:r.scale=(.37,)*3
 return r,neckroot
def movebird(asset,p,rot,scale=1,dist=.25,phase=0):
 orig,_=asset;c=clone(orig,p,rot,scale)
 if orig.name.startswith('chick'):c.scale=(.37*scale,)*3
 # Non-jittering displacement and neck bob; use smooth keyframes, natural peck/brief holds.
 neck=next((o for o in c.children if o.name.startswith('Neck flex')),None)
 for t in range(0,N,12):
  q=t/max(1,N-1);z=.003*sin((q*7+phase)*2*pi)
  key(c,'location',(p[0]+dist*q*sin(rot),p[1]-dist*q*cos(rot),p[2]+z),t+1)
  if neck:key(neck,'rotation_euler',(.08*sin(q*12*pi+phase)+.14*max(0,sin(q*7*pi+phase)),0,.04*sin(q*5*pi+phase)),t+1)
 key(c,'location',(p[0]+dist*sin(rot),p[1]-dist*cos(rot),p[2]),N)
 return c
def hide_asset(a):
 def hide(o):
  o.hide_render=True
  for ch in o.children:hide(ch)
 hide(a[0])
def unhide_tree(o):
 o.hide_render=False
 for ch in o.children:unhide_tree(ch)
def getbird(kind,p,rot,scale,dist,phase,assets):
 if kind not in assets:assets[kind]=bird_asset(kind)
 o=movebird(assets[kind],p,rot,scale,dist,phase);unhide_tree(o);return o
def straw_floor(count=650):
 vs=[];fs=[];rng=random.Random(5882)
 for i in range(count):
  x=rng.uniform(-4.1,4.1);y=rng.uniform(-3.,13);a=rng.random()*2*pi;L=rng.uniform(.055,.22);w=rng.uniform(.004,.011);b=len(vs)
  vs.extend([(x,y,.006),(x+L*cos(a),y+L*sin(a),.011),(x+L*cos(a)-w*sin(a),y+L*sin(a)+w*cos(a),.015),(x-w*sin(a),y+w*cos(a),.006)]);fs.append((b,b+1,b+2,b+3))
 mesh('Scattered real-scale straw',vs,fs,straw)
def barn():
 floor(9.2,23,soil)
 for x in [-4.6,4.6]:
  cube('Corrugated barn wall',(x,5,2.1),(.18,23,4.2),wall,.01)
  # textured vertical ribs, low kick boards, high narrow windows 
  for y in range(-6,17):
   cube('Metal rib',(x*.976,y,2.0),(.045,.065,4.0),steel,.006)
  for y in [-3,2,7,12]:
   cube('Upper window',(x*.975,y,2.85),(.06,2.4,1.10),glass,.006)
   cube('Window sill',(x*.967,y,2.26),(.12,2.5,.08),steel,.008)
 for y in [-5,0,5,10,15]:
  cube('Overhead girder',(0,y,4.10),(9.3,.16,.20),steel,.007)
  for x in [-4.25,4.25]:cube('Support post',(x,y,2.10),(.14,.15,4.2),steel,.008)
  cube('Fluorescent',(0,y,3.72),(1.4,.11,.045),lightwhite,.007);lamp('AREA',(0,y,3.68),200,(.65,.81,1),1.3,(0,y,0))
 cube('Rear wall',(0,16.5,2.1),(9.2,.18,4.2),wall,.01)
 cube('Roof',(0,5,4.28),(9.4,23,.16),wall,.01)
 # rows of steel nest frames and rails, wire fences
 for side in [-1,1]:
  for y in range(-3,15,3):
   x=side*3.55
   for z in [.40,1.18]:
    cube('Wooden nest shelf',(x,y,z),(1.33,2.84,.09),wood,.008)
   for yy in [-1.35,0,1.35]:
    cube('Nest wall',(x,y+yy,.79),(1.33,.055,.79),wood,.008)
   for zz in [.15,.52,.82]:
    rod('Fence horizontal',(side*2.56,y-1.48,zz),(side*2.56,y+1.51,zz),.014,steel,vertices=8)
   for yy in [-1.5,-.75,0,.75,1.5]:
    rod('Fence vertical',(side*2.56,y+yy,.06),(side*2.56,y+yy,.87),.012,steel,vertices=8)
  # dim warm shaft and cooler barn light mixed as original moon scene
 lamp('AREA',(-2.1,-2.1,3.0),650,(1,.71,.40),4,(0,2,.25))
 lamp('AREA',(3.5,4.5,2.9),530,(.37,.62,1),3,(0,3,.4))
 # Galvanized ventilation shutters, overhead conduit, realistic feed troughs and drinker line.
 for x in [-2.5,2.5]:
  cube('Vent housing',(x,16.36,2.72),(1.50,.14,.94),steel,.035)
  cube('Vent recess',(x,16.275,2.72),(1.34,.028,.78),black,.014)
  for k in range(9):cube('Vent shutter',(x,16.245,2.36+k*.088),(1.30,.035,.034),steel,.008)
  for y in [2.2,6.3,10.4]:
   cube('Feed trough',(x*.68,y,.14),(.37,1.15,.18),steel,.045)
   cube('Feed inside trough',(x*.68,y,.24),(.28,1.05,.026),card,.014)
  rod('Water pipe',(x,-5,1.51),(x,14,1.51),.022,steel,vertices=12)
  for y in range(-3,15,2):
   rod('Hanging drinker nipple',(x,y,1.51),(x,y,.66),.014,steel,vertices=10)
   sph('Water cup',(x,y,.62),(.095,.095,.028),red,20,12)
 cube('Barn door frame',(0,16.36,1.1),(1.53,.16,2.2),steel,.015)
 cube('Barn far door',(0,16.24,1.06),(1.36,.065,2.08),black,.025)
 straw_floor()
def carton_shelf_scene():
 room(7.7,16,3.55);ceiling(7.7,(-2,1.7,5.3,9),3.34,250)
 for x in [-2.60,2.60]:
  for y in [0,4,8]:
   r=shelf((x,y,0),2.12,3.5)
   if x<0:r.rotation_euler.z=pi
 # realistic imported shelves where available; the empty shelves are intentional
 for y in [-.5,3.5,7.5]:
  for z in [.26,.71,1.16,1.61]:
   for j in range(5):
    package((-2.41,y-1.3+j*.65,z),(.35,.36,.16),cream if j%3 else teal,True)
 for y in [1,5,9]:
  p=model('cardboard_box_01',(2.1,y,.0),.28,0)
  if not p:cube('Shipping carton',(2.07,y,.15),(.46,.40,.30),card,.018)
 cube('Egg aisle sign',(1.95,9.1,2.76),(2.8,.11,.50),teal,.012);label('Egg stand title','달걀 / EGGS',(1.95,9.035,2.76),.20,white)
 # visible egg packs disappear across timeline with individual discrete removal
 for row in range(2):
  for j in range(6):
   o=carton((2.31,2.3+j*.45,.68+row*.46),True,brown,.75,pi/2)
   f=int(N*(.18+.055*(j+row*6)))
   # animate cartons moving off shelf rather than blinking
   key(o,'location',tuple(o.location),1);key(o,'location',tuple(o.location),max(1,f));key(o,'location',(1.42,o.location.y,o.location.z-.58),min(N,f+18))
   key(o,'location',(1.42,o.location.y,-3),min(N,f+35))
 lamp('AREA',(-1.5,-1,2.9),400,(.54,.73,1),3,(1.4,3,.6));lamp('AREA',(0,8,3.35),280,(1,.72,.4),2,(2,3,1))
def restaurant():
 room(8.0,14,3.5,wall);ceiling(8,(-1,3,8),3.3,110)
 for x in [-2.6,2.6]:
  for y in [0,3.5,7]:
   table((x,y,0),1.5,.86,.82)
   chair((x,y+.86,0));chair((x,y-.86,0),pi)
   for dx in [-.35,.35]:plate((x+dx,y,.867))
   lamp('AREA',(x,y,2.95),160,(1,.63,.32),.70,(x,y,.82))
 cube('Counter',(0,9.15,.51),(5.7,1.08,1.02),wooddark,.018);cube('Counter stainless top',(0,9.15,1.06),(5.8,1.19,.075),steel,.015)
 for x in [-2,0,2]:
  cube('Menu board',(x,9.90,2.67),(1.76,.09,.80),black,.015);label('Menu lettering','오늘의 메뉴',(x,9.84,2.80),.21,white)
  label('Menu subline','달걀 추가 별도',(x,9.84,2.52),.14,amber)
 table((0,1.6,0),1.8,1.10,.81);chair((.50,2.7,0));chair((-.50,2.7,0))
 plate((-.43,1.49,.86),.22);plate((.47,1.49,.86),.22)
 for j in range(6):gimbap((-.65+j*.135,1.49,.89))
 toast((.47,1.49,.89),False)
 for x in [-.67,.67]:
  for yy in [1.21,1.29]:rod('Stainless chopstick',(x,yy,.862),(x+.24,yy,.862),.007,steel,vertices=10)
 # bread and packaged mayo in background scene: real shapes, no claims of precise prices
 for j in range(6):sph('Baked bread loaf',(-2.2+j*.88,9.1,1.19),(.29,.16,.115),bread,24,16)
 for j in range(3):package((2.4,6.9+j*.38,.94),(.13,.24,.19),cream)
 lamp('AREA',(-2.6,-1.2,2.7),550,(.72,.88,1),3,(0,1.6,.75))
 lamp('AREA',(2.4,3.5,2.6),380,(1,.58,.24),2,(0,1.6,.75))
def outdoor():
 floor(46,50,green);cube('Dark wet pond',(0,6,.004),(8.4,11,.025),water,.035)
 # rippling shoreline stones and surrounding grass
 for j in range(24):
  y=.7+j*.47
  for side in [-1,1]:sph('Shore gravel',(side*4.24,y,.10),(.18,.25,.11),concrete,12,8)
 for y in [0,4,8,12,16]:
  for x in [-7,7]:cube('Fence post',(x,y,.63),(.11,.11,1.26),wood,.015)
 for side in [-1,1]:
  for z in [.35,.85]:cube('Pasture fence',(side*7,8,z),(.10,16.4,.09),wood,.012)
 cube('Rustic duck shelter',(-3,15,1.48),(6,4.4,2.96),wood,.018);cube('Sheet-metal roof',(-3,15,3.02),(6.6,4.9,.16),steel,.015)
 cube('Shelter entrance',(-3,12.77,.91),(1.22,.05,1.82),black,.006)
 for x in [-3.67,-2.33]:cube('Shelter door jamb',(x,12.70,1.03),(.11,.15,2.06),wooddark,.013)
 for x in [-5.15,-4.45,-1.55,-.85]:
  cube('Clad plank seam',(x,12.766,1.48),(.022,.018,2.96),wooddark,0)
  cube('Shelter window',(x,12.73,2.06),(.45,.07,.63),glass,.012)
 for k in range(26):cube('Corrugated roof ridge',(-6.13+k*.25,15,3.13),(.042,4.92,.035),steel,.007)
 # Reeds and irregular grassy shoreline, physically modeled objects rather than solid blocks.
 rng=random.Random(8212);verts=[];faces=[]
 for k in range(1700):
  x=rng.uniform(-8,8);y=rng.uniform(-1,15)
  if -4.45<x<4.45 and .45<y<11.55:continue
  h=rng.uniform(.08,.30);ang=rng.random()*2*pi;w=rng.uniform(.008,.021);q=len(verts)
  verts.extend([(x-w*cos(ang),y-w*sin(ang),.01),(x+w*cos(ang),y+w*sin(ang),.01),(x+.07*cos(ang),y+.06*sin(ang),h)])
  faces.append((q,q+1,q+2))
 gm=mat('Field blades',(.11,.24,.052),.83,0,.12,65,variation=.3);mesh('Individual meadow blades',verts,faces,gm)
 # Small dock, kay-like natural farm walkway.
 for k in range(11):cube('Weathered landing plank',(-4.65,1.0+k*.18,.08),(1.15,.17,.08),wood,.01)
 for yy in [1.0,2.8]:cube('Moored timber post',(-5.15,yy,.34),(.12,.12,.69),wooddark,.014)
 table((-3.65,1.7,0),1.45,.86,.81);carton((-3.92,1.7,.865),True,eggwhite,1.20);carton((-3.31,1.7,.865),True,brown,.74)
 lamp('SUN',(-6,-8,7),2.10,(1,.86,.64),1,(0,4,0));lamp('AREA',(4,0,5),420,(.46,.69,1),5,(0,5,0))
def factory(industry=False):
 room(8.6,19,4.1);ceiling(8.6,(-3,1,5,9,12),3.90,330)
 for x in [-3.2,3.2]:
  for y in [1,6,11]:
   if industry:
    o=model('steel_frame_shelves_02',(x,y,0),2.16,0)
    if not o:shelf((x,y,0),2.16,2.6)
    for j in range(3):
     for z in [.35,.8,1.25,1.7]:package((x,y-.65+j*.65,z),(.55,.55,.26),card)
   else:
    cube('Processing machine',(x,y,1.1),(1.72,1.96,2.2),steel,.065)
    cube('Touchscreen',(x,y-1.0,1.62),(.75,.04,.52),black,.03)
    for zz in [1.56,1.69,1.83]:cube('Screen graphic',(x,y-1.023,zz),(.57,.008,.027),teal,.004)
  for y in [-1,3,7,11]:rod('Air supply duct',(x, y,3.40),(x,y+4.0,3.40),.11,steel,vertices=20)
 cube('Conveyor steel base',(0,5,.53),(1.82,13,.98),steel,.03)
 cube('Dark conveyor belt',(0,5,1.05),(1.52,13,.10),black,.014)
 for j in range(41):cube('Belt slat',(0,-1.4+j*.315,1.107),(1.50,.023,.013),steel,.002)
 for x in [-.89,.89]:cube('Stainless safety rail',(x,5,1.18),(.08,13.1,.17),steel,.012)
 for j in range(12):
  y=-1.0+j*1.05;o=package((0,y,1.22),(.80,.62,.24),card if industry else cream)
  key(o,'location',(0,y,1.22),1);key(o,'location',(0,y+4.4,1.22),N)
 lamp('AREA',(-2.5,-1.5,3.0),560,(.51,.74,1),3,(0,4,1));lamp('AREA',(3.0,7,3.5),430,(1,.77,.47),3,(0,4,1))
def kitchen():
 room(6.8,12,3.4,wall);ceiling(6.8,(0,4.6,8),3.25,120)
 for side in [-1,1]:
  x=side*2.65
  for y in [5,6.1,7.2]:
   cube('Matte cabinet',(x,y,.51),(1.15,1.02,1.02),teal,.015);cube('Worktop',(x,y,1.05),(1.20,1.08,.085),white,.02)
   cube('Wall cupboard',(x,y,2.58),(1.04,1.02,.83),teal,.015)
   rod('Slim drawer pull',(x-.58,y-.27,.7),(x-.58,y+.27,.7),.014,steel)
 cube('Brushed refrigerator',(0,8.81,1.38),(1.22,.81,2.74),steel,.07)
 cube('Fridge black seam',(0,8.385,1.45),(1.12,.015,.026),black,.005)
 for z in [.76,2.03]:rod('Fridge handle',(-.40,8.34,z-.19),(-.40,8.34,z+.19),.023,black)
 table((0,2.0,0),2.12,1.17,.83)
 for x in [-.63,.63]:
  chair((x,3.09,0));chair((x,.95,0),pi)
 for x in [-.52,.52]:toast((x,1.94,.88),True)
 carton((.12,2.43,.87),False,eggwhite,.72)
 cube('Original plant-protein carton',(-.32,2.33,1.05),(.24,.17,.36),cream,.02)
 label('Carton label','식물성\n달걀',(-.32,2.238,1.04),.060,teal)
 # family setting inferred through used table, warm light, no toy people
 for x in [-.82,.82]:
  sph('Ceramic mug',(x,2.31,.98),(.074,.074,.099),white,24,16)
 lamp('AREA',(-2.8,-.4,2.65),500,(.70,.86,1),2.7,(0,2,.8));lamp('AREA',(0,3.5,2.7),360,(1,.62,.27),1.4,(0,2,.8))
assets={}
if stage in [0,3]:
 barn()
 # camera sees flock at a natural distance, not huge toy animal.
 if stage==0:
  getbird('hen',(-.28,2.7,0),.72,1.16,.18,0,assets)
  getbird('chick',(.15,3.0,0),.51,1.15,.43,.7,assets);getbird('chick',(.50,2.82,0),-.55,1.05,.65,1.2,assets)
  for j in range(6):getbird('hen',((-1 if j%2 else 1)*(1.0+j%3*.38),4.1+j*.66,0),.4+j*.7,.93,.30,.3*j,assets)
  carton((-.68,1.05,.03),False,brown,1.35)
 else:
  getbird('rooster',(.2,2.62,0),.64,1.22,.40,1.0,assets)
  getbird('hen',(-.45,2.83,0),-.25,1.12,.3,.3,assets)
  for j in range(8):getbird('hen',((-1 if j%2 else 1)*(1.0+j%3*.32),4+j*.62,0),j*.66,.9,.22,j*.3,assets)
  carton((-.65,1.18,.04),False,brown,1.34)
elif stage==1:carton_shelf_scene()
elif stage==2:restaurant()
elif stage==4:
 outdoor()
 for j in range(9):getbird('duck',(-2.1+j%3*.70,1.6+j//3*1.1,-.147),pi*.21,.97,.65,j*.4,assets)
elif stage in [5,6]:factory(stage==6)
else:kitchen()
for a in assets.values():hide_asset(a)
# Immersive camera at a plausible standing / crouching height, subtle spatial motion and 2 deliberate shot changes.
shots=[
[((1.15,-1.65,1.13),(-.05,3.35,.50),(.84,-.95,1.03),(-.04,3.1,.46),35),((-.98,-.52,.84),(.05,2.8,.44),(-.43,.04,.79),(.18,2.75,.46),38)],
[((-.54,-3.2,1.67),(1.50,5.6,1.28),(-.13,-.55,1.53),(1.67,6.0,1.1),32),((.19,.10,1.50),(2.25,3.7,1.05),(.44,1.5,1.43),(2.23,4.9,1.0),35)],
[((2.2,-2.6,1.6),(0,3.15,1.10),(1.6,-1.3,1.53),(0,2.6,1.03),32),((.25,-.40,1.54),(0,1.56,.89),(.38,.22,1.42),(0,1.54,.89),42)],
[((1.15,-2.0,1.25),(0,3.5,.53),(.72,-.95,1.16),(.05,3.1,.50),34),((-.93,-.60,.89),(.06,2.73,.49),(-.35,-.08,.85),(.07,2.65,.47),38)],
[((2.5,-3.8,1.62),(-.45,3.8,.55),(1.7,-2.1,1.52),(-.54,4.6,.57),32),((-1.3,-.85,1.50),(-3.65,1.7,.86),(-1.67,-.30,1.43),(-3.65,1.72,.86),39)],
[((2.25,-3.2,1.72),(0,5.4,1.36),(1.8,-1.9,1.64),(0,6.1,1.30),32),((.88,-.12,1.65),(0,5.6,1.23),(.66,1.15,1.54),(0,6.2,1.21),36)],
[((-2.35,-3.2,1.73),(0,6.2,1.25),(-1.85,-1.8,1.62),(0,6.8,1.23),32),((-.92,.30,1.60),(0,5.0,1.24),(-.75,1.6,1.55),(0,6.3,1.20),36)],
[((2.3,-2.0,1.71),(0,3.3,1.10),(1.6,-1,1.60),(0,2.7,1.02),32),((.61,-.46,1.55),(0,2.04,.96),(.40,.02,1.45),(0,2.04,.96),39)]
][stage]
cams=[]
for j,(p0,t0,p1,t1,lens) in enumerate(shots):
 bpy.ops.object.camera_add(location=p0);cam=bpy.context.object;cam.name=f'Cinematic camera {j+1}';cam.data.lens=lens;cam.data.clip_end=350
 cam.data.dof.use_dof=False
 a=1 if j==0 else int(N*.54)+1;b=int(N*.54) if j==0 else N
 key(cam,'location',p0,a);key(cam,'rotation_euler',(Vector(t0)-Vector(p0)).to_track_quat('-Z','Y').to_euler(),a)
 key(cam,'location',p1,b);key(cam,'rotation_euler',(Vector(t1)-Vector(p1)).to_track_quat('-Z','Y').to_euler(),b)
 mr=s.timeline_markers.new('Angle '+str(j+1),frame=a);mr.camera=cam;cams.append(cam)
s.camera=cams[0]
# Filmic highlights and real camera-space lighting. No artificial animated noise.
frame=os.getenv('IRO_FRAME')
if frame:
 s.frame_set(int(frame));s.render.filepath=str(ROOT/f'preview_{stage}_{frame}.png');bpy.ops.render.render(write_still=True)
else:
 if os.getenv('IRO_END'):s.frame_end=int(os.getenv('IRO_END'))
 p=ROOT/f'frames_{stage}';p.mkdir(exist_ok=True)
 s.render.filepath=str(p/'f_');s.render.image_settings.file_format='PNG'
 # Export actual rendered frames, not zoomed still photos.
 bpy.ops.render.render(animation=True)
