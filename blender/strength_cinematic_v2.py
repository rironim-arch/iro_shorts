"""Original IRO cinematic strength documentary."""
import bpy, math, random, os, sys
from pathlib import Path
from mathutils import Vector, Matrix
from math import sin,cos,pi
random.seed(719)
ROOT=Path(__file__).resolve().parent
ASSETS=ROOT/'assets'
stage=int(os.getenv('IRO_STAGE','0')); D=[288,264,216,264,216,216,216,480]; N=D[stage]
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
s=bpy.context.scene
s.render.engine='BLENDER_EEVEE_NEXT' if bpy.app.version>=(4,2,0) else 'BLENDER_EEVEE'
if os.getenv('IRO_LOCAL_TEST'):
 s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=int(os.getenv('IRO_CYCLES_SAMPLES','2'));s.cycles.use_denoising=False;s.cycles.max_bounces=2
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
hdri=ASSETS/('rural_asphalt_road.hdr' if stage in [2,3,4,6] else 'studio_small_09.hdr')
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
# Human-centered original scene geometry and continuous clothing deformation.
skin=mat('Warm skin',(.40,.235,.145),.61,0,.025,100,variation=.055)
skin2=mat('Warm skin second',(.31,.17,.10),.64,0,.035,90,variation=.06)
hair=mat('Natural dark hair',(.026,.018,.012),.81,0,.13,130)
denim=mat('Blue graphite denim',(.060,.095,.131),.89,0,.13,100)
olive=mat('Olive work shirt',(.105,.155,.095),.84,0,.12,110)
blue=mat('Steel blue utility jacket',(.055,.125,.185),.84,0,.11,100)
navy=mat('Navy uniform fabric',(.022,.04,.072),.76,0,.08,100)
ochre=mat('Child mustard sweatshirt',(.47,.25,.055),.84,0,.12,100)
sports=mat('Performance charcoal jersey',(.041,.055,.07),.76,0,.10,100)
rubber=mat('Shoe rubber',(.021,.024,.026),.68,0,.09,100)
safety=mat('High visibility lime safety vest',(.53,.64,.025),.71,0,.08,85)
stripe=mat('Reflective garment stripe',(.65,.68,.63),.35,.25,.05,80)
orange=mat('Safety orange',(.65,.18,.025),.53,0,.08,75)
creamwall=mat('Warm cream painted wall',(.46,.43,.37),.81,0,.12,12)
bluewall=mat('Blue green painted wall',(.075,.21,.24),.72,0,.12,22)
tilemat=mat('Kitchen textured tile',(.69,.67,.60),.48,0,.12,55)
timber=mat('Natural oak plank',(.38,.23,.105),.48,0,.16,36,variation=.24)
carpet=mat('Rubber gym flooring',(.048,.058,.064),.76,0,.22,90)
redplate=mat('Red weight plate coating',(.57,.035,.018),.58,0,.10,75)
greenplate=mat('Green weight plate coating',(.035,.23,.075),.58,0,.10,75)
foodred=mat('Red meat packaging',(.44,.055,.041),.65,0,.10,70)
foodtan=mat('Pale food packaging',(.65,.52,.33),.70,0,.10,90)
asphalt=mat('Street asphalt',(.058,.065,.069),.87,0,.16,42,variation=.22)
def frac(q):return max(1,min(N,int(q*(N-1))+1))
def loft(n, rows, m, parent, sides=24):
 vs=[];fs=[]
 for cx,cy,z,rx,ry in rows:
  for j in range(sides):
   a=j*2*pi/sides;vs.append((cx+rx*cos(a),cy+ry*sin(a),z))
 for i in range(len(rows)-1):
  for j in range(sides):
   a=i*sides+j;b=i*sides+(j+1)%sides;fs.append((a,b,b+sides,a+sides))
 fs.extend([tuple(range(sides))[::-1], tuple(range((len(rows)-1)*sides,len(rows)*sides))])
 o=mesh(n,vs,fs,m,parent)
 for p in o.data.polygons:p.use_smooth=True
 q=o.modifiers.new('Tailored soft contour','SUBSURF');q.levels=1;q.render_levels=1
 return o
def limb_vertices(a,b,c,rs,sides=16):
 a,b,c=Vector(a),Vector(b),Vector(c);ps=[a,a.lerp(b,.39),a.lerp(b,.82),b,b.lerp(c,.27),b.lerp(c,.72),c]
 vs=[]
 for i,p in enumerate(ps):
  dr=(ps[min(i+1,6)]-ps[max(i-1,0)]).normalized()
  axis=dr.cross(Vector((0,1,0)))
  if axis.length<.08:axis=dr.cross(Vector((1,0,0)))
  axis.normalize();other=dr.cross(axis).normalized()
  for j in range(sides):
   a=j*2*pi/sides;rr=rs[i]*(1+.045*sin(a*4+i*1.23));vs.append(tuple(p+rr*(axis*cos(a)+other*sin(a))))
 return vs
