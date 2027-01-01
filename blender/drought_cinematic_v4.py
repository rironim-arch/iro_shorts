"""Original IRO cinematic drought simulation. All models are procedural."""
import bpy, math, random, os, sys
from pathlib import Path
from mathutils import Vector, Matrix
from math import sin,cos,pi
random.seed(719)
ROOT=Path(__file__).resolve().parent
ASSETS=ROOT/'assets'
stage=int(os.getenv('IRO_STAGE','0')); D=[312,192,216,264,312,264,240,360]; N=D[stage]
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
bg.inputs[0].default_value=(.46,.64,.88,1);bg.inputs[1].default_value=.30
hdri=ASSETS/('studio_small_09.hdr' if stage==7 else 'rural_asphalt_road.hdr')
if hdri.exists():
 env=nt.nodes.new('ShaderNodeTexEnvironment');env.image=bpy.data.images.load(str(hdri))
 nt.links.new(env.outputs['Color'],bg.inputs[0]);bg.inputs[1].default_value=.42 if stage!=7 else .30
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
def scalp_shell(parent,distant=False):
 # Front is -Y. The hairline is higher at the forehead, curves over both ears,
 # and descends to the nape at the back, all as one continuous watertight surface.
 # The outer surface is offset from the underlying skull to avoid z-fighting.
 profile=[(0,.003,.034,.043),(.022,-.009,.052,.059),(.052,-.005,.074,.075),(.094,.002,.083,.084),(.132,.008,.085,.082),(.17,.012,.073,.071),(.205,.013,.038,.045),(.218,.014,.003,.003)]
 def outline(z):
  for lo,hi in zip(profile,profile[1:]):
   if z<=hi[0]:
    t=max(0,min(1,(z-lo[0])/(hi[0]-lo[0])))
    return tuple(lo[k]+(hi[k]-lo[k])*t for k in range(1,4))
  return profile[-1][1:]
 vs=[];fs=[];sides=48;rings=14
 for row in range(rings):
  q=row/rings
  for j in range(sides):
   t=j*2*pi/sides;front=cos(t)
   if distant:
    # Ellipsoidal cap fitted to the distant-person head at z=1.53.
    lower=1.12+1.13*(1-front)/2
    polar=lower*(1-q)
    x=.087*sin(polar)*sin(t);y=-.087*sin(polar)*cos(t);z=1.53+.109*cos(polar)
   else:
    # nape at 5 cm, temples above the ears, forehead at 14 cm.
    low=.016+.126*((front+1)/2)**.93
    if abs(front)<.35:low=max(low,.102)
    low+=.003*sin(3*t)*max(0,front)
    z=low+(.218-low)*q
    cy,rx,ry=outline(z);pad=.006+.003*sin(pi*q)
    x=(rx+pad)*sin(t);y=cy-(ry+pad)*cos(t)
   vs.append((x,y,z))
 for row in range(rings-1):
  for j in range(sides):
   a=row*sides+j;b=row*sides+(j+1)%sides
   fs.append((a,b,b+sides,a+sides))
 top=len(vs);vs.append((0,0 if distant else .014,1.64 if distant else .221))
 for j in range(sides):fs.append(((rings-1)*sides+j,(rings-1)*sides+(j+1)%sides,top))
 o=mesh('Full short haircut with covered back and nape',vs,fs,hair,parent)
 for p in o.data.polygons:p.use_smooth=True
 mod=o.modifiers.new('Smooth scalp contours','SUBSURF');mod.levels=1;mod.render_levels=1
 solid=o.modifiers.new('Thin scalp edge thickness','SOLIDIFY');solid.thickness=.003;solid.offset=-1
 return o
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
 scalp_shell(h)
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

# Drought-specific original environments and animated props.
sand=mat('Weathered baked earth',(.38,.24,.12),.91,0,.36,15,variation=.36)
silt=mat('Exposed reservoir silt',(.31,.22,.145),.89,0,.27,21,variation=.28)
clay=mat('Dry cracked clay',(.29,.18,.09),.88,0,.28,35)
grassfresh=mat('Fresh landscape grass',(.105,.26,.075),.84,0,.2,28,variation=.34)
grassdry=mat('Parched grass',(.39,.29,.115),.91,0,.16,35,variation=.26)
leafmat=mat('Live olive-green foliage',(.065,.21,.055),.74,0,.12,30,variation=.37)
leaflight=mat('Sunlit green foliage',(.13,.32,.075),.78,0,.13,23,variation=.30)
leafdry=mat('Drought damaged foliage',(.29,.22,.085),.88,0,.15,30,variation=.35)
bark=mat('Rough bark',(.13,.079,.038),.91,0,.29,38,variation=.40)
burnt=mat('Charred wood',(.035,.026,.018),.95,0,.21,35)
lake=mat('Reflective freshwater',(.035,.19,.26),.18,.18,.17,7,variation=.08)
ocean=mat('Coastal teal sea',(.024,.16,.22),.16,.22,.15,8,variation=.10)
roadmat=mat('Asphalt',(.068,.075,.081),.88,0,.24,48)
linewhite=mat('Road white markings',(.77,.79,.71),.69,0,.05,40)
lineyellow=mat('Traffic yellow',(.85,.55,.07),.60,0,.04,40)
sidewalk=mat('Concrete paving',(.36,.34,.32),.83,0,.15,26)
brick=mat('Brick exterior',(.35,.15,.075),.75,0,.12,30)
offwhite=mat('Architectural cream stucco',(.57,.55,.48),.74,0,.14,25)
glassblue=mat('Reflective blue facade glazing',(.06,.16,.23),.22,.33,.05,90)
carcols=[mat('Car finish '+str(i),c,.30,.25,.035,100) for i,c in enumerate([(.54,.055,.028),(.055,.22,.48),(.65,.62,.53),(.055,.075,.10),(.17,.43,.30),(.48,.34,.09)])]
jugmat=mat('Blue transparent plastic water jug',(.035,.28,.51),.24,.10,.07,45)
flame0=mat('Orange flame',(.95,.16,.012),.35,0,0,1,3.5)
flame1=mat('Yellow hot flame',(.97,.59,.035),.31,0,0,1,5.5)
def keylinear(obj,path,items):
 for q,val in items:key(obj,path,val,frac(q))
 if obj.animation_data and obj.animation_data.action:
  for fc in obj.animation_data.action.fcurves:
   if fc.data_path==path:
    for kp in fc.keyframe_points:kp.interpolation='LINEAR'
def ground(w,d,p=(0,0,0),m=sand):
 return cube('Terrain base',(p[0],p[1],p[2]-.12),(w,d,.24),m,.005)