def limb(n,pts,rs,m,r):
 vs=limb_vertices(*pts,rs);sides=16;fs=[]
 for i in range(6):
  for j in range(sides):
   a=i*sides+j;b=i*sides+(j+1)%sides;fs.append((a,b,b+sides,a+sides))
 fs.extend([tuple(range(sides))[::-1],tuple(range(6*sides,7*sides))])
 o=mesh(n,vs,fs,m,r)
 for f in o.data.polygons:f.use_smooth=True
 z=o.modifiers.new('Soft continuous silhouette','SUBSURF');z.levels=1;z.render_levels=1
 return o
def handshape(r,m):
 # a small anatomical palm and thumb, curved fingers with wrist planted inside sleeve
 h=root('Palm and fingers');h.parent=r
 sph('Palm',(0,0,-.026),(.036,.023,.048),m,24,14,h)
 for j in range(4):
  x=(j-1.5)*.017;L=.057-abs(j-1.5)*.006
  rod('Finger',(x,-.003,-.045),(x,-.009,-.045-L),.009,m,.006,10,h)
  sph('Finger tip',(x,-.009,-.045-L),(.006,.007,.009),m,12,8,h)
 rod('Thumb',(-.029,-.006,-.018),(-.047,-.016,-.056),.012,m,.008,10,h)
 return h
def actor(name,p,angle,shirt=olive,scale=1.0,helmet=None,vest=False,poses=None,skinmat=skin,pants=denim,legposes=None):
 r=root(name,p);r.rotation_euler.z=angle;r.scale=(scale,)*3
 waist=.91; shoulder=1.36
 loft('Fitted hip and trousers',[(0,0,.83,.15,.095),(0,.01,.89,.185,.108),(0,.012,.96,.171,.109)],pants,r)
 for a,y in [(-1,-.075),(1,.08)]:
  rest=((a*.093,.010,.90),(a*.112,y*.65,.48),(a*.12,y,.13))
  radii=[.099,.092,.080,.071,.066,.057,.046]
  def leg_coords(row):
   knee,ankle=row[1:3] if a==-1 else row[3:5]
   return ((a*.093,.010,.90),knee,ankle)
  if legposes:rest=leg_coords(legposes[0])
  leg=limb('Natural trouser leg',rest,radii,pants,r)
  b=root('Low profile work shoe');b.parent=r;b.location=(rest[-1][0],rest[-1][1],rest[-1][2]-.13)
  if legposes:
   leg.shape_key_add(name='Rest',from_mix=False);ks=[]
   for i,row in enumerate(legposes[1:]):
    k=leg.shape_key_add(name='Step '+str(i),from_mix=False)
    for v,x in zip(k.data,limb_vertices(*leg_coords(row),radii)):v.co=x
    ks.append(k)
   for i,row in enumerate(legposes):
    f=frac(row[0]);ankle=leg_coords(row)[-1]
    key(b,'location',(ankle[0],ankle[1],ankle[2]-.13),f)
    for j,k in enumerate(ks):
     k.value=1 if i==j+1 else 0;k.keyframe_insert(data_path='value',frame=f)
  loft('Shoe upper',[(0,-.023,.045,.067,.128),(0,-.018,.080,.067,.119),(0,.005,.115,.060,.075),(0,.015,.15,.046,.049)],rubber,b)
  cube('Sole',(0,-.021,.022),(.139,.25,.028),rubber,.013,b)
  for zz in [.092,.108]:rod('Shoe lacing',(-.038,-.048,zz),(.038,-.048,zz),.0028,stripe,.0028,8,b)
 cloth=safety if vest else shirt
 loft('Tapered athletic torso',[(0,.01,.91,.173,.10),(0,.015,.95,.177,.107),(0,.017,1.02,.165,.111),(0,.022,1.11,.173,.116),(0,.023,1.20,.191,.122),(0,.021,1.29,.213,.123),(0,.019,1.355,.211,.096),(0,.016,1.405,.141,.077),(0,.012,1.43,.068,.053)],cloth,r,28)
 if vest:
  for xx in [-.106,.106]:
   cube('Reflective vertical strip',(xx,-.099,1.18),(.037,.008,.31),stripe,.005,r)
  cube('Reflective waist stripe',(0,-.095,.98),(.31,.008,.032),stripe,.002,r)
 else:
  rod('Jacket zipper',(0,-.101,.98),(0,-.108,1.38),.0032,rubber,.0032,8,r)
  for a in [-1,1]:
   cube('Cloth flat welt',(a*.095,-.102,1.20),(.111,.012,.064),shirt,.012,r)
 # Neck embedded in shoulder collar, realistic skull and subtle face.
 rod('Neck',(0,.005,1.401),(0,-.005,1.489),.047,skinmat,.043,20,r)
 h=root('Head rig');h.parent=r;h.location=(0,-.004,1.467)
 loft('Skull jaw cheek anatomy',[(0,.003,0,.034,.043),(0,-.009,.022,.052,.059),(0,-.005,.052,.074,.075),(0,.002,.094,.083,.084),(0,.008,.132,.085,.082),(0,.012,.17,.073,.071),(0,.013,.205,.038,.045)],skinmat,h,28)
 sph('Nose',(0,-.087,.074),(.016,.023,.023),skinmat,20,14,h)
 rod('Lips',(-.021,-.075,.038),(.021,-.075,.038),.0037,mat('Natural lips '+name,(.23,.09,.065),.72),.0037,14,h)
 for a in [-1,1]:
  sph('Ear',(a*.082,.010,.082),(.014,.023,.031),skinmat,20,14,h)
  sph('Eye',(a*.034,-.077,.105),(.016,.005,.008),white,16,10,h)
  sph('Pupil',(a*.034,-.082,.104),(.006,.004,.006),hair,14,10,h)
  o=sph('Brow',(a*.035,-.075,.125),(.022,.0045,.0046),hair,16,10,h);o.rotation_euler.y=a*.13
 loft('Hair cap',[(0,.018,.127,.080,.080),(0,.015,.153,.089,.084),(0,.015,.184,.078,.072),(0,.018,.214,.038,.044)],hair,h,28)
 for a in [-1,1]:sph('Hair side',(a*.077,.024,.120),(.014,.036,.040),hair,16,12,h)
 if helmet:
  loft('Safety hard hat',[(0,.010,.146,.103,.105),(0,.012,.180,.104,.102),(0,.014,.217,.080,.080),(0,.017,.239,.035,.041)],helmet,h,28)
  sph('Helmet visor',(0,-.031,.147),(.109,.132,.012),helmet,28,12,h)
 # Poses indicate elbow and wrist for both arms (local facing -Y). Continuous deforming sleeve mesh.
 if poses is None:poses=[(0,(-.23,-.025,1.08),(-.182,-.10,.86),(.23,-.04,1.08),(.18,-.11,.87),.06),(1,(-.23,-.025,1.08),(-.185,-.17,.90),(.24,-.055,1.09),(.18,-.14,.90),.12)]
 for side in [-1,1]:
  off=1 if side<0 else 3
  def coords(row):return ((side*.194,.019,1.32),row[off],row[off+1])
  rs=[.074,.069,.059,.056,.049,.042,.035]
  o=limb('Continuous articulated sleeve',coords(poses[0]),rs,shirt,r)
  o.shape_key_add(name='Base',from_mix=False)
  ks=[]
  for i,row in enumerate(poses[1:]):
   k=o.shape_key_add(name='Pose '+str(i+1),from_mix=False)
   for v,x in zip(k.data,limb_vertices(*coords(row),rs)):v.co=x
   ks.append(k)
  for i,row in enumerate(poses):
   f=frac(row[0])
   for j,k in enumerate(ks):
    k.value=1 if i==j+1 else 0;k.keyframe_insert(data_path='value',frame=f)
  hand=handshape(r,skinmat)
  for row in poses:
   a,b,c=coords(row)
   dr=(Vector(c)-Vector(b)).normalized()
   # Local hand axis -Z continues from wrist toward fingers.
   key(hand,'location',tuple(c),frac(row[0]));key(hand,'rotation_euler',dr.to_track_quat('-Z','Y').to_euler(),frac(row[0]))
 for row in poses:key(h,'rotation_euler',(row[5],0,0.03*sin(row[0]*pi)),frac(row[0]))
 return r

def steps(duration,travel,start=(0,0,0),scale=1,step_len=.57,begin=.0,end=1.0,angle=0):
 # Forward motion is local -Y; planted ankles oppose trunk displacement. 24fps, key every ~3 frames.
 rows=[]; loc=[]; speed=travel/max(.01,(end-begin)*duration); period=2*step_len/max(.01,speed)
 n=max(4,int(duration*8))
 for i in range(n+1):
  q=i/n;v=max(0,min(1,(q-begin)/max(.001,end-begin)))
  distance=travel*v
  t=v*(end-begin)*duration
  moving=begin<q<end and distance>0.01
  bob=.018*(1-cos(4*pi*t/period)) if moving else 0
  ankles=[];knees=[]
  for side,offset in [(-1,0),(1,.5)]:
   phase=(t/period+offset)%1
   if not moving:
    dy=(-.13 if side==-1 else .12);lift=0
   elif phase<.5:
    dy=-step_len*.5+step_len*(phase/.5);lift=0
   else:
    f=(phase-.5)/.5;dy=step_len*.5-step_len*(f*f*(3-2*f));lift=.15*sin(pi*f)
   a=(side*.115,dy/scale,(.13+lift-bob)/scale)
   k=(side*.112,dy*.42/scale-.065-(.075 if lift else 0),.50-.027*abs(dy)/step_len-.045*(lift/.15))
   knees.append(k);ankles.append(a)
  rows.append((q,knees[0],ankles[0],knees[1],ankles[1]))
  loc.append((q,(start[0]+sin(angle)*distance,start[1]-cos(angle)*distance,start[2]+bob)))
 return rows,loc
def actor_move(obj,loc):
 for q,pos in loc:key(obj,'location',pos,frac(q))
 # Linear root path, smoother limb key transitions. Prevent start and stop oscillation.
 if obj.animation_data and obj.animation_data.action:
  for fc in obj.animation_data.action.fcurves:
   if fc.data_path=='location':
    for k in fc.keyframe_points:k.interpolation='LINEAR'