def daylight(tone='day',target=(0,3,1)):
 if tone=='fire':
  lamp('SUN',(-14,-7,15),2.9,(1,.68,.40),1,target);lamp('AREA',(5,-9,9),600,(.80,.77,.63),8,target)
 elif tone=='dry':
  lamp('SUN',(-14,-9,20),3.5,(1,.85,.59),1,target);lamp('AREA',(10,-7,8),500,(.80,.87,1),8,target)
 else:
  lamp('SUN',(-10,-9,17),3.1,(1,.91,.76),1,target);lamp('AREA',(7,-5,7),520,(.69,.83,1),7,target)
ROAD=None
ROUTES=[]
def road(p,w=7,l=40,angle=0,lanes=2):
 global ROAD
 ROAD={'origin':p,'width':w,'length':l,'angle':angle}
 r=root('Road surface',p);r.rotation_euler.z=angle
 cube('Road foundation and continuous support',(0,0,-.31),(w+2.55,l,.62),sidewalk,.025,r)
 cube('Paved roadway',(0,0,.025),(w,l,.05),roadmat,.005,r)
 for side in [-1,1]:
  cube('Road edge',(side*(w/2-.21),0,.058),(.12,l,.007),linewhite,0,r)
  cube('Raised sidewalk',(side*(w/2+.68),0,.08),(1.28,l,.16),sidewalk,.012,r)
  for y in range(-int(l/2)+1,int(l/2),3):
   cube('Pavement joint',(side*(w/2+.68),y,.162),(1.28,.018,.005),concrete,0,r)
 for y in range(-int(l/2)+2,int(l/2),4):
  cube('Lane dash',(0,y,.058),(.12,1.9,.008),lineyellow,0,r)
 return r
def car(p,angle=0,col=0,van=False):
 r=root('Moving vehicle',p);r.rotation_euler.z=angle
 m=carcols[col%len(carcols)];L=4.2 if not van else 4.7;W=1.85
 # Rounded, tapered sedan profiles with proper inclined front/rear glazing.
 if van:
  cube('Vehicle chassis',(0,0,.66),(W,L,.53),m,.15,r)
  cube('Van upper',(0,.25,1.44),(W*.93,L*.72,1.12),m,.13,r)
  cube('Van windshield',(0,-1.40,1.53),(W*.84,.075,.62),glassblue,.043,r)
  for xx in [-.88,.88]:cube('Van side glass',(xx,-.6,1.56),(.045,.68,.52),glassblue,.022,r)
 else:
  # 8 cross-sections describe the front bumper, hood, shoulders and trunk.
  vs=[];fs=[];profiles=[(-2.10,.69,.43,.83),(-1.94,.85,.37,.96),(-1.45,.92,.37,1.01),(-.72,.94,.37,1.02),(.25,.94,.37,1.05),(1.09,.92,.37,1.00),(1.90,.85,.40,.94),(2.11,.68,.50,.76)]
  for y,w,z0,z1 in profiles:
   vs.extend([(-w*.78,y,z0),(-w,y,z0+.12),(-w,y,z1-.14),(-w*.73,y,z1),(w*.73,y,z1),(w,y,z1-.14),(w,y,z0+.12),(w*.78,y,z0)])
  for i in range(len(profiles)-1):
   for k in range(8):fs.append((i*8+k,i*8+(k+1)%8,(i+1)*8+(k+1)%8,(i+1)*8+k))
  fs.extend([tuple(range(8))[::-1],tuple(range(56,64))])
  body=mesh('Sculpted sedan chassis',vs,fs,m,r)
  q=body.modifiers.new('Curved painted panels','BEVEL');q.width=.065;q.segments=3;body.modifiers.new('Smooth panel normals','WEIGHTED_NORMAL')
  # Front windshield slopes back, rear windshield slopes forward; side panes follow the roof.
  cabin=[(-.72,-.82,1.015),(.72,-.82,1.015),(-.58,-.35,1.59),(.58,-.35,1.59),(-.72,1.18,1.035),(.72,1.18,1.035),(-.58,.68,1.57),(.58,.68,1.57)]
  mesh('Sloped windshield and side glass',cabin,[(0,1,3,2),(4,6,7,5),(0,2,6,4),(1,5,7,3)],glassblue,r)
  roof=mesh('Painted curved roof',[( - .6,-.39,1.58),(.6,-.39,1.58),(.6,.72,1.56),(-.6,.72,1.56),(-.55,-.30,1.65),(.55,-.30,1.65),(.55,.62,1.63),(-.55,.62,1.63)],[(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7)],m,r)
  q=roof.modifiers.new('Soft roof trim','BEVEL');q.width=.025;q.segments=2
  for x in [-1,1]:
   rod('Door window pillar',(x*.65,.11,1.03),(x*.59,.11,1.57),.027,m,vertices=10,parent=r)
   cube('Door handle',(x*.943,.25,.96),(.035,.18,.04),steel,.009,r)
   cube('Side mirror',(x*.99,-.65,1.15),(.22,.18,.11),m,.035,r)
 for xx in [-.87,.87]:
  for yy in [-1.26,1.26]:
   rod('Rubber wheel',(xx-.14,yy,.35),(xx+.14,yy,.35),.32,rubber,vertices=24,parent=r)
   rod('Wheel rim',(xx-.16,yy,.35),(xx+.16,yy,.35),.18,steel,vertices=18,parent=r)
 for xx in [-.58,.58]:
  cube('Front lamp',(xx,-L/2-.01,.83),(.40,.035,.18),lightwhite,.04,r)
  cube('Rear lamp',(xx,L/2+.01,.82),(.39,.035,.16),red,.03,r)
 cube('License plate',(0,L/2+.025,.57),(.45,.03,.12),white,.008,r)
 return r
def drive(p,angle,dist,col=0,van=False,q0=0,q1=1):
 # Every animated vehicle must be fully inside a road lane from its first to last frame.
 # A strict numerical check covers all 24fps positions and car footprint, not just preview frames.
 assert ROAD is not None, 'No supporting road for vehicle'
 dx=sin(angle)*dist;dy=-cos(angle)*dist;end=(p[0]+dx,p[1]+dy,p[2])
 a=ROAD['angle'];ox,oy,oz=ROAD['origin'];w=ROAD['width'];L=ROAD['length']
 def local(pos):
  x,y=pos[0]-ox,pos[1]-oy
  return (x*cos(a)+y*sin(a),-x*sin(a)+y*cos(a))
 assert abs(sin(angle-a))<.00001, ('Wrong road direction',p,angle,a)
 assert abs(p[2]-oz-.06)<.015, ('Vehicle not on road surface',p,oz)
 halfw=1.13;halfl=2.39 if van else 2.17
 positions=[]
 for f in range(N):
  t=f/max(1,N-1);q=max(0,min(1,(t-q0)/max(.001,q1-q0)))
  x,y=local((p[0]+dx*q,p[1]+dy*q,p[2]))
  assert abs(x)+halfw<=w*.5-.17 and abs(y)+halfl<=L*.5-.27, ('Vehicle leaves asphalt',stage,f,x,y,w,L)
  # Check existing routes in the same lane, including bumper clearance.
  for prev in ROUTES:
   px,py=prev['positions'][f]
   assert abs(x-px)>=halfw+prev['halfw']+.06 or abs(y-py)>=halfl+prev['halfl']+.16, ('Overlapping cars',stage,f,x,y,px,py)
  positions.append((x,y))
 ROUTES.append({'positions':positions,'halfw':halfw,'halfl':halfl})
 r=car(p,angle,col,van)
 keylinear(r,'location',[(0,p),(q0,p),(q1,end),(1,end)])
 return r