def pmap(f,el,wl,er,wr,head=.08):return (f,el,wl,er,wr,head)
def both(f,y,z,spread=.16,elz=1.12,ely=-.19,hd=.06):
 return pmap(f,(-.25,ely,elz),(-spread,y,z),(.25,ely,elz),(spread,y,z),hd)
def woodfloor(w,d):
 floor(w,d,timber,.024)
 for i in range(int(w/.23)+1):
  x=-w/2+i*.23;cube('Oak floor seam',(x,3,.026),(.005,d,.003),wooddark,0)
def home():
 room(7.0,12,3.4,creamwall);woodfloor(6.9,12);ceiling(7,(1,5.5),3.25,145)
 for x in [-3.2,3.2]:
  cube('Painted door frame',(x*.995,4.0,1.51),(.12,2.4,2.72),white,.015)
 for y in [1.3,2.5,3.7]:
  cube('Base cabinet',(-2.83,y,.50),(1.08,1.14,1.0),teal,.016)
  cube('Stone countertop',(-2.83,y,1.04),(1.12,1.16,.077),white,.018)
  cube('Wood overhead cabinet',(-2.83,y,2.43),(1.02,1.10,.84),timber,.012)
  rod('Cabinet handle',(-2.26,y-.26,.66),(-2.26,y+.26,.66),.012,steel)
 cube('Sink rim',(-2.83,1.3,1.10),(.61,.61,.06),steel,.027)
 rod('Tall kitchen faucet',(-2.94,1.53,1.10),(-2.94,1.53,1.49),.020,steel)
 rod('Faucet spout',(-2.94,1.53,1.48),(-2.56,1.53,1.48),.018,steel)
 lamp('AREA',(1.9,.0,2.7),500,(1,.78,.48),2.7,(0,3,1));lamp('AREA',(-2.3,3.6,2.9),250,(.63,.83,1),2,(0,3,1))
def reinforced_door(p=(0,4.5,0),m=timber):
 x,y,z=p
 cube('Solid wall section',(x-1.8,y+.15,1.7),(2.1,.28,3.4),creamwall,.012)
 cube('Solid wall section',(x+1.8,y+.15,1.7),(2.1,.28,3.4),creamwall,.012)
 cube('Door header',(x,y+.15,2.83),(1.38,.28,1.14),creamwall,.01)
 for xx in [-.67,.67]:cube('Sturdy frame',(x+xx,y,1.15),(.10,.18,2.31),steel,.012)
 cube('Top jamb',(x,y,2.29),(1.42,.18,.11),steel,.012)
 dr=root('Door hinge root',(x-.60,y,0))
 cube('Solid door panel',(.60,0,1.13),(1.18,.105,2.25),m,.015,dr)
 for zz in [.43,1.85]:cube('Join panel',(.60,-.057,zz),(1.02,.014,.04),wooddark,.006,dr)
 return dr
def handle(p):
 r=root('Brushed lever handle',p)
 rod('Handle axle',(0,.020,0),(0,-.075,0),.025,steel,.022,20,r)
 rod('Lever grip',(0,-.075,0),(.18,-.075,.0),.019,steel,.018,24,r)
 return r
def fridge(p):
 r=root('Stainless refrigerator',p)
 cube('Main cabinet',(0,0,1.08),(1.14,.69,2.16),steel,.036,r)
 cube('Brushed double door',(0,-.362,1.43),(1.10,.065,1.40),white,.022,r)
 cube('Lower freezer drawer',(0,-.362,.33),(1.10,.065,.58),white,.022,r)
 rod('Main handle',(.40,-.414,1.11),(.40,-.414,1.87),.018,black,parent=r)
 rod('Lower freezer pull',(-.34,-.414,.56),(.34,-.414,.56),.018,black,parent=r)
 return r
def industrial(w=9,d=17):
 room(w,d,4.6);ceiling(w,(-2,2,6,10),4.42,310)
 for x in [-w*.42,w*.42]:
  for y in [-1,4,9]:
   cube('Structural support',(x,y,2.23),(.20,.21,4.46),steel,.012)
   cube('Safety base',(x,y,.40),(.22,.22,.80),orange,.005)
 for y in range(-3,11,2):
  cube('Safety floor line',(0,y,.009),(.05,1.6,.008),orange,0)
 lamp('AREA',(2.6,-1,3.6),720,(.67,.82,1),3,(0,3,1));lamp('AREA',(-2.7,4,3.3),540,(1,.72,.37),3,(0,3,1))
def city_background():
 # Original layered background with detailed windows; characters are real geometry in foreground.
 for i in range(11):
  x=-16+i*3.1;y=20+random.uniform(-2,7);h=random.uniform(5,13);w=random.uniform(2.6,3.2)
  ma=wall if i%3 else creamwall;cube('Distant urban building',(x,y,h*.5),(w,4,h),ma,.025)
  for zz in range(2,int(h),2):
   for xx in [-.65,.55]:cube('Reflecting building window',(x+xx,y-2.01,zz),(.65,.026,.95),glass,.006)
def board(txt,p,w=2.3):
 cube('Signboard',p,(w,.064,.46),teal,.018);label('Korean signage',txt,(p[0],p[1]-.038,p[2]),.17,white)
# Eight original animated environments.
if stage==0:
 home(); dr=reinforced_door((0,4.5,0))
 r=handle((.31,4.37,1.025))
 pose=[both(0,-.15,.95,.15,1.09,-.09,.03),pmap(.16,(-.24,-.05,1.09),(-.19,-.12,.91),(.22,-.21,1.10),(.19,-.52,1.025),.18),pmap(.205,(-.24,-.05,1.09),(-.19,-.12,.92),(.25,-.16,1.12),(.19,-.325,1.055),.14),pmap(.28,(-.25,-.20,1.12),(-.12,-.28,1.19),(.24,-.18,1.11),(.17,-.33,1.19),.24),both(1,-.15,.95,.15,1.09,-.09,.13)]
 actor('Protagonist at door',(.48,3.89,0),pi,olive,1,poses=pose)
 for q,pos,rot in [(0,(.31,4.37,1.025),(0,0,0)),(.16,(.31,4.37,1.025),(0,0,0)),(.185,(.31,4.22,1.05),(0,.28,.1)),(.21,(.31,4.16,1.14),(.45,.35,.5)),(.27,(.49,4.03,.035),(1.4,.6,1.1)),(1,(.49,4.03,.035),(1.4,.6,1.1))]:
  key(r,'location',pos,frac(q));key(r,'rotation_euler',rot,frac(q))
 # Open kitchen / closeup of disconnected hardware, then person reacts.
 shots=[((2.85,.85,1.61),(.38,3.92,1.10),34),((2.36,3.10,1.31),(.37,4.23,1.08),35),((1.99,1.6,1.42),(.43,4.03,.91),36)]
elif stage==1:
 home();r=fridge((.20,3.80,0))
 pose=[both(0,-.20,1.08,.15,1.13,-.12,.04),both(.05,-.39,1.24,.18,1.19,-.24,.22),both(.10,-.47,1.24,.18,1.19,-.24,.24),both(.22,-.47,1.24,.18,1.19,-.24,.24),both(.25,-.36,1.20,.18,1.18,-.24,.14),both(.32,-.17,1.05,.16,1.10,-.13,.04),both(.50,-.26,1.19,.20,1.22,-.17,-.06),both(.66,-.13,.99),both(1,-.13,.99)]
 leg,loc=steps(N/24,1.10,start=(-.64,3.80,0),scale=.72,step_len=.40,begin=.10,end=.23,angle=pi/2)
 child=actor('Child moving refrigerator',(-.64,3.80,0),pi/2,ochre,.72,poses=pose,legposes=leg);actor_move(child,loc)
 actor('Watching parent',(2.25,4.4,0),-.6,blue,.99,poses=[both(0,-.18,.91),both(.10,-.18,.91),both(.19,-.37,1.47,.24,1.28,-.22,-.12),both(.30,-.29,1.28,.20,1.21,-.18,.10),both(.45,-.20,1.08),both(1,-.20,1.08)])
 for q,x in [(0,.20),(.10,.20),(.23,1.30),(.25,1.30),(1,1.30)]:key(r,'location',(x,3.8,0),frac(q))
 table((-.8,1.1,0),1.5,.8,.80);chair((-1.1,.2,0),pi);chair((-.3,2.05,0)); 
 shots=[((-2.05,.30,1.53),(-.18,3.8,.95),32),((-1.77,2.0,1.12),(-.37,3.79,.88),35),((-1.75,1.0,1.51),(-.02,3.83,1.04),33)]
elif stage==2:
 industrial(8.2,15);board('안전 훈련 구역',(0,9.8,3.1),2.65)
 for x in [-2.6,2.6]:
  for y in [3,7]:shelf((x,y,0),2.16,2.8)
 table((0,4.7,0),1.6,.85,.83)
 for i in range(3):
  cub=cube('Reinforced padded protective vest',(-.45+i*.44,4.55,1.0),(.32,.23,.28),navy,.065)
  sph('Protective safety helmet',(-.45+i*.44,4.95,.96),(.14,.12,.13),black)
 p=[both(0,-.19,1.0),both(.055,-.19,1.0),both(.14,-.36,1.3,.18,1.23,-.20,.12),both(.31,-.36,1.3,.18,1.23,-.20,.12),both(.39,-.26,1.16,.16,1.16,-.17,.18),both(.46,-.26,1.16,.16,1.16,-.17,.18),both(.54,-.36,1.3,.18,1.23,-.20,.12),both(.72,-.36,1.3,.18,1.23,-.20,.12),both(.81,-.15,.98),both(1,-.15,.98)]
 actor('Officer inspecting protective equipment',(.72,3.42,0),pi,navy,1,poses=p)
 ll,lp=steps(N/24,.80,start=(-1.65,3.65,0),scale=.98,step_len=.45,begin=.40,end=.57,angle=1.15)
 officer=actor('Second officer',(-1.65,3.65,0),1.15,navy,.98,poses=[both(0,-.19,.93),both(.38,-.19,.93),both(.52,-.26,1.28,.17,1.16,-.15,.14),both(.65,-.26,1.28,.17,1.16,-.15,.14),both(.78,-.2,.99),both(1,-.2,.99)],legposes=ll);actor_move(officer,lp)
 shield=root('Protected training equipment',(.71,3.90,.95));cube('Reinforced shield',(0,0,0),(.49,.055,.82),black,.045,shield);cube('Transparent observation panel',(0,-.031,.22),(.30,.010,.12),glass,.005,shield)
 for q,z in [(0,.95),(.055,.95),(.14,1.33),(.31,1.33),(.39,1.13),(.46,1.13),(.54,1.33),(.72,1.33),(.81,1.02),(1,1.02)]:key(shield,'location',(.72,3.83,z),frac(q))
 shots=[((1.88,.0,1.65),(.02,4.05,1.42),33),((1.70,1.72,1.45),(.60,3.78,1.24),40),((-2.0,1.25,1.56),(-.03,4.2,1.1),36)]