def tree(p,h=3.5,dry=False,burn=False,leaves=True):
 r=root('Landscape tree',p);sc=h/3.5;r.scale=(sc,)*3
 m=burnt if burn else bark
 rod('Tapered trunk',(0,0,0),(.04,0,2.45),.17,m,.075,12,r)
 for i in range(4):
  th=i*pi*.50+random.uniform(-.35,.35);x,y=cos(th)*.72,sin(th)*.72
  rod('Branch',(0,0,1.48),(x,y,2.64),.065,m,.025,8,r)
 if leaves and not burn:
  for i in range(5):
   th=i*pi*2/5;xx=.53*cos(th);yy=.53*sin(th)
   a=sph('Canopy irregular cluster',(xx,yy,2.72+random.uniform(-.16,.25)),(.70,.62,.73),leafdry if dry else (leafmat if i%2 else leaflight),12,8,r)
  sph('Crown',(0,0,3.14),(.76,.7,.73),leafdry if dry else leafmat,14,10,r)
 else:
  for i in range(2):
   th=random.random()*pi*2;rod('Bare branch',(0,0,2.12),(cos(th)*.9,sin(th)*.9,3.2),.04,m,.013,8,r)
 return r
def boxbuilding(p,w=4,d=5,h=10,base=offwhite,windows=True):
 r=root('Apartment building',p)
 cube('Building mass',(0,0,h/2),(w,d,h),base,.025,r)
 cube('Foundation',(0,0,.23),(w+.1,d+.1,.46),concrete,.01,r)
 cube('Roof parapet',(0,0,h+.11),(w+.12,d+.12,.22),steel,.02,r)
 for x,y in [(0,0),(w*.26,d*.28)]:
  cube('Roof ventilation',(x,y,h+.40),(.85,.80,.56),plastic,.03,r)
 if windows:
  cols=max(2,int(w/1.35));rows=max(2,int(h/2.35))
  for j in range(rows):
   z=1.45+j*2.27
   for i in range(cols):
    x=(i-(cols-1)/2)*w/(cols+.2)
    cube('Window surround',(x,-d/2-.02,z),(.88,.055,1.20),steel,.006,r)
    cube('Window glass',(x,-d/2-.054,z),(.74,.025,1.02),glassblue,.002,r)
    cube('Window sill',(x,-d/2-.10,z-.59),(.97,.16,.09),offwhite,.003,r)
   for x in [-w/2-.025,w/2+.025]:
    for y in [-d*.23,d*.23]:cube('Side window',(x,y,z),(.06,.80,1.05),glassblue,.003,r)
 return r
def towerrow(y=18,x0=-16,n=7,dry=False):
 for i in range(n):
  w=random.uniform(3.8,5.3);h=random.uniform(7,15)
  boxbuilding((x0+i*5.6,y+random.uniform(-1.5,1.5),0),w,random.uniform(4,6),h,[offwhite,wall,brick][i%3])
def moving_person(name,p,ang,dist,shirt=blue,scale=1.,q0=.0,q1=1.0,carry=False):
 # Two or three articulating walkers in each foreground, with continuous trousers and planted shoes.
 dur=N/24
 leg,loc=steps(dur,dist,start=p,scale=scale,step_len=.58*scale,begin=q0,end=q1,angle=ang)
 pp=[both(0,-.23,.94,.15,1.10,-.13,.06),both(1,-.23,.94,.15,1.10,-.13,.06)]
 if carry:pp=[both(0,-.30,1.07,.14,1.10,-.16,.10),both(1,-.30,1.07,.14,1.10,-.16,.10)]
 else:
  n=max(2,int(dur*2.2))
  pp=[]
  for k in range(n+1):
   q=k/n;wave=sin(k*pi/2)*.12
   pp.append(pmap(q,(-.21,-.05-wave,1.08),(-.17,-.10-wave,.88),(.21,-.05+wave,1.08),(.17,-.10+wave,.88),.055))
 a=actor(name,p,ang,shirt,scale,poses=pp,legposes=leg);actor_move(a,loc)
 if carry:
  r=root('Water container',(0,-.38,.96));r.parent=a
  cube('Plastic water jerrycan body',(0,0,0),(.285,.19,.28),jugmat,.035,r)
  rod('Integral handle',(-.07,0,.18),(.07,0,.18),.025,plastic,parent=r)
  rod('Cap',(.085,0,.14),(.085,0,.19),.038,white,vertices=12,parent=r)
 return a
def distant_person(p,angle,dist,shirt=blue,q0=0,q1=1,scale=1):
 # Low-detail background person, not intended for closeups.
 r=root('Distant pedestrian',p);r.rotation_euler.z=angle;r.scale=(scale,)*3
 sph('Coat body',(0,0,1.12),(.16,.11,.25),shirt,12,8,r)
 sph('Head',(0,0,1.53),(.08,.08,.10),skin,16,12,r)
 scalp_shell(r,distant=True)
 legs=[]
 for side in [-1,1]:
  h=root('Leg pivot',(side*.085,0,.90));h.parent=r
  rod('Trouser',(0,0,-.04),(0,0,-.73),.062,denim,vertices=8,parent=h)
  cube('Shoe',(0,-.055,-.79),(.11,.20,.09),rubber,.015,h);legs.append(h)
  rod('Sleeve',(side*.15,0,1.28),(side*.19,-.055,.97),.045,shirt,parent=r)
  sph('Hand',(side*.19,-.055,.94),(.038,.03,.05),skin,10,6,r)
 keylinear(r,'location',[(0,p),(q0,p),(q1,(p[0]+sin(angle)*dist,p[1]-cos(angle)*dist,p[2])),(1,(p[0]+sin(angle)*dist,p[1]-cos(angle)*dist,p[2]))])
 if dist:
  cycles=max(1,int(dist/.9))
  for side,h in enumerate(legs):
   for i in range(cycles*4+1):
    q=q0+(q1-q0)*i/(cycles*4);key(h,'rotation_euler',(.36*sin(i*pi/2+side*pi),0,0),frac(q))
 return r
def drycracks(center=(0,0,0),w=15,d=15,n=95):
 # Fine irregular dry-ground fissures, explicitly above ground; not coplanar with the terrain.
 x0,y0,z=center
 for j in range(n):
  x=x0+random.uniform(-w/2,w/2);y=y0+random.uniform(-d/2,d/2);a=random.uniform(0,2*pi);l=random.uniform(.15,.55)
  rod('Dry soil fissure',(x,y,z+.006),(x+l*cos(a),y+l*sin(a),z+.006),.014,wooddark,vertices=5)