elif stage==3:
 floor(32,32,concrete);city_background()
 for side in [-1,1]:
  for y in [2,5,8]:
   cube('Scaffold vertical',(side*3,y,2.3),(.13,.13,4.6),steel,.008)
   for zz in [1,2.8,4.4]:rod('Scaffold rail',(side*3,y,zz),(side*3,y+3,zz),.037,steel)
   for zz in [1.1,2.8]:cube('Work deck',(side*3,y+1.5,zz),(1.4,2.98,.09),timber,.01)
  for j in range(5):cube('Concrete blocks',(side*2.5,10,.19+j*.36),(1.3,.62,.32),concrete,.016)
 for y in [-2,2,6,10]:
  cube('Yellow site boundary',(4.5,y,.012),(.10,3.3,.014),orange,0)
 lamp('SUN',(-6,2,9),2.3,(1,.86,.66),1,(0,3,0));lamp('AREA',(2,-3,5),420,(.64,.79,1),5,(0,4,1))
 # A single worker grasps a concrete beam, raises it, then carries it towards the camera.
 pose=[both(0,-.40,.98,.34,1.08,-.22,.19),both(.055,-.40,.98,.34,1.08,-.22,.19),both(.14,-.43,1.30,.34,1.18,-.20,.03),both(.19,-.43,1.30,.34,1.18,-.20,.03),both(.46,-.43,1.30,.34,1.18,-.20,.03),both(.52,-.52,.96,.34,1.10,-.22,.12),both(.57,-.52,.96,.34,1.10,-.22,.12),both(.65,-.16,.92,.19,1.08,-.09,.08),both(1,-.16,.92,.19,1.08,-.09,.08)]
 walk,loc=steps(N/24,3.4,start=(0,5.0,0),scale=1.06,step_len=.64,begin=.14,end=.45)
 worker=actor('Single worker carrying concrete',(0,5.0,0),0,blue,1.06,helmet=orange,vest=True,poses=pose,legposes=walk)
 actor_move(worker,loc)
 # Beam remains rigidly attached to the moving actor and follows the lifting hands.
 slab=root('Carried large concrete beam',(0,-.48,.97));slab.parent=worker
 cube('Concrete beam',(0,-.13,.09),(1.16,.27,.20),concrete,.014,slab)
 for q,y,z in [(0,-.40,.98),(.055,-.40,.98),(.14,-.43,1.30),(.19,-.43,1.30),(.46,-.43,1.30),(.52,-.52,.96),(1,-.52,.96)]:key(slab,'location',(0,y,z),frac(q))
 for i,(xx,yy,a) in enumerate([(-1.7,5.7,.6),(1.75,5.6,-.7)]):
  pp=[both(0,-.19,1.0),both(.10,-.20,1.0),both(.18,-.25,1.40,.24,1.33,-.16,-.06),both(.30,-.27,1.24,.18,1.20,-.17,.06),both(1,-.18,.99)]
  actor('Surprised construction colleague',(xx,yy,0),a,olive,1,helmet=orange,vest=True,poses=pp)
 table((0,.90,0),1.65,.65,.95,steel)
 shots=[((2.65,1.65,1.70),(0,4.2,1.03),31),((2.70,1.15,1.48),(0,3.1,1.10),31),((2.5,-1.3,1.46),(0,1.6,1.11),34),((-2.35,-.3,1.37),(0,1.65,1.14),35)]