def reservoir(level0,level1,dry=False):
 # Fixed physical basin topography, water surface intersects the terrain as the level falls.
 vs=[];fs=[];nx=65;ny=63
 def height(x,y):
  rr=(x/11)**2+((y-9)/12)**2
  return -3.3+4.85*(1-math.exp(-1.6*rr))+.045*sin(x*.80)*cos(y*.58)
 for j in range(ny):
  y=-20+j*59/(ny-1)
  for i in range(nx):
   x=-42+i*84/(nx-1);vs.append((x,y,height(x,y)))
 for j in range(ny-1):
  for i in range(nx-1):
   a=j*nx+i;fs.append((a,a+1,a+nx+1,a+nx))
 o=mesh('Continuous eroding reservoir basin',vs,fs,silt)
 for m in [sand,grassdry if dry else grassfresh,bark]:o.data.materials.append(m)
 for f in o.data.polygons:
  h=sum(o.data.vertices[i].co.z for i in f.vertices)/4
  f.material_index=0 if h<-.75 else 1 if h<.75 else 2
  f.use_smooth=True
 r=cube('Shrinking actual water surface',(0,9,level0),(27,29,.025),lake,0)
 keylinear(r,'location',[(0,(0,9,level0)),(.36 if dry else 1,(0,9,level1)),(1,(0,9,level1))])
 # Physical high-water gauge at the side of the lake (not a numerical climate prediction).
 cube('Reservoir retaining wall',(11.6,9,-.70),(.30,13,4.1),concrete,.03)
 for i in range(7):cube('Water-level gauge',(10.98,7,-2.5+i*.55),(.10,.38,.035),white if i%2 else red,0)
 for x,y,h in [(-16,6,3.5),(-13,-1,3.8),(14,0,3.6),(16,9,4),(10,24,3.8),(-15,20,3.9),(-8,26,3.2),(2,27,3.9),(17,25,4),(-19,13,4)]:
  tree((x,y,height(x,y)),h,dry=dry)
 # Layered hills as actual 3D geometry.
 for i in range(8):
  h=sph('Distant topography',(-36+i*10.5,31+random.uniform(0,4),1.2),(9.7,8.6,random.uniform(4.2,7.8)),grassdry if dry else grassfresh,20,12)
 for x,y,h in [(-18,27,4.2),(-12,28,3.6),(-7,27,3.8),(8,28,3.1),(13,26,4.1),(17,29,4.2),(18,15,3.9),(-20,18,3.5)]:tree((x,y,height(x,y)),h,dry=dry)
 road((0,-5.3,1.56),6.4,76,pi/2)
 # Lake-side guardrail is beyond the sidewalk and closed to all vehicles.
 for x in range(-36,37,3):
  rod('Waterfront guardrail post',(x,-.92,1.73),(x,-.92,2.48),.038,steel,vertices=10)
  rod('Waterfront continuous rail',(x,-.92,2.42),(min(x+3,38),-.92,2.42),.048,steel,vertices=10)

 for x in [-12,-5,3,11]:tree((x,-1.25,1.48),2.8,dry=dry)
 daylight('dry' if dry else 'day',(0,7,0))
 return r
# --- Episode shots: each stage has real spatial or environmental motion. ---
if stage==0:
 reservoir(.45,.42,False)
 # Busy bright park promenade beside the full lake.
 for x in [-5.5,3.5]:
  cube('Park wooden bench seat',(x,-1.05,1.93),(1.65,.46,.12),timber,.02)
  cube('Park bench back',(x,-.82,2.18),(1.65,.09,.43),timber,.025)
  for xx in [-.58,.58]:cube('Park bench leg',(x+xx,-1.05,1.72),(.09,.30,.32),steel,.013)
 for i in range(4):drive((-20+i*9,-6.85,1.62),pi/2,24,i,False,0,1)
 for i in range(3):drive((20-i*12,-3.76,1.62),-pi/2,20,i+3,False,0,1)
 moving_person('Father walking on lakeside promenade',(6.0,-1.48,1.70),-pi/2,7.0,olive,1,.02,.72)
 moving_person('Child walking beside father',(6.9,-1.73,1.70),-pi/2,7.0,ochre,.71,.02,.72)
 for j in range(4):distant_person((-9+j*4,-8.98,1.70),pi/2,6.0,carcols[j],.08,.9)
 shots=[((8,-15.5,9.5),(0,8.0,.7),30),((6.5,1.0,3.45),(0,-1.5,2.3),33),((-10,-13.0,7.5),(0,8,.5),30),((6,-12,8.0),(2,7,.5),31)]
elif stage==1:
 ground(32,36,(0,8,0),sand);daylight('dry',(0,7,0))
 # One month: limited crop stress, not a collapsed field. Most plants remain standing.
 healthy=mat('Healthy irrigated crop green',(.095,.26,.055),.83,0,.0)
 stressed=mat('Selective water-stressed crop',(.105,.26,.055),.83,0,.0)
 bs=stressed.node_tree.nodes.get('Principled BSDF')
 for q,col in [(0,(.09,.27,.045,1)),(.45,(.16,.29,.055,1)),(1,(.30,.35,.085,1))]:
  bs.inputs['Base Color'].default_value=col;bs.inputs['Base Color'].keyframe_insert(data_path='default_value',frame=frac(q))
 goodv=[];goodf=[];badv=[];badf=[]
 for j in range(14):
  x=-10.7+j*1.63
  cube('Raised earth furrow',(x,7,.047),(.96,20,.095),clay,.03)
  for k in range(28):
   y=-2+k*.70;cx=x+random.uniform(-.15,.15);cy=y+random.uniform(-.12,.12);h=random.uniform(.33,.67)
   vs,fs=(badv,badf) if (j in (1,2,6,10) and k%3!=0) else (goodv,goodf)
   # Central stems and leaf blades joined in a single light mesh.
   base=len(vs);vs.extend([(cx-.018,cy,.092),(cx+.018,cy,.092),(cx+.011,cy,h),(cx-.011,cy,h)]);fs.append(tuple(range(base,base+4)))
   for l in range(4):
    th=l*2.4+k*.18;z=.14+(l%3)*h*.19;dx,dy=cos(th),sin(th);a=len(vs)
    vs.extend([(cx,cy,z),(cx+dx*.16-dy*.09,cy+dy*.16+dx*.09,z+.11),(cx+dx*.34,cy+dy*.34,z+.06),(cx+dx*.16+dy*.09,cy+dy*.16-dx*.09,z+.10)])
    fs.append((a,a+1,a+2,a+3))
 mesh('Most crops remain healthy',goodv,goodf,healthy)
 plants=mesh('Some crops visibly wilt',badv,badf,stressed)
 keylinear(plants,'scale',[(0,(1,1,1)),(.45,(1,1,.94)),(1,(1,1,.73))])
 drycracks((0,-3.7,.02),24,3.6,18)
 # Pump at field edge and irrigation is increased to compensate.
 pl=root('Groundwater pump',(-3,-3.0,0));cube('Pump foundation',(0,0,.12),(.78,.62,.24),concrete,.025,pl)
 rod('Pump casing',(-.26,0,.42),(.26,0,.42),.24,steel,vertices=24,parent=pl)
 rod('Vertical intake',(-.34,0,0),(-.34,0,.46),.11,steel,parent=pl)
 rod('Outlet pipe',(.26,0,.42),(.65,0,.42),.08,steel,parent=pl)
 strip=cube('Irrigation water stream',(-1.78,-3.0,.035),(1.05,.14,.02),lake,.006)
 keylinear(strip,'scale',[(0,(.58,.68,.75)),(.70,(.87,.92,1)),(1,(1,1,1))])
 moving_person('Farmer walking down field edge',(-1.1,-4.4,0),-pi/2,3.2,olive,1,.06,.54)
 # Water tank, small shed and utility poles define the farm.
 cube('Agricultural shed',(11.8,9,1.6),(3.5,4.2,3.2),offwhite,.025)
 cube('Shed corrugated roof',(11.8,9,3.2),(3.85,4.5,.20),red,.02)
 for x in [-13,13]:
  for y in [0,7,14]:rod('Utility pole',(x,y,0),(x,y,4.7),.095,wood,vertices=10)
 for i in range(6):tree((-14+i*5.5,22,0),random.uniform(3,5),dry=(i%3==0))
 shots=[((7,-11.2,5.7),(0,7,.20),30),((1.5,-7.4,1.75),(-2.2,-2.1,.55),39),((-7,-5.4,3.4),(-1,5,.20),36)]