elif stage==4:
 room(8.5,15,4.2,bluewall);floor(8.4,14.9,carpet,.015);ceiling(8.5,(-1,2.8,6.5),4.02,270)
 board('역도 훈련장',(0,9.9,3.03),2.5)
 for side in [-1,1]:
  for y in [3.3,7]:
   for z in [1.22,2.12]:rod('Squat rack crossbar',(side*1.58,y,z),(side*1.58,y+.9,z),.035,steel)
   cube('Steel rack upright',(side*1.58,y,1.35),(.09,.09,2.7),steel,.01)
  for j in range(4):rod('Dumbbell stand',(side*2.95,3.6+j*.6,.42),(side*2.95,3.6+j*.6,.77),.13,black,vertices=24)
 lamp('AREA',(2.5,.3,3.1),550,(.60,.81,1),2.8,(0,4,1.1));lamp('AREA',(-2.5,2.8,2.9),370,(1,.75,.40),2,(0,4,1.2))
 # Weightlifter's hips drop into a squat, then legs straighten in a forceful clean-and-press.
 # Keyframes are compressed around acceleration/impact; no idle arm waving.
 po=[both(0,-.38,.84,.34,1.02,-.22,.21),both(.055,-.38,.84,.34,1.02,-.22,.21),both(.12,-.35,1.36,.34,1.22,-.21,.07),both(.175,-.13,1.89,.34,1.55,-.10,-.07),both(.29,-.13,1.89,.34,1.55,-.10,-.03),both(.37,-.35,1.28,.34,1.20,-.21,.13),both(.44,-.38,.84,.34,1.02,-.22,.21),both(.54,-.38,.84,.34,1.02,-.22,.21),both(.62,-.35,1.36,.34,1.22,-.21,.07),both(.675,-.13,1.89,.34,1.55,-.10,-.07),both(.82,-.13,1.89,.34,1.55,-.10,-.03),both(.92,-.35,1.28,.34,1.20,-.21,.13),both(1,-.38,.84,.34,1.02,-.22,.21)]
 crouch=[(0,.26),(.055,.26),(.12,.05),(.175,0),(.29,0),(.37,.08),(.44,.26),(.54,.26),(.62,.05),(.675,0),(.82,0),(.92,.08),(1,.26)]
 scl=1.05;lr=[]
 for q,d in crouch:
  lr.append((q,(-.20,-.20-d*.45,.48+d*.02),(-.20,-.015,.13+d/scl),(.20,-.20-d*.45,.48+d*.02),(.20,.015,.13+d/scl)))
 lift=actor('Weightlifter',(0,4.3,.035),0,sports,scl,poses=po,pants=navy,legposes=lr)
 for q,d in crouch:key(lift,'location',(0,4.3,.035-d),frac(q))
 # Bar is derived directly from wrist coordinates, so plates don't float independently.
 bar=root('Loaded training barbell');bar.parent=lift
 rod('Chromed steel bar',(-.95,0,0),(.95,0,0),.016,steel,vertices=24,parent=bar)
 for ss in [-1,1]:
  for j,m in enumerate([redplate,greenplate,black]):
   x=ss*(.66+j*.075)
   rod('Circular weighted plate',(x-.039,0,0),(x+.039,0,0),.23-j*.025,m,vertices=40,parent=bar)
 for row in po:
  w=Vector(row[2]);e=Vector(row[1]);dr=(w-e).normalized();p=w+.04*dr
  key(bar,'location',(0,p.y,p.z),frac(row[0]))
 actor('Trainer watching',(-1.30,6.1,0),0,blue,.96,poses=[both(0,-.18,.97),both(.16,-.26,1.34,.20,1.23,-.16,.1),both(.27,-.25,1.34,.20,1.23,-.16,.1),both(.4,-.18,.97),both(.66,-.26,1.34,.20,1.23,-.16,.1),both(.87,-.18,.97),both(1,-.18,.97)])
 shots=[((2.25,1.1,1.44),(0,4.3,1.22),32),((1.45,1.85,1.31),(0,4.3,1.23),32),((-2.20,.9,1.48),(0,4.35,1.24),32),((1.2,1.7,1.4),(0,4.3,1.25),33)]
elif stage==5:
 room(8.4,16,3.55,creamwall);ceiling(8.4,(-2,2,6,10),3.38,245)
 for x in [-2.85,2.85]:
  for yy in [1.1,4.6,8.1]:
   shelf((x,yy,0),2.15,3.25)
   for z in [.28,.73,1.18,1.63]:
    for j in range(5):package((x+(.03 if x<0 else -.03),yy-1.12+j*.55,z),(.60,.40,.16),[foodred,foodtan,cream,teal][(j+int(z*3))%4],True)
 board('고단백 식품 / PROTEIN',(0,10.8,2.72),3.3)
 r=actor('Customer selecting protein',(.98,4.5,0),pi/2,blue,1,poses=[both(0,-.17,.97),both(.06,-.17,.97),both(.15,-.57,1.33,.17,1.25,-.27,.17),both(.22,-.57,1.33,.17,1.25,-.27,.17),both(.30,-.31,1.20,.17,1.17,-.17,.24),both(.49,-.31,1.20,.17,1.17,-.17,.24),both(.58,-.23,1.12,.16,1.13,-.16,.12),both(1,-.23,1.12,.16,1.13,-.16,.12)])
 item=package((1.51,4.5,1.19),(.25,.33,.13),foodred)
 for q,x,z in [(0,1.51,1.19),(.06,1.51,1.19),(.15,1.53,1.33),(.22,1.53,1.33),(.30,1.29,1.20),(.49,1.29,1.20),(.58,1.22,1.12),(1,1.22,1.12)]:key(item,'location',(x,4.5,z),frac(q))
 ll,lp=steps(N/24,2.4,start=(-1.25,6.4,0),scale=1,step_len=.55,begin=.10,end=.46,angle=0)
 shopper=actor('Other shopper',(-1.25,6.4,0),0,ochre,1,poses=[both(0,-.18,.97),both(.46,-.18,.97),both(.54,-.33,1.3,.17,1.19,-.19,.22),both(.68,-.19,1.02),both(1,-.19,1.02)],legposes=ll);actor_move(shopper,lp)
 shots=[((.05,-.9,1.67),(.3,4.7,1.22),34),((-.05,1.7,1.33),(1.25,4.45,1.17),40),((-1.9,2.15,1.52),(.5,4.5,1.04),36)]