elif stage==2:
 reservoir(.31,-2.10,True)
 # Road-level citizens approach a regional water distribution point on the same reservoir dam.
 cube('Paved tanker pullout',(8.2,-12.0,1.585),(10.8,3.3,.05),roadmat,.008)
 tanker=root('Parked water supply truck',(8.2,-12.1,1.62));tanker.rotation_euler.z=pi/2
 cube('Truck chassis',(0,0,.63),(2.3,5.6,.55),steel,.07,tanker)
 cube('Truck cab',(0,-1.82,1.30),(2.14,1.79,1.73),white,.12,tanker)
 cube('Cab windshield',(0,-2.75,1.62),(1.82,.045,.61),glassblue,.03,tanker)
 rod('Cylindrical tanker',(0,-.48,1.47),(0,2.47,1.47),.94,steel,vertices=32,parent=tanker)
 for x in [-1.12,1.12]:
  for y in [-1.75,1.68,2.16]:rod('Tank truck wheel',(x-.14,y,.39),(x+.14,y,.39),.39,rubber,vertices=20,parent=tanker)
 for i in range(5):
  distant_person((2.0+i*1.05,-10.05,1.71),pi/2,1.1,carcols[i],.22+i*.04,.60+i*.03)
 moving_person('Resident carrying water container',(-2.2,-9.0,1.69),pi/2,4.0,blue,1,.12,.82,True)
 for i in range(4):drive((-20+i*9,-6.85,1.62),pi/2,22,i,False,0,1)
 shots=[((8,-15.5,9.5),(0,8.0,.7),30),((10.8,-4.3,5.8),(0,9.1,-.7),34),((10,-16.8,4.3),(7.2,-10.8,2.2),35)]
elif stage==3:
 ground(42,70,(0,5,0),sand);road((0,5,0),7,60,0);daylight('dry',(0,4,0))
 # Urban water queue and building shutter closing. Detailed street with apartment windows.
 for j in range(4):
  boxbuilding((-8.1,1+j*7,0),4.7,5.5,10+j%2*3,[offwhite,wall,brick][j%3])
  boxbuilding((8.1,1+j*7,0),4.7,5.5,11+j%2*2,[wall,offwhite,brick][j%3])
 cube('Water distribution kiosk',(5.25,4.9,1.1),(1.6,2.65,2.2),teal,.045)
 cube('Kiosk roof',(5.25,4.9,2.28),(1.94,2.98,.16),white,.015)
 label('Water supply notice','급수소',(4.42,4.9,2.01),.28,white,(pi/2,0,-pi/2))
 for i in range(4):
  r=rod('Drinking water tank',(5.25,3.6+i*.8,.16),(5.25,3.6+i*.8,1.11),.35,jugmat,vertices=24)
 for i in range(6):
  distant_person((4.15,0.1+i*.76,.16),pi,1.0,carcols[i],.17+i*.025,.55+i*.04)
 moving_person('Resident walking with empty water jug',(4.17,-2.1,.17),pi,2.5,olive,1,.04,.42,True)
 moving_person('Resident returning from water distribution',(-4.4,8.0,.17),0,6.0,blue,1,.1,.84,True)
 for i in range(4):drive((1.7,18-i*7,.06),0,16,i,False,0,1)
 for i in range(3):drive((-1.7,-8+i*8,.06),pi,14,i+2,False,0,1)
 # Factory facade and visibly lowering rolling gate in the side street.
 cube('Factory frontage',(-7.4,15,1.65),(4.2,.25,3.3),wall,.015)
 gate=root('Rolling industrial shutter',(-7.4,14.82,3.0))
 for i in range(10):cube('Independent shutter slat',(0,0,-i*.22),(3.0,.12,.21),steel,.01,gate)
 keylinear(gate,'location',[(0,(-7.4,14.82,4.4)),(.30,(-7.4,14.82,4.4)),(.67,(-7.4,14.82,2.4)),(1,(-7.4,14.82,2.4))])
 shots=[((6.0,-6.8,4.15),(4.15,4.4,1.25),29),((1.6,3.2,2.05),(4.6,4.7,1.28),33),((2.3,-4.6,5.6),(0,10,1.9),30),((2.5,10.0,2.8),(-7.4,14.8,1.6),37)]