elif stage==6:
 industrial(8.8,15);board('생활제품 내구성 시험',(0,10,3.17),3.3)
 door=reinforced_door((0,5.2,0),steel);r=handle((.31,5.06,1.03));r.parent=door;r.location=(.91,-.14,1.03)
 actor('Engineer checking new reinforced door',(.50,4.56,0),pi,blue,1,helmet=white,poses=[both(0,-.18,.97),pmap(.28,(-.24,-.03,1.07),(-.18,-.14,.90),(.24,-.26,1.11),(.19,-.48,1.02),.17),pmap(.68,(-.24,-.03,1.07),(-.18,-.14,.90),(.23,-.21,1.11),(.19,-.33,1.08),.18),both(1,-.16,.95)])
 actor('Engineer reading records',(-1.72,5.8,0),.55,olive,.97,helmet=white,poses=[both(0,-.31,1.17),both(1,-.29,1.14)])
 for q,a in [(0,0),(.24,0),(.31,-.45),(.36,-.56),(.45,-.56),(.54,0),(.66,0),(.72,-.30),(.84,-.30),(.90,0),(1,0)]:key(door,'rotation_euler',(0,0,a),frac(q))
 table((2.3,6.7,0),1.7,.84,.84);cube('Durability sample',(2.3,6.7,1.12),(.62,.46,.45),steel,.022)
 shots=[((2.1,.1,1.69),(.12,5.0,1.2),32),((1.89,3.0,1.32),(.36,5.02,1.11),40),((-2.0,2.0,1.62),(-.1,5.4,1.21),35)]
else:
 home()
 table((.0,3.5,0),1.64,1.02,.86);carton((-.36,3.36,.90),True,eggwhite,.80)
 actor('Original protagonist handling delicate egg',(.25,4.28,0),0,olive,1,poses=[both(0,-.22,1.00,.17,1.13,-.14,.18),both(.13,-.50,1.02,.13,1.14,-.28,.31),both(.21,-.43,1.24,.085,1.20,-.24,.23),both(.76,-.43,1.24,.085,1.20,-.24,.16),both(1,-.30,1.10,.12,1.15,-.17,.13)])
 egg=sph('Delicate natural egg',(.25,3.78,1.02),(.040,.04,.055),eggwhite,28,20)
 for q,y,z in [(0,3.78,1.02),(.13,3.76,1.02),(.21,3.85,1.24),(.76,3.85,1.24),(1,3.98,1.10)]:key(egg,'location',(.25,y,z),frac(q))
 chair((-.7,2.38,0),pi);chair((.80,4.32,0))
 shots=[((2.1,.12,1.55),(.13,3.8,1.20),34),((1.6,2.10,1.35),(.25,3.85,1.21),47),((.50,1.1,1.53),(.24,4.0,1.34),38),((-1.6,2.18,1.35),(.25,3.85,1.21),43),((1.25,1.40,1.53),(.24,4.0,1.34),39)]
# Physical camera changes every 3-5 seconds, with small real movement per view.
cams=[]
for j,(pos,tar,lens) in enumerate(shots):
 a=1+int(N*j/len(shots));b=int(N*(j+1)/len(shots));
 bpy.ops.object.camera_add(location=pos);cam=bpy.context.object;cam.name=f'Original camera {j+1}';cam.data.lens=lens;cam.data.clip_end=250
 key(cam,'location',pos,a);key(cam,'rotation_euler',(Vector(tar)-Vector(pos)).to_track_quat('-Z','Y').to_euler(),a)
 pp=Vector(pos)+Vector((-.43 if j%2==0 else .43,.44,-.05));tt=Vector(tar)+Vector((.02,-.22 if stage==3 else .04,0))
 if stage==3 and j<2:
  def pos_y(q):return 5.0-3.4*max(0,min(1,(q-.14)/.31))
  p0=Vector(pos);t0=Vector(tar);delta=pos_y((b-1)/(N-1))-pos_y((a-1)/(N-1));tt=t0+Vector((0,delta,0));pp=p0+Vector((-.15,delta,.08))
 key(cam,'location',pp,b);key(cam,'rotation_euler',(tt-pp).to_track_quat('-Z','Y').to_euler(),b)
 marker=s.timeline_markers.new('Shot '+str(j),frame=a);marker.camera=cam;cams.append(cam)
s.camera=cams[0]
frame=os.getenv('IRO_FRAME')
if frame:
 s.frame_set(int(frame));s.render.filepath=str(ROOT/f'strength_preview_{stage}_{frame}.png');bpy.ops.render.render(write_still=True)
else:
 s.frame_start=int(os.getenv('IRO_START','1'));s.frame_end=int(os.getenv('IRO_END',str(N)))
 out=ROOT/f'strength_frames_{stage}';out.mkdir(exist_ok=True);s.render.filepath=str(out/'f_');bpy.ops.render.render(animation=True)