elif stage==4:
 # Three narrative beats: forest fire, dry wind, livestock/food cost. No terrain may overlap the road.
 ground(96,168,(0,20,0),sand);road((0,20,0),6.8,150,0);daylight('fire',(0,10,1))
 ROAD_CLEAR=6.4
 for i in range(12):
  side=-1 if i%2 else 1
  rx=random.uniform(4.8,7.0);x=side*random.uniform(16,30);y=26+(i//2)*9
  assert abs(x)-rx>ROAD_CLEAR, (x,rx)
  sph('Off-road barren hill',(x,y,-.6),(rx,7.8,random.uniform(2.2,4.3)),grassdry,20,12)
 for i in range(30):
  x=random.choice([-1,1])*random.uniform(7.5,23);y=random.uniform(1,33)
  tree((x,y,0),random.uniform(3.0,4.8),dry=True,burn=(i%3==0),leaves=i%3!=0)
 smoke=mat('Translucent airborne smoke',(.12,.105,.085),.95,0,0)
 smoke.node_tree.nodes.get('Principled BSDF').inputs['Alpha'].default_value=.13
 try:smoke.surface_render_method='DITHERED'
 except:pass
 ember=mat('Hot amber fire',(.85,.11,.006),.45,0,0,1,1.1)
 for k in range(10):
  x=random.uniform(8,17);y=random.uniform(6,27)
  for j in range(3):
   xx=x+random.uniform(-.6,.6);yy=y+random.uniform(-.6,.6);h=random.uniform(.65,1.5)
   o=rod('Tapered fire tongue',(xx,yy,.04),(xx+.12,yy+.25,h),.23,ember if j%2 else flame0,.02,vertices=9)
   initial=o.scale.copy()
   for n in range(13):
    q=n/12;key(o,'scale',tuple(v*(.7+.42*abs(sin(k+j+q*pi*8))) for v in initial),frac(q))
  for j in range(3):
   d=random.uniform(.6,1.15)
   o=sph('Smoke plume',(x,y,2+j*.6),(d,d,.6*d),smoke,12,8)
   keylinear(o,'location',[(0,(x,y,1.7+j*.7)),(1,(x+4.2+j*.45,y+1.2,5.9+j*.7))])
   keylinear(o,'scale',[(0,(d,d,.65*d)),(1,(d*1.8,d*1.4,d*1.3))])
 # Roadside traffic: road is continuous and its entire corridor is free of hills.
 for i in range(4):drive((1.7,23-i*12,.06),0,24,i+1,False,0,1)
 for i in range(3):drive((-1.7,-10+i*10,.06),pi,18,i+3,i==0,0,1)
 for i in range(7):
  x=7.2+i*1.1;y=1+i*2.3
  drycracks((x,y,.008),2.0,2.8,9)
 # Wind-driven dust streaks remain airborne and are never collision geometry.
 dust=mat('Windblown fine dust',(.49,.36,.20),.98,0,0)
 dust.node_tree.nodes.get('Principled BSDF').inputs['Alpha'].default_value=.28
 try:dust.surface_render_method='DITHERED'
 except:pass
 for i in range(42):
  x=random.uniform(-7,11);y=random.uniform(3,29);z=random.uniform(.22,2.9)
  o=sph('Airborne dust trace',(x,y,z),(random.uniform(.10,.26),.022,.019),dust,8,6)
  keylinear(o,'location',[(0,(x-4,y,z)),(1,(x+10,y+1.2,z+.14))])
 # A physically separate farm with livestock, empty feeder and cracked ground.
 fx,fy=34,-21
 ground(31,26,(fx,fy,.018),clay)
 for i in range(4):
  for j in range(3):drycracks((fx-8+i*5,fy-6+j*6,.028),4,5,22)
 for yy in [fy-6.8,fy+8.4]:
  for xx in range(-9,10,3):
   rod('Farm fence post',(fx+xx,yy,0),(fx+xx,yy,1.18),.065,wood,vertices=8)
  for z in [.43,.88]:rod('Fence rail',(fx-9,yy,z),(fx+9,yy,z),.055,wood,vertices=8)
 for xx in [fx-9,fx+9]:
  for yy in [fy-6.8,fy-3,fy+1,fy+5,fy+8.4]:
   rod('Farm fence post',(xx,yy,0),(xx,yy,1.18),.065,wood,vertices=8)
  for z in [.43,.88]:rod('Fence rail',(xx,fy-6.8,z),(xx,fy+8.4,z),.055,wood,vertices=8)
 # Barn and drying hay, no collision with livestock.
 cube('Livestock shed',(fx+1,fy+10.1,1.45),(11,3.0,2.9),wood,.025)
 cube('Shed roof',(fx+1,fy+10.1,3.03),(11.6,3.65,.20),steel,.025)
 for x in [-3,0,3]:cube('Barn doorway',(fx+x,fy+8.57,1.22),(1.75,.08,2.44),wooddark,.02)
 cowwhite=mat('Cow ivory coat',(.74,.68,.54),.85,0,.18,35)
 cowblack=mat('Cow dark coat patches',(.048,.035,.027),.85,0,.10,35)
 muzzle=mat('Muted pink muzzle',(.54,.32,.30),.78)
 def cow(p,rot,scale=1,phase=0):
  r=root('Holstein cow',p);r.rotation_euler.z=rot;r.scale=(scale,)*3
  # Natural proportions with four planted hooves and recognisable bovine silhouette.
  sph('Cow barrel',(0,0,1.22),(.58,1.13,.54),cowwhite,18,12,r)
  sph('Cow shoulder',(0,-.73,1.30),(.46,.49,.51),cowblack,16,10,r)
  sph('Cow rump',(0,.78,1.22),(.50,.46,.51),cowwhite,16,10,r)
  for side in [-1,1]:
   for yy in [-.27,.42]:
    sph('Irregular dark flank marking',(side*.47,yy,1.27),(.13,.33,.32),cowblack,14,10,r)
  for xx in [-.34,.34]:
   for yy in [-.73,.72]:
    rod('Cow upper leg',(xx,yy,1.10),(xx,yy,.53),.115,cowwhite,.075,12,r)
    rod('Cow lower leg',(xx,yy,.55),(xx,yy,.14),.075,cowblack,.057,10,r)
    cube('Hoof',(xx,yy-.035,.075),(.17,.24,.15),cowblack,.027,r)
  neck=root('Cow head joint',(0,-.86,1.36));neck.parent=r
  sph('Bovine neck',(0,-.21,-.05),(.31,.48,.32),cowwhite,16,10,neck)
  sph('Cow head',(0,-.60,-.16),(.29,.39,.34),cowwhite,18,12,neck)
  sph('Cow muzzle',(0,-.87,-.27),(.29,.23,.16),muzzle,16,10,neck)
  for xx in [-1,1]:
   ear=sph('Cow dark ear',(xx*.32,-.44,.02),(.23,.12,.07),cowblack,14,8,neck);ear.rotation_euler.z=xx*.28
   sph('Cow eye',(xx*.235,-.65,-.09),(.068,.076,.066),cowblack,12,8,neck)
   sph('Nostril',(xx*.12,-1.055,-.24),(.045,.025,.037),cowblack,12,8,neck)
  keylinear(neck,'rotation_euler',[(0,(0,0,0)),(.53,(0,0,0)),(.68+phase,(-.42,0,0)),(.95,(-.56,0,0)),(1,(-.48,0,0))])
  tail=root('Cow tail pivot',(0,1.12,1.30));tail.parent=r
  rod('Tail',(0,0,0),(.05,.11,-.73),.038,cowwhite,.023,10,tail)
  sph('Tail tuft',(.05,.11,-.76),(.075,.07,.12),cowblack,12,8,tail)
  for n in range(9):key(tail,'rotation_euler',(0,.35*sin(n*1.5+phase*10),0),frac(n/8))
  return r
 for xx,yy,rr,sc in [(-4.5,.2,.05,1),(0,1.8,.3,.94),(4,1.2,-.35,1.04),(-3,4.7,-.7,.9),(3,5.3,.5,.92)]:
  cow((fx+xx,fy+yy,.018),rr,sc,.03*abs(xx))
 # Empty feed bins: dark interior, no water or feed is present.
 for xx in [-4.5,0,4]:
  yy=fy-2.9
  cube('Empty feeder floor',(fx+xx,yy,.26),(2.75,.72,.17),concrete,.025)
  for side in [-1,1]:
   cube('Feeder side wall',(fx+xx,yy+side*.39,.49),(2.75,.15,.59),offwhite,.02)
   cube('Feeder end wall',(fx+xx+side*1.37,yy,.49),(.15,.9,.59),offwhite,.02)
 moving_person('Farmer inspecting empty feed trough',(fx-6.9,fy-3.9,.015),pi/2,3.2,olive,1,.53,.86)
 # A separate butcher counter sets the actual consequence, without asserting a specific price.
 mx,my=-35,-38
 floor_mat=mat('Market warm ceramic',(.39,.39,.35),.75,0,.15,22)
 ground(16,14,(mx,my,.018),floor_mat)
 cube('Meat shop back wall',(mx,my+3.7,1.8),(11,.22,3.6),offwhite,.02)
 cube('Counter base',(mx,my+.55,.55),(6.5,1.13,1.1),teal,.04)
 cube('Counter top',(mx,my+.55,1.17),(6.66,1.21,.17),white,.025)
 cube('Shop price board',(mx,my+3.52,2.62),(4.2,.10,1.0),wooddark,.02)
 label('Butcher price headline','정육점',(mx,my+3.45,2.83),.36,white)
 label('Scarcity notice','고기 가격 인상',(mx,my+3.445,2.41),.32,white)
 meat=mat('Fresh meat dark red',(.48,.055,.048),.65,0,.08,30)
 for j in range(5):
  x=mx-2.4+j*1.2;cube('Packaging tray',(x,my+.2,1.28),(.89,.48,.06),cream,.02)
  if j in [0,3]:
   sph('Packaged beef',(x,my+.2,1.35),(.32,.18,.07),meat,16,10)
   rod('Fat stripe',(x-.20,my+.2,1.398),(x+.20,my+.23,1.398),.018,cream,vertices=8)
 moving_person('Customer at near-empty meat counter',(mx-2.1,my-1.73,.01),pi/2,1.7,blue,1,.75,.99)
 # Four distinct cameras align with the four visual beats, not repeated arbitrary traffic.
 shots=[((5.9,-3.4,3.6),(12.3,14,2.2),31),((-4.9,-1.9,4.5),(0,21,1.0),32),((fx-5.5,fy-8.8,3.65),(fx,fy+1.5,1.02),34),((mx-3.0,my-5.5,2.9),(mx,my+1.05,1.3),33)]
 shot_bounds=[0,.275,.52,.79,1]
elif stage==5:
 ground(47,64,(0,5,0),sand);road((0,5,0),8,60,0);daylight('dry',(0,8,0))
 # Coastal destination: traffic flows toward actual desalination structures and ocean.
 cube('Sea',(0,54,-.17),(64,34,.14),ocean,0)
 cube('Coastal retaining seawall',(0,37.25,.45),(48,.50,.90),concrete,.03)
 # Definitive road-end barrier separates vehicles from the harbor, beyond the furthest path.
 cube('Terminal concrete road barrier',(0,34.45,.49),(8.1,.34,.91),concrete,.04)
 for xx in [-3.4,0,3.4]:cube('Barrier yellow marking',(xx,34.26,.60),(.7,.025,.19),lineyellow,.004)

 for i in range(4):boxbuilding((-12-i*0.45,14+i*5,0),4.8,5.8,8.8+i*1.7,offwhite)
 for i in range(5):boxbuilding((10+i*3.7,20,0),3.0,4.7,7.0+(i%3)*2.7,[offwhite,wall,brick][i%3])
 for i in range(6):
  x=7.0+(i%3)*3.0;y=7.6+(i//3)*4
  rod('Desalination process tank',(x,y,0),(x,y,2.55),1.1,steel,vertices=32)
  rod('Tank blue water level rim',(x,y,2.54),(x,y,2.66),1.14,teal,vertices=32)
  rod('Plant piping',(x,y,1.04),(x+1.36,y,1.04),.12,steel)
 cube('Desalination plant building',(14,14,1.8),(5.9,5.4,3.6),offwhite,.025)
 board('해수 담수화 시설',(13.5,11.25,2.6),3.25)
 for i in range(8):
  drive((-1.9,-20+i*5.0,.06),pi,12,i,i%4==0,0,1)
 for i in range(5):drive((1.9,27-i*7,.06),0,20,i+3,i==0,0,1)
 for i in range(5):
  distant_person((-4.7,-5+i*2.4,.17),pi,6.5,carcols[i],.05,.95)
 moving_person('Adult walking toward the water plant',(-4.8,-5,.17),pi,5.4,olive,1,.04,.67,True)
 moving_person('Young resident walking toward coast',(-5.35,-6.6,.17),pi,5.0,ochre,.78,.06,.68)
 shots=[((5.5,-12.8,6.0),(0,12,1.0),29),((-5.9,-6,3.2),(0,8.5,1.35),34),((4.0,-2.2,4.5),(12,13,1.4),32),((7,-1.2,8.1),(8,23,1.1),31)]
elif stage==6:
 ground(36,72,(0,4,0),sand);road((0,4,0),6.5,64,0);daylight('dry',(0,5,0))
 for i in range(3):
  boxbuilding((-8,2+i*8,0),5.1,6.0,11.5+i*.8,offwhite)
  boxbuilding((8,2+i*8,0),5.1,6.0,12.5+i*.8,wall)
  for x in [-8,8]:
   # Rooftop utility forms visible in aerial orbit.
   for j in range(2):rod('Residential reclaimed water cistern',(x+j*.85,2+i*8,12.0+i*.8+(1 if x>0 else 0)),(x+j*.85,2+i*8,12.8+i*.8+(1 if x>0 else 0)),.36,teal,vertices=24)
 # Street-level reclaimed water station: physical tank and pipe network.
 for i in range(3):
  x=5.5+i*1.5
  rod('Reclaimed water reservoir',(x,12,.1),(x,12,2.3),.63,steel,vertices=28)
  rod('Inlet pipe',(x,12,1.68),(x,10.6,1.68),.093,teal)
  rod('Inlet pipe vertical',(x,10.6,.20),(x,10.6,1.68),.093,teal)
 board('물 재이용 시설',(7.0,10.0,2.55),2.7)
 for i in range(5):
  distant_person((4.0,-2+i*2.3,.17),pi,4.1,carcols[i],.02,.92)
 moving_person('Resident bringing reusable water container',(-4.3,-5,.17),pi,6.0,olive,1,.03,.77,True)
 for i in range(4):drive((-1.6,-13+i*7,.06),pi,15,i,i==1,0,1)
 for i in range(3):drive((1.6,18-i*8,.06),0,11,i+2,False,0,1)
 for i in range(4):tree((-5.4,6+i*5,0),2.9,dry=True,leaves=False)
 drycracks((11,2,.012),4,8,50)
 shots=[((2.3,-10,9.4),(0,8,3.1),29),((-6.5,-4.6,3.0),(-4.5,3,1.05),34),((1.8,6.5,3.7),(7.1,11.3,1.3),34)]
else:
 # Ten years later: a father and child discover archive footage of rainfall.
 home();lamp('AREA',(2.4,.1,2.7),420,(1,.73,.41),2.6,(0,4,1.2))
 # A large tablet/TV shows an archive of rain with actual animated droplet streaks.
 table((0,4.5,0),2.2,1.0,.82,wooddark)
 cube('Television cabinet',(0,5.03,1.55),(1.85,.13,1.08),black,.035)
 screen=mat('Archival blue rainy sky',(.055,.13,.21),.31,0,0,1,1.0)
 cube('Television glass display',(0,4.952,1.55),(1.72,.015,.94),screen,.009)
 hil=mat('Archive pale rain glow',(.51,.72,.86),.36,0,0,1,1.8)
 # Background of the historic archive: little houses, rooflines and repeated animated streaks.
 for i in range(6):
  x=-.69+i*.27;height=.16+(i%3)*.11
  cube('Archive city skyline',(x,4.940,1.115+height/2),(.22,.006,height),teal,0)
 for i in range(26):
  x=random.uniform(-.79,.79);z=random.uniform(1.20,1.99)
  drop=rod('Moving archive rain streak',(x,4.935,z),(x+.018,4.935,z+.075),.006,hil,vertices=5)
  for j in range(7):
   q=j/6;v=(z-1.13-q*.75)% .78
   key(drop,'location',(x,4.935,1.14+v),frac(q))
 # Two people at a consistent viewing position, from behind and medium distance.
 dad=actor('Father watching archival rain',(-.62,3.09,0),pi,olive,1,poses=[both(0,-.18,.95),both(.24,-.18,.95),both(.32,-.28,1.19,.17,1.17,-.16,.16),both(.48,-.28,1.19,.17,1.17,-.16,.16),both(.60,-.18,.95),both(1,-.18,.95)])
 child=actor('Ten-year-old child looking up at father',(.56,3.30,0),pi,ochre,.74,poses=[both(0,-.16,.96,.15,1.10,-.12,.02),both(.26,-.16,.96,.15,1.10,-.12,.02),both(.36,-.33,1.30,.16,1.22,-.16,-.10),both(.46,-.33,1.30,.16,1.22,-.16,-.10),both(.55,-.15,.99),both(1,-.15,.99)])
 for o in child.children:
  if o.name.startswith('Head rig'):
   key(o,'rotation_euler',(0,0,0),frac(.19));key(o,'rotation_euler',(-.12,0,.50),frac(.34));key(o,'rotation_euler',(-.12,0,.50),frac(.54));key(o,'rotation_euler',(0,0,0),frac(.65))
 chair((-1.1,2.1,0),pi);chair((1.15,2.1,0),pi)
 # Dust and washed-out vegetation visible through the picture window.
 cube('Window frame',(2.65,5.8,1.75),(.13,2.5,1.75),white,.02)
 shots=[((2.45,.7,1.90),(0,4.0,1.4),32),((-1.98,2.2,1.70),(0,4.05,1.4),37),((1.8,2.5,1.52),(0,4.03,1.48),40),((.25,1.65,1.62),(0,4.35,1.5),42),((2.15,.60,1.90),(0,4.0,1.42),35)]
# Cameras animate in actual 3D, with natural dolly and small parallax. No camera tremor.
cams=[]
for j,(pos,tar,lens) in enumerate(shots):
 a=1+int(N*(shot_bounds[j] if stage==4 else j/len(shots)));b=int(N*(shot_bounds[j+1] if stage==4 else (j+1)/len(shots)))
 bpy.ops.object.camera_add(location=pos);cam=bpy.context.object;cam.name=f'Drought shot {j+1}';cam.data.lens=lens;cam.data.clip_end=300
 p0=Vector(pos);t0=Vector(tar)
 if (stage in [0,2]) and j==0:
  # Fixed comparison angle of the same reservoir, visible continuous water recession.
  p1=p0+Vector((0,.10,0));t1=t0
 else:
  p1=p0+Vector((-.48 if j%2==0 else .48,.55,-.08));t1=t0+Vector((.10,.26,0))
 key(cam,'location',p0,a);key(cam,'rotation_euler',(t0-p0).to_track_quat('-Z','Y').to_euler(),a)
 key(cam,'location',p1,b);key(cam,'rotation_euler',(t1-p1).to_track_quat('-Z','Y').to_euler(),b)
 marker=s.timeline_markers.new('Shot '+str(j),frame=a);marker.camera=cam;cams.append(cam)
s.camera=cams[0]
if os.getenv('IRO_HAIR_CHECK'):
 # Diagnostic follows a fresh actor view from behind; no production shot is altered.
 bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
 ground(8,8,(0,0,0),sand)
 a=actor('Rear hair coverage check',(0,0,0),0,olive,1)
 daylight('day',(0,0,1.5))
 bpy.ops.object.camera_add(location=(.25,1.20,1.66));cam=bpy.context.object;cam.data.lens=65
 cam.rotation_euler=(Vector((0,0,1.57))-cam.location).to_track_quat('-Z','Y').to_euler()
 s.timeline_markers.clear();s.camera=cam
# Machine-readable all-frame traffic validation accompanies every segment.
if ROUTES:
 import json
 v={'stage':stage,'frames_checked_per_vehicle':N,'vehicles':len(ROUTES),'road':ROAD,'status':'all_footprints_on_road_and_no_overlaps'}
 (ROOT/f'traffic_validation_{stage}.json').write_text(json.dumps(v,ensure_ascii=False,indent=2))
 print('TRAFFIC VALIDATION:',json.dumps(v),flush=True)
# Test frames and real FHD segment animation share precisely the same scene.
if os.getenv('IRO_VALIDATE_ONLY'):
 print('VALIDATION COMPLETE',flush=True);sys.exit(0)
frame=os.getenv('IRO_FRAME')
if frame:
 s.frame_set(int(frame));s.render.filepath=str(ROOT/f'drought_preview_{stage}_{frame}.png');bpy.ops.render.render(write_still=True)
else:
 s.frame_start=int(os.getenv('IRO_START','1'));s.frame_end=int(os.getenv('IRO_END',str(N)))
 s.frame_step=int(os.getenv('IRO_FRAME_STEP','1'))
 out=ROOT/f'drought_frames_{stage}';out.mkdir(exist_ok=True);s.render.filepath=str(out/'f_');bpy.ops.render.render(animation=True)
