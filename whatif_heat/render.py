import bpy,math,random,os,time
from mathutils import Vector
from math import sin,cos,pi
S=bpy.context.scene; ROOT=os.environ.get('HEAT_ROOT',os.path.join(os.path.dirname(os.path.abspath(__file__)),'build')); FPS=24; D=[10]*12;R=random.Random()
RES=1080
def rgb(h):return tuple((lambda x:x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4)(int(h[i:i+2],16)/255) for i in (0,2,4))
PAL=dict(sky='79D1F4',night='132C54',moon='E9E4CA',moon2='BFC4BB',moon3='8F9A9B',road='43556B',pave='BBC4C3',curb='E0DDC2',white='F0EFDF',cream='F4DEAF',gray='94A7A8',dark='304A54',dark2='1D3545',metal='AABBB9',wood='AA7956',wood2='B98A62',brown='775443',grass='69BA5B',green='288A54',leaf='55B94C',leaf2='A4D95D',yellow='FFC64D',ochre='CE8C39',orange='F1843B',navy='246390',teal='0E9F9C',teal2='48C7C4',blue='3998DB',pink='E7739C',red='E95047',violet='A37ACB',pants='52666C',denim='456976',black='20323B',skin='DDAA81',skin2='C18A68',skin3='F0CBA4',hair='4D3A31',hair2='6D4D39',grayhair='9CA8A7',whitehair='E1DFCF',light='FFEDAF',light2='FFE2B2',window='456F8B',glass='A2CFDF',deep='284B65',aqua='4D98AE',water='298EBA',foam='D9F5F5',sand='E8C48A',fish='A3B9BD',fruit='E3A661',paper='FFFAE4',screen='B9E2F2',darkgreen='386D52')
PAL.update(dict(sun='FFE576',sun2='FFB748',sun3='FF8A38',rust='B9532F',soil='AC6E38',dry='D6A25C',cement='BFC8C7',navy2='164C77',green2='297B46',cool='2AB9DE',alert='EB422C',tile='F2E8D2',electric='EFFB78',blue2='277DCF',blackout='192943',sleep='4268B8'))
P={}
for k,v in PAL.items():
 m=bpy.data.materials.new(k);m.diffuse_color=(*rgb(v),1);P[k]=m
def mat(k,v):P[k].diffuse_color=(*rgb(v),1)
V=[(-.5,-.5,-.5),(.5,-.5,-.5),(.5,.5,-.5),(-.5,.5,-.5),(-.5,-.5,.5),(.5,-.5,.5),(.5,.5,.5),(-.5,.5,.5)]
F=[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
def mesh(n,v,f):
 m=bpy.data.meshes.new(n);m.from_pydata(v,[],f);m.update();return m
C=mesh('block',V,F); DYN=set(); H=[]; veh=[];trees=[]; Props={}
def emp(n,loc=(0,0,0),p=None):
 o=bpy.data.objects.new(n,None);S.collection.objects.link(o);o.location=loc
 if p:o.parent=p
 DYN.add(o.name);return o
def b(x,y,z,w,d,h,m='white',p=None):
 o=bpy.data.objects.new('block',C);S.collection.objects.link(o);o.location=(x,y,z);o.scale=(w,d,h)
 if not C.materials:C.materials.append(P[m])
 o.material_slots[0].link='OBJECT';o.material_slots[0].material=P[m]
 if p:o.parent=p
 return o
def text(s,x,y,z,size=.25,m='white',p=None):
 cu=bpy.data.curves.new('label','FONT');cu.body=s;cu.size=size;cu.align_x='CENTER';cu.align_y='CENTER';cu.materials.append(P[m]);o=bpy.data.objects.new('label',cu);S.collection.objects.link(o);o.location=(x,y,z);o.rotation_euler=(pi/2,0,0)
 if p:o.parent=p
 return o
# Voxel characters: square silhouette, clothing panels and pixel facial details; original designs.
def person(x,y,age=30,shirt='navy',ang=0,sc=1,pose='stand',female=False,phone=False):
 r=emp('citizen',(x,y,.01));r.scale=(sc,)*3;r.rotation_euler.z=ang
 torso=emp('torso',(0,0,.78),r)
 b(0,0,.30,.48,.31,.60,shirt,torso)
 # jacket lapels and small original horizontal stripe at hem
 b(-.10,-.164,.36,.13,.02,.42,shirt,torso);b(.10,-.167,.36,.13,.02,.42,shirt,torso)
 b(0,-.179,.39,.068,.022,.36,'cream' if shirt!='pink' else 'white',torso)
 b(0,-.182,.10,.45,.027,.057,'dark',torso)
 b(.13,-.178,.45,.10,.025,.075,'metal',torso)
 b(0,0,.63,.18,.19,.085,'skin',torso)
 hd=emp('head',(0,0,.68),torso)
 b(0,0,.21,.455,.405,.42,'skin',hd)
 # pixel squared hairline, separate stylized hair blocks, no game-specific textures
 hm='hair' if age<53 else 'grayhair' if age<70 else 'whitehair'
 b(0,.025,.407,.48,.445,.10,hm,hd);b(0,.168,.24,.48,.115,.29,hm,hd)
 for sx in [-1,1]:
  b(sx*.203,.015,.34,.063,.33,.12,hm,hd)
  b(sx*.233,.027,.20,.071,.12,.115,'skin2',hd)
  b(sx*.205,-.208,.245,.070,.015,.071,'skin3',hd)
 # asymmetrical hair detail and pixel-like eyes
 b(-.13,-.205,.36,.20,.046,.064,hm,hd)
 b(.055,-.207,.381,.12,.042,.04,hm,hd)
 for sx in [-1,1]:
  b(sx*.112,-.208,.246,.094,.02,.056,'white',hd)
  b(sx*.111-.015,-.222,.246,.038,.015,.056,'dark2',hd)
  b(sx*.112,-.217,.297,.098,.017,.024,hm,hd)
 b(0,-.218,.17,.063,.031,.055,'skin2',hd);b(0,-.213,.100,.075,.017,.021,'hair2',hd)
 if female:
  b(0,.207,.035,.44,.18,.36,hm,hd);b(-.21,.055,.025,.09,.35,.34,hm,hd)
 if age>=60:
  for sx in [-1,1]:
   b(sx*.12,-.229,.273,.13,.028,.024,'dark',hd);b(sx*.12,-.229,.218,.13,.028,.024,'dark',hd)
  b(0,-.236,.246,.075,.026,.023,'dark',hd)
 legs=[]; arms=[]
 for sx in [-1,1]:
  lg=emp('leg',(sx*.124,0,.78),r)
  b(0,0,-.32,.229,.25,.64,'pants' if shirt in ['navy','orange','yellow'] else 'denim',lg)
  b(0,-.06,-.687,.245,.365,.15,'black',lg);b(0,-.20,-.71,.247,.085,.08,'dark2',lg)
  legs.append(lg)
  ar=emp('arm',(sx*.325,0,.53),torso);b(0,0,-.18,.168,.215,.37,shirt,ar);b(0,0,-.392,.153,.20,.083,'cream',ar);b(0,0,-.493,.165,.203,.165,'skin',ar)
  arms.append(ar)
 if phone:
  b(0,-.13,-.494,.118,.055,.211,'black',arms[1]);b(0,-.160,-.494,.100,.018,.183,'screen',arms[1])
 if pose=='sit':
  r.location.z=-.29
  for lg in legs:lg.rotation_euler.x=-pi/2
  for ar in arms:ar.rotation_euler.x=-.60
 h=(r,torso,hd,legs,arms,pose);H.append(h);return h
def walk(h,t,d,a,z,rate=.8,amp=.50):
 r,torso,hd,legs,arms,_=h;u=max(0,min(1,t/d));r.location=Vector(a).lerp(Vector(z),u);dx=z[0]-a[0];dy=z[1]-a[1]
 if abs(dx)+abs(dy)>.001:r.rotation_euler.z=math.atan2(dx,-dy)
 ph=2*pi*rate*t;r.location.z+=.025*(1-cos(2*ph))
 for k in range(2):
  legs[k].rotation_euler.x=amp*sin(ph+k*pi);arms[k].rotation_euler.x=-amp*.75*sin(ph+k*pi)
 hd.rotation_euler.z=.036*sin(ph);torso.rotation_euler.y=.019*sin(ph)
def act(h,t,phone=False,point=False):
 r,torso,hd,legs,arms,pose=h
 arms[0].rotation_euler.x=-.30-.30*sin(t*1.2)**2
 arms[1].rotation_euler.x=(-1.22 if phone else -1.04 if point else -.50)-.18*sin(t*1.6)**2
 hd.rotation_euler.x=(.20 if point else -.10 if phone else 0)+.04*sin(t*.9)
 hd.rotation_euler.z=.09*sin(t*.7)
def ground(m='pave'):b(0,0,-.09,100,100,.16,m)
def tree(x,y,sc=1,autumn=False,sw=True):
 b(x,y,.91*sc,.24*sc,.25*sc,1.82*sc,'brown')
 q=emp('canopy',(x,y,1.65*sc)) if sw else None
 if q:trees.append((q,q.location.copy(),R.random()*2*pi))
 cols=['leaf','green','leaf2'] if not autumn else ['yellow','orange','ochre']
 for dx,dy,z,w,h in [(-.35,0,0,.76,.71),(.35,.15,.13,.79,.78),(0,0,.50,.92,.87),(.14,-.25,.34,.64,.64),(-.15,.30,.23,.59,.65)]:
  b(dx*sc if q else x+dx*sc,dy*sc if q else y+dy*sc,z*sc if q else (1.65+z)*sc,w*sc,w*sc,h*sc,R.choice(cols),q)
def lamp(x,y,on=True):
 b(x,y,1.60,.085,.085,3.20,'dark2');b(x+.28,y,3.16,.63,.07,.07,'dark2');b(x+.56,y,3.12,.31,.25,.14,'dark2');b(x+.56,y,3.03,.27,.21,.055,'light' if on else 'cream')
def building(x,y,w,d,n,night=False,shop=False):
 wall=R.choice(['gray','cream','dark','ivory'] if 'ivory' in P else ['gray','cream','dark','pave']);h=n*.87
 b(x,y,h*.5,w,d,h,wall);b(x,y,h+.09,w+.20,d+.20,.18,'dark2')
 # stepped colour panels, windows, bands, railings
 nx=max(2,int(w/.87))
 for k in range(n):
  zz=(k+.52)*.87
  for j in range(nx):
   xx=x-w/2+(j+.5)*w/nx
   c='light2' if night and R.random()<.35 else 'glass' if not night and R.random()<.32 else 'window'
   b(xx,y-d/2-.022,zz,w/nx*.61,.05,.50,c);b(xx,y-d/2-.06,zz-.31,w/nx*.77,.09,.055,'metal')
  if k%2==0:b(x,y-d/2-.074,zz+.40,w+.04,.09,.055,'metal')
  for sx in [-1,1]:
   for j in range(max(1,int(d/1.6))):
    yy=y-d/2+(j+.5)*d/max(1,int(d/1.6));b(x+sx*(w/2+.018),yy,zz,.045,.66,.44,'light2' if night and R.random()<.30 else 'window')
 if shop:
  b(x,y-d/2-.08,.75,w*.85,.15,1.22,'light' if night else 'glass');b(x,y-d/2-.36,1.46,w*.85,.72,.12,'teal')
  b(x,y-d/2-.73,1.33,w*.86,.034,.20,'teal');text('MARKET',x,y-d/2-.76,1.33,.18,'white')
def street(night=False,small=False):
 ground('pave');b(0,4,.02,8.1,85,.095,'road');b(-4.12,4,.075,.16,85,.18,'curb');b(4.12,4,.075,.16,85,.18,'curb')
 for y in range(-12,28,3):b(0,y,.073,.075,1.45,.014,'white')
 for y in [-3.7,-2.98,-2.26,-1.54,-.82,-.10]:b(0,y,.078,7.8,.21,.01,'white')
 for j,y in enumerate([1,11,21,31]):
  for k,x in enumerate([-10.2,10.2]):building(x,y,6.0,6.8,5+j%3 if small else R.randint(8,13),night,j<2)
 for y in [2,11,21]:
  for x in [-6.45,6.45]:lamp(x,y,night);tree(x+(.7 if x>0 else -.7),y+3.3,.92,sw=False)
def vehicle(x,y,color='blue',bus=False):
 q=emp('car',(x,y,.06));w=4.1 if bus else 2.65
 b(0,0,.40,w,1.34,.69,color,q)
 b(-.06,0,1.05 if bus else .82,w*.97 if bus else w*.57,1.29 if bus else .99,.79 if bus else .42,color,q)
 b(-.06,-.666 if bus else -.506,1.18 if bus else .86,w*.80 if bus else w*.5,.03,.40 if bus else .28,'window',q)
 b(w*.48,0,.42,.07,1.32,.22,'metal',q)
 for sy in [-1,1]:
  b(w*.522,sy*.43,.50,.05,.27,.15,'light',q);b(-w*.51,sy*.43,.48,.055,.19,.12,'red',q)
 for xx in [-w*.32,w*.32]:
  for yy in [-.68,.68]:
   b(xx,yy,.23,.49,.24,.48,'black',q);b(xx,yy+(0.125 if yy>0 else -.125),.23,.24,.035,.24,'metal',q)
 veh.append(q);return q
def stars():
 for k in range(58):
  x=R.uniform(-40,40);z=R.uniform(16,42);s=R.choice([.085,.12,.15]);b(x,78,z,s,.08,s,'screen')
def moon():
 q=emp('moon',(1.0,72,27))
 # original voxel moon: individual hex-like pixel tiles arranged as faceted layered disc
 N=13;step=.69
 for x in range(-6,7):
  for z in range(-6,7):
   rr=x*x+z*z
   if rr<=40:
    tile='moon2' if (x+2)**2+(z-1)**2<4 or (x-3)**2+(z+2)**2<4 else 'moon3' if ((x+4)**2+(z+2)**2<2) else 'moon'
    yy=-(1.95*math.sqrt(max(0,1-rr/42)))
    b(x*step,yy,z*step,step+.015,1.3,step+.015,tile,q)
 return q
def home(isnight=False):
 ground('cream');b(0,4.2,2.25,10.7,.18,4.5,'cream');b(-5.3,0,2.25,.18,8.5,4.5,'cream')
 b(1.35,4.04,2.65,5.8,.075,2.35,'window' if isnight else 'glass')
 for x in [-1.55,.37,2.27,4.24]:b(x,3.97,2.65,.075,.10,2.35,'white')
 for z in [1.48,2.65,3.82]:b(1.35,3.97,z,5.84,.10,.075,'white')
 b(-2.6,2.40,.48,3.18,.95,.68,'teal');b(-2.6,2.84,.94,3.18,.20,.68,'teal')
 for x in [-4.05,-1.15]:b(x,2.4,.81,.28,.93,.39,'teal2')
 b(-3.22,2.43,.85,.59,.43,.12,'cream')
 b(0,-1.65,.023,3.85,2.58,.045,'pave')
 for j in range(8):b(-4.7+j*1.27,0,.003,.017,8.0,.013,'wood2')
def table(x,y,w=2.0,d=1.13):
 b(x,y,.84,w,d,.12,'wood')
 for xx in [-w*.42,w*.42]:
  for yy in [-d*.40,d*.40]:b(x+xx,y+yy,.41,.12,.12,.81,'dark')
def chair(x,y):
 b(x,y,.48,.54,.53,.09,'wood');b(x,y+.24,.83,.53,.08,.61,'wood')
 for xx in [-.22,.22]:
  for yy in [-.21,.21]:b(x+xx,y+yy,.24,.06,.06,.46,'dark')
def tv():
 b(1.40,3.79,1.95,2.48,.13,1.38,'black');b(1.40,3.715,1.95,2.33,.019,1.23,'deep')
 text('NEWS UPDATE',1.40,3.69,2.33,.23,'white')
 for k in range(5):b(1.77,3.69,2.02-k*.13,.89,.021,.055,'screen' if k else 'light')
 b(.72,3.69,1.90,.62,.025,.61,'gray');b(.72,3.67,1.90,.44,.018,.44,'moon')
def coast(dock=False):
 ground('sand');b(0,27,-.02,90,48,.14,'water')
 r=emp('shore',(0,0,0));b(0,3.70,.072,68,2.64,.038,'aqua',r);b(0,2.36,.091,68,.14,.022,'foam',r)
 # row of irregular rectilinear wavelets, moved in phase
 ws=[]
 for j in range(6):
  w=emp('wave',(0,5.0+j*4.2,0));ws.append((w,w.location.copy(),R.random()*2*pi))
  for k in range(8):b(-29+k*7.9+R.uniform(-1,1),R.uniform(-.3,.3),.08,R.uniform(2.2,4.6),.085,.014,'foam' if j%2==0 else 'aqua',w)
 for x,y,m in [(-24,46,'darkgreen'),(24,47,'green'),(0,56,'leaf')]:
  for k in range(4):b(x+k*2,y,.4+k*.23,8,10,2.0+k*.45,m)
 if dock:
  b(-2,2.4,.17,8.3,4.5,.34,'pave')
  for x in [-5.7,-2.2,1.0]:b(x,4.45,.36,.25,.27,.74,'dark2');b(x,4.45,.72,.43,.29,.12,'yellow')
 return r,ws
def boat(x,y,m='blue'):
 q=emp('boat',(x,y,.0));b(0,0,.30,1.65,3.4,.68,m,q);b(0,-1.55,.33,1.09,.64,.60,m,q);b(0,.41,.93,1.19,1.21,.80,'white',q);b(0,-.22,1.02,1.09,.06,.42,'window',q);b(0,.41,1.37,1.37,1.39,.12,'dark',q);b(0,.4,1.70,.072,.072,.66,'metal',q);b(.12,.4,2.02,.26,.12,.10,'red',q);return q
def market():
 ground('pave');b(0,5.,2.25,13,.16,4.5,'cream');b(0,4.85,3.70,6.2,.1,.58,'teal');text('FRESH  MARKET',0,4.77,3.70,.37,'white')
 for x in [-3.8,-1,2,4.7]:
  b(x,3.45,.63,2.35,1.42,1.26,'white');b(x,3.45,1.30,2.42,1.48,.08,'metal')
  for j in range(3):
   for k in range(2):
    xx=x-.65+j*.63;yy=3.05+k*.61;b(xx,yy,1.36,.52,.49,.055,'screen');b(xx,yy,1.466,.40,.22,.14,'fish');b(xx+.23,yy,1.465,.12,.28,.10,'fish');b(xx-.16,yy-.11,1.50,.042,.018,.042,'dark')
  text('SEAFOOD',x,2.69,.93,.22,'teal')
 for x in [-4.8,4.8]:
  for y in [-1.2,.65]:
   table(x,y,1.43,.88)
   for j in range(4):b(x-.45+j*.28,y,.99,.22,.21,.21,R.choice(['yellow','red','leaf2']))
def basket():
 q=emp('basket',(0,0,0));b(0,0,.06,.48,.41,.12,'teal2',q)
 for sx in [-1,1]:
  b(sx*.24,0,.22,.04,.42,.29,'teal',q);b(0,sx*.20,.22,.48,.041,.29,'teal',q);b(sx*.22,0,.41,.042,.042,.20,'dark',q)
 b(0,0,.51,.48,.046,.045,'dark',q);return q
def park(autumn=False):
 ground('grass');b(0,4,.03,5.7,56,.10,'pave')
 for x in [-4.5,4.5]:
  for y in [1,7,13,19,25]:
   tree(x,y,1.22,autumn,True);lamp(x-.35,y+.65,True)
 for x,y in [(-10,16),(10,17),(-13,26),(0,30),(13,27)]:building(x,y,5.6,4.6,R.randint(5,8),True)
 stars()
def museum():
 ground('pave');b(0,5.,2.5,13,.16,5.,'dark2');b(-6.5,0,2.5,.16,10,5.,'dark2')
 b(0,4.85,4.05,8.0,.12,.60,'deep');text('THE  LOST  MOON',0,4.76,4.05,.38,'light')
 for x in [-4,4]:
  b(x,3.65,1.58,2.5,.13,2.20,'dark');b(x,3.57,1.58,2.3,.026,1.96,'deep')
  for k in range(4):b(x,3.55,.99-k*.16,1.70,.018,.050,'metal')
  b(x,3.55,1.80,.98,.018,.98,'moon')
 b(0,1.20,.40,2.95,2.3,.80,'dark2');b(0,1.20,.83,2.1,1.9,.13,'metal')
 q=emp('lunar exhibit',(0,1.20,1.63))
 # stepped spherical voxel silhouette built from actual cubic blocks
 k=.21
 for x in range(-4,5):
  for y in range(-4,5):
   for z in range(-4,5):
    rr=x*x+y*y+z*z
    if rr<=19 and rr>=9:
     m='moon2' if (x+2)**2+(z-1)**2<4 and y<0 else 'moon'
     b(x*k,y*k,z*k,k+.01,k+.01,k+.01,m,q)
 return q
def setup(i):
 for o in list(S.objects):bpy.data.objects.remove(o,do_unlink=True)
 DYN.clear();H.clear();veh.clear();trees.clear();Props.clear();R.seed(7103+i)
 for k,v in PAL.items():mat(k,v)
 S.render.engine='BLENDER_WORKBENCH';S.render.resolution_x=RES;S.render.resolution_y=RES*16//9;S.render.resolution_percentage=100
 S.render.image_settings.file_format='JPEG';S.render.image_settings.quality=91
 S.display.render_aa='FXAA'
 sh=S.display.shading;sh.light='STUDIO';sh.studio_light='outdoor.sl';sh.studiolight_rotate_z=.60;sh.color_type='MATERIAL';sh.show_shadows=True;sh.shadow_intensity=.50;sh.show_specular_highlight=False;sh.show_cavity=False;sh.cavity_type='SCREEN';sh.curvature_ridge_factor=1.05;sh.curvature_valley_factor=.7;sh.cavity_ridge_factor=1.05;sh.cavity_valley_factor=.8;sh.background_type='WORLD'
 S.world.color=rgb('8EC3E1');S.view_settings.view_transform='Standard';S.view_settings.look='None';S.view_settings.exposure=.40;S.view_settings.gamma=1
# Merge static pieces as meshes by material, and rigid child pieces by parent/material.
# Every animated limb remains a separate transform; the joint silhouette stays sharp.
def batch():
 bpy.context.view_layer.update();groups={}
 for o in list(S.objects):
  if o.type!='MESH' or o.name in DYN:continue
  parent=o.parent;ma=o.material_slots[0].material;key=(parent.name if parent else '',ma.name)
  g=groups.setdefault(key,[[],[],[],parent,ma]);v,f,oo,_,_=g
  off=len(v);mw=o.matrix_basis if parent else o.matrix_world
  v.extend([tuple(mw@Vector(vv)) for vv in V] if o.data==C else [tuple(mw@vv.co) for vv in o.data.vertices])
  f.extend([tuple(off+k for k in poly.vertices) for poly in o.data.polygons]);oo.append(o)
 for (pn,mn),(v,f,oo,parent,ma) in groups.items():
  if not v:continue
  me=mesh('batch',v,f);me.materials.append(ma);o=bpy.data.objects.new('batch',me);S.collection.objects.link(o)
  if parent:o.parent=parent
  for old in oo:bpy.data.objects.remove(old,do_unlink=True)
def cam(c,loc,tgt,lens):
 c.location=Vector(loc);c.rotation_euler=(Vector(tgt)-c.location).to_track_quat('-Z','Y').to_euler();c.data.lens=lens

# Scene-specific palette, materials and geometric storytelling.
def heatlight(i):
 sh=S.display.shading
 sh.studio_light='outdoor.sl';sh.shadow_intensity=.57;S.view_settings.exposure=.46
 if i in [0,2,3,4,5,6,8,9]:
  S.world.color=rgb(['9ADCF1','9ADCF1','FFD5A0','FEDBB1','F9CD8F','F5C488','EAB77D','9ADCF1','E3BF91','F6CE96'][i])
  if i>=4:mat('grass','B5A65A');mat('leaf','8EA748');mat('green','698A42');mat('leaf2','C5B650')
  if i in [4,5,8,9]:mat('pave','D4B58E');mat('gray','C6A48C')
  mat('cream','F1D0A7');mat('glass','77C5E3')
 elif i==1:
  S.world.color=rgb('1D3970');sh.studio_light='paint.sl';sh.shadow_intensity=.35;S.view_settings.exposure=.32
  for k,v in {'cream':'D6D5C6','pave':'7599AD','window':'264874','glass':'3E6797','gray':'83A0BA','wood':'BC855A','teal':'1D8F9D'}.items():mat(k,v)
 elif i==7:
  S.world.color=rgb('B9E6F3');sh.studio_light='outdoor.sl';S.view_settings.exposure=.45
  mat('cream','EAF1E7');mat('white','F5F5EC');mat('pave','9DC4C6');mat('window','3D8098')
 elif i==10:
  S.world.color=rgb('94DEF1');mat('grass','59B960');mat('leaf','42B754');mat('green','26965B');mat('leaf2','9CD759');mat('cream','E9E0BB')
 else:
  S.world.color=rgb('D89476');sh.studio_light='outdoor.sl';S.view_settings.exposure=.34
  mat('pave','B99983');mat('road','586173');mat('grass','928E50');mat('leaf','939A45');mat('green','758442');mat('leaf2','C6BD6B')
def voxel_sun(x=0,y=75,z=21,rad=3.7):
 q=emp('sun',(x,y,z))
 for xx in range(-5,6):
  for zz in range(-5,6):
   rr=xx*xx+zz*zz
   if rr<=28:b(xx*rad/5,0,zz*rad/5,rad/5+.015,.5,rad/5+.015,'sun' if rr<20 else 'sun2',q)
 return q
def crate(x,y,z=0,kind='wood',w=.56,d=.52,h=.38,p=None):
 b(x,y,z+h/2,w,d,h,kind,p)
 for zz in [z+.095,z+h-.07]:
  b(x,y-d/2-.011,zz,w+.024,.026,.045,'wood2' if kind=='wood' else 'dark',p)
 for sx in [-1,1]:b(x+sx*w*.4,y-d/2-.012,z+h/2,.053,.03,h,'ochre' if kind=='wood' else 'gray',p)
def ac(x,y,z):
 b(x,y,z,1.30,.26,.38,'white');b(x,y-.15,z-.075,1.13,.042,.11,'dark2')
 for j in range(8):b(x-.50+j*.14,y-.18,z-.072,.095,.018,.026,'gray')
 b(x+.51,y-.17,z+.08,.06,.024,.05,'electric')
def sweat(h,t,visible=True):
 r,torso,hd,_,arms,_=h
 # fast wipe-brow action, alternating then hand lowers
 q=max(0,sin(t*1.7))
 arms[1].rotation_euler.x=-.25-1.7*q*q
 hd.rotation_euler.x=.09+.08*sin(t*1.5)
def hat(h,m='yellow'):
 hd=h[2];b(0,0,.45,.49,.45,.16,m,hd);b(0,-.076,.405,.55,.57,.064,m,hd);b(0,.015,.55,.31,.31,.06,m,hd)
def bag(h,m='dark2'):
 r,torso,hd,legs,arms,_=h
 b(0,.23,.30,.40,.23,.47,m,torso);b(0,.36,.18,.36,.09,.20,'teal',torso)
 for sx in [-1,1]:b(sx*.18,-.177,.31,.044,.024,.45,'dark',torso)
def waterjug(x,y,z,p=None):
 b(x,y,z+.22,.31,.32,.44,'cool',p);b(x,y,z+.48,.22,.22,.07,'white',p);b(x,y,z+.55,.18,.15,.05,'blue2',p);b(x,y-.168,z+.25,.20,.024,.18,'white',p)
def dog(x,y,ang=0,scale=1):
 q=emp('dog',(x,y,.03));q.rotation_euler.z=ang;q.scale=(scale,)*3
 b(0,0,.46,.36,.76,.35,'cream',q);b(0,-.43,.61,.34,.35,.30,'white',q);b(0,-.61,.57,.23,.16,.17,'cream',q);b(0,-.70,.59,.12,.035,.095,'dark2',q)
 for sx in [-1,1]:
  b(sx*.18,-.42,.68,.11,.19,.29,'brown',q);b(sx*.11,-.61,.69,.048,.026,.05,'dark2',q)
 tail=emp('dogtail',(0,.40,.49),q);b(0,.21,.07,.09,.40,.09,'cream',tail)
 legs=[]
 for xx in [-.13,.13]:
  for yy in [-.25,.25]:
   ar=emp('dogleg',(xx,yy,.34),q);b(0,0,-.15,.12,.14,.31,'cream',ar);legs.append(ar)
 return q,tail,legs
def busstop(x,y):
 b(x,y,1.55,.08,.08,3.1,'dark2');b(x,y,2.85,.68,.12,.34,'blue2');text('BUS',x,y-.07,2.85,.22)
 for sx in [-1,1]:b(x+sx*1.32,y+.6,1.35,.10,.10,2.7,'teal')
 b(x,y+.65,2.8,2.95,1.42,.14,'teal');b(x,y+1.22,1.52,2.80,.06,2.25,'glass')
 b(x,y+.7,.53,2.45,.42,.13,'wood')
def building_sign(x,y,z,name,col='teal',w=3.8):
 b(x,y,z,w,.12,.53,col);text(name,x,y-.075,z,.29,'white')
def hardscape():
 ground('pave');b(0,4,.015,7.6,36,.08,'road')
 for y in range(-8,25,3):b(0,y,.061,.09,1.45,.02,'white')
 for sx in [-1,1]:b(sx*3.9,2,.06,.13,38,.16,'curb')
def heatcity(night=False):
 street(night)
 for x,y in [(-5.4,0.6),(5.1,6),(-5.65,13)]:
  b(x,y,.25,1.0,.52,.50,'wood');b(x,y,.50,.95,.48,.035,'wood2')
 # additional street planter and building AC boxes, original geometric detail
 for sx in [-1,1]:
  for y in [4.0,15.0,23.0]:
   b(sx*6.45,y,.29,.85,.85,.58,'cement');b(sx*6.45,y,.61,.64,.64,.06,'dry')
   for j in range(4):b(sx*6.45+(j-1.5)*.15,y,.76,.12,.19,.29,'leaf2')
 for x in [-9.1,9.1]:
  for j in range(5):ac(x,-2.5,1.3+j*.88)
def produce_market():
 ground('tile');b(0,5.,2.4,14,.18,4.8,'cream');building_sign(0,4.76,3.85,'FRESH MARKET','teal',6.0)
 for x in [-4.45,-1.5,1.5,4.45]:
  b(x,3.38,.58,2.53,1.62,1.16,'cream');b(x,3.38,1.19,2.66,1.72,.10,'white')
  for j in range(3):
   for k in range(2):
    xx=x-.75+j*.76;yy=3.0+k*.65
    crate(xx,yy,1.24,'wood',.68,.58,.20)
    if R.random()<.48:
     for m in range(R.randint(3,7)):b(xx+R.uniform(-.22,.22),yy+R.uniform(-.19,.19),1.48,.15,.16,.14,R.choice(['red','orange','leaf2','yellow']))
  b(x,2.54,1.37,1.35,.04,.27,'white');text('PRICE  UP',x,2.502,1.37,.16,'alert')
 # aisles with bright colored packages
 for sx in [-1,1]:
  b(sx*5.4,-.4,1.3,.63,4.5,2.6,'gray')
  for z in [.55,1.20,1.85,2.45]:
   b(sx*5.01,-.4,z,.18,4.6,.09,'white')
   for y in [-2,-1.4,-.7,0,.65,1.35]:b(sx*5.04,y,z+.18,.29,.27,.29,R.choice(['orange','red','teal','yellow','cream']))
def dryfield():
 ground('dry')
 for j in range(230):
  xx=R.uniform(-25,25);yy=R.uniform(-8,22);w=R.uniform(.25,1.25)
  ob=b(xx,yy,.004,w,.033,.011,'soil');ob.rotation_euler.z=R.uniform(0,pi)
 for x in [-13,-9,-5,6,11,16]:
  b(x,14,1.3,.22,.22,2.6,'brown')
  for dx,z,a in [(-.38,2.1,-.8),(.38,1.8,.8)]:
   o=b(x+dx,14,z,.13,.13,1.2,'brown');o.rotation_euler.y=a
def suitcase(h,col='orange'):
 q=emp('luggage',(0,0,0));b(0,0,.36,.48,.35,.58,col,q);b(0,-.18,.36,.41,.036,.47,'wood2',q)
 b(0,0,.78,.32,.08,.08,'dark2',q)
 for sx in [-1,1]:b(sx*.18,0,.065,.13,.14,.13,'dark2',q)
 return q
def cam2(c,t,d,a,b0,lens=34,cut=None):
 u=t/d;v=u*u*(3-2*u);loc=Vector(a[0]).lerp(Vector(b0[0]),v);tgt=Vector(a[1]).lerp(Vector(b0[1]),v)
 if cut and t>=d*.54:
  z=(t-d*.54)/(d*.46);z=z*z*(3-2*z);loc=Vector(cut[0][0]).lerp(Vector(cut[1][0]),z);tgt=Vector(cut[0][1]).lerp(Vector(cut[1][1]),z);lens=cut[2]
 cam(c,loc,tgt,lens)
def stage(i):
 setup(i);heatlight(i);p={};c=bpy.data.objects.new('cam',bpy.data.cameras.new('cam'));S.collection.objects.link(c);S.camera=c;c.data.clip_start=.04;c.data.clip_end=150
 if i==0:
  heatcity(False);voxel_sun(3,75,25,3.9);busstop(-5.7,1.8)
  h=person(-5.1,1.0,30,'navy',0,1,phone=True);bag(h)
  for j,(x,y) in enumerate([(-5.9,6),(5.3,2),(-5.5,13),(5.4,9),(-5.9,17)]):person(x,y,22+j*6,R.choice(['orange','teal','pink','violet']),0,.96,phone=j%2==0)
  vehicle(-2,-7,'blue2');vehicle(2,13,'teal',True)
 elif i==1:
  home(True);ac(1.5,3.84,3.94)
  b(-1.55,1.55,.34,2.65,2.72,.65,'wood');b(-1.55,1.55,.73,2.55,2.66,.21,'white')
  b(-1.55,1.95,.88,2.49,1.75,.10,'sleep');b(-1.55,2.5,.90,1.31,.60,.16,'cream')
  table(2.7,1.3,1.55,.86);chair(2.7,.48)
  p['fan']=emp('desk fan',(2.7,1.30,1.45));b(0,0,-.28,.20,.20,.55,'white',p['fan']);b(0,0,-.52,.58,.39,.10,'white',p['fan'])
  p['blades']=emp('fan rotor',(0,-.08,.10),p['fan'])
  for j in range(4):
   ang=j*pi/2;o=b(.21*sin(ang),0,.21*cos(ang),.18,.06,.35,'cool',p['blades']);o.rotation_euler.y=ang
  b(0,-.075,.10,.17,.15,.17,'white',p['fan'])
  h=person(-2.6,-.15,30,'navy',0,1,'stand',phone=True);person(2.65,.47,30,'pink',0,1,'sit',True)
  # meter envelope and bill, no fabricated figures
  b(2.6,1.05,.93,.61,.43,.028,'paper');b(2.6,1.04,.95,.46,.03,.015,'red')
 elif i==2:
  ground('sand');b(0,11,.15,17,22,.28,'cement');voxel_sun(2,70,26,5.2)
  # skeletal construction skeleton / yellow crane
  for x in [-7,-2,3,8]:
   for y in [5,12,19]:
    b(x,y,3.0,.36,.36,6.0,'gray')
  for z in [3.0,6.0]:
   for y in [5,12,19]:b(.5,y,z,16.2,.31,.28,'gray')
   for x in [-7,-2,3,8]:b(x,12,z,.31,14.2,.28,'gray')
  for x in [-7,-2,3,8]:
   for y in [5,12,19]:b(x,y,6.14,.74,.74,.28,'dark')
  b(9.4,11,6.5,.70,.70,13,'yellow');b(3.5,11,13.1,12.5,.52,.52,'yellow')
  for z in range(1,13):b(9.4,11,z,.88,.83,.06,'ochre')
  p['hook']=emp('crane hook',(1.0,11,9));b(0,0,2.0,.035,.03,4.0,'dark2',p['hook']);b(0,0,-.1,.35,.3,.28,'metal',p['hook']);b(0,0,-.45,1.4,.76,.52,'wood',p['hook'])
  for j in range(6):
   x=-4.7+j*1.64;b(x,-.3,.47,.95,.17,.11,'alert');b(x,-.3,.23,.095,.10,.48,'orange')
  for j,(x,y) in enumerate([(-2.9,.9),(-.7,1.3),(2.0,2.4),(4.5,5.0),(-5,5)]):
   h=person(x,y,30+j*3,'orange' if j!=1 else 'yellow',0,.98,phone=j==1);hat(h);b(0,-.177,.33,.45,.025,.085,'yellow',h[1])
  p['timber']=emp('carried beam',(0,0,0));b(0,0,0,1.62,.24,.25,'wood',p['timber'])
  for x,y in [(-5,3),(5,3),(3,5)]:crate(x,y,0,'wood',1.0,.85,.62)
 elif i==3:
  produce_market()
  for j,(x,y) in enumerate([(-1.4,-2),(1.2,-1.0),(-3.6,2.9),(3.2,2.8),(4.3,-1.5)]):person(x,y,30+j*4,['navy','pink','teal','orange','violet'][j],pi if j<2 else 0,.98,female=j in [1,4],phone=j==0)
  p['basket']=basket()
 elif i==4:
  dryfield();voxel_sun(0,75,27,5)
  b(0,6,.075,14,4,.18,'pave');b(0,8.2,.52,9,.35,.88,'cream')
  p['tank']=vehicle(2.0,5.0,'white',True);p['tank'].rotation_euler.z=pi
  b(0,8.05,.95,3.6,.13,.46,'blue2');text('WATER  SUPPLY',0,7.97,.95,.26,'white')
  for j,(x,y) in enumerate([(-1.8,-1.2),(-.3,1.0),(1.4,2.0),(-1.1,3.6),(1.8,4.4)]):
   h=person(x,y,27+j*8,['navy','orange','pink','teal','violet'][j],pi,.95,female=j%2==0)
   waterjug(.05,-.14,-.71,h[4][1])
  for x,y in [(-4.3,5.4),(-4.3,6.4),(-3.9,6)]:waterjug(x,y,.1)
  p['tap']=emp('tap',(0,6.5,.1));b(0,0,.72,.18,.18,1.44,'metal',p['tap']);b(0,-.28,1.39,.18,.60,.12,'metal',p['tap']);b(0,-.56,1.29,.18,.12,.23,'metal',p['tap'])
  p['drops']=[]
  for j in range(4):
   q=b(0,5.94,1.1-j*.2,.07,.07,.13,'cool');DYN.add(q.name);p['drops'].append(q)
 elif i==5:
  heatcity(False);voxel_sun(1,75,24,5.8)
  # warning board and visibly bare planters
  b(-5.3,1.7,1.28,.13,.13,2.56,'dark2');b(-5.3,1.7,2.63,1.8,.15,.80,'alert');text('HEAT',-5.3,1.60,2.78,.29);text('WARNING',-5.3,1.60,2.47,.23)
  for j,(x,y) in enumerate([(-5,0.2),(-5.4,4.5),(5.1,2),(-5.4,9),(5.5,12)]):
   h=person(x,y,27+j*9,['navy','orange','pink','teal','violet'][j],0,.98,phone=j==0);bag(h) if j==0 else None
  vehicle(-2,-6,'orange');vehicle(2,13,'blue2',True);busstop(5.3,2.0)
 elif i==6:
  heatcity(True);stars()
  # Warm windows are switched off in the middle of the shot using material colors.
  for x,y in [(-5.3,1.2),(-5.8,4),(5.0,1.6),(-5.5,10)]:
   h=person(x,y,30,'navy' if len(H)==0 else R.choice(['pink','orange','teal']),0,1,phone=True)
  vehicle(-2,-7,'blue2');vehicle(2,15,'teal',True)
  b(-5.5,4.2,1.25,.13,.13,2.5,'dark2');b(-5.5,4.2,2.58,.23,.19,.38,'dark2')
  b(-5.5,4.08,2.67,.12,.035,.13,'red');b(-5.5,4.08,2.47,.12,.035,.13,'light')
  mat('light','FFF3B0');mat('light2','FFE1A0');mat('window','274264');S.world.color=rgb('243B66');S.view_settings.exposure=.30
 elif i==7:
  ground('pave');b(0,7,2.8,14,.25,5.6,'white')
  for x in [-4,0,4]:
   b(x,6.8,2.5,3.4,.08,2.5,'glass')
   for z in [1.9,3.1]:b(x,6.74,z,3.42,.08,.06,'white')
  building_sign(0,6.68,4.73,'HOSPITAL','blue2',6.1)
  b(0,6.67,3.84,.26,.05,.70,'red');b(0,6.65,3.84,.70,.05,.26,'red')
  p['ambulance']=vehicle(4,2.7,'white',True);b(0,0,1.48,.64,.45,.14,'red',p['ambulance']);b(0,-.69,.78,1.35,.03,.15,'red',p['ambulance'])
  for j,(x,y) in enumerate([(-2.0,.2),(-.55,.7),(1.15,.7),(-2.4,3.8),(1.8,5)]):
   h=person(x,y,70 if j==0 else 30 if j!=2 else 8,['violet','navy','yellow','white','white'][j],0,.72 if j==2 else .99,female=j==1)
   if j>=3:b(.08,-.179,.42,.14,.023,.16,'red',h[1])
  p['dog']=dog(1.9,-.2,0,.88)
  # waiting bench
  b(-4.0,3.4,.5,2.6,.52,.11,'teal');b(-4,3.68,.9,2.6,.08,.55,'teal')
  for x in [-5.05,-2.95]:b(x,3.4,.24,.12,.16,.48,'dark2')
 elif i==8:
  street(False);voxel_sun(0,74,25,4.8)
  # Shallow water in waterfront road, raised sidewalks and moving wavelets.
  b(0,4,.13,8.22,56,.08,'water')
  p['waves']=[]
  for j in range(10):
   q=emp('flood ripple',(R.uniform(-3.5,3.5),-5+j*2.5,.21));b(0,0,0,R.uniform(.8,2.2),.06,.015,'foam',q);p['waves'].append((q,q.location.copy(),R.random()*pi))
  for j,(x,y) in enumerate([(-5.05,0),(-5.75,3),(5.4,2),(-5.2,7),(5.4,9)]):
   h=person(x,y,30+j*5,['navy','orange','pink','teal','violet'][j],0,.98,female=j==2)
  p['box']=emp('moving box');crate(0,0,0,'wood',.55,.45,.38,p['box'])
  p['car']=vehicle(-1.5,3,'blue2');p['car'].location.z=-.01;p['car'].rotation_euler.z=pi/2
  vehicle(2,12,'white',True)
  for x,y in [(-5.9,3.5),(-5.9,4.1),(-5.5,4.0)]:crate(x,y,.1,'wood',.70,.66,.55)
 elif i==9:
  ground('pave');b(0,6,.035,13,22,.10,'road');b(0,6.85,2.85,12,.18,5.7,'cream');building_sign(0,6.70,4.7,'TRANSIT  CENTER','blue2',7.1)
  for x in [-4.2,0,4.2]:
   b(x,6.71,2.25,3.8,.08,2.45,'glass')
   for z in [1.4,2.5,3.3]:b(x,6.63,z,3.9,.08,.07,'white')
  for x in [-4.4,4.4]:busstop(x,2.9)
  for j,(x,y) in enumerate([(-1.2,-2.0),(.45,-.6),(-3.1,1.6),(3.2,1.1),(0,3.4),(2.6,4.5)]):
   h=person(x,y,30+j*5,['navy','pink','orange','teal','violet','yellow'][j],pi,.98,female=j%2==1);bag(h) if j<2 else None
  p['luggage']=[suitcase(H[j],['orange','teal','yellow','violet'][j]) for j in range(4)]
  vehicle(5,4.2,'blue2',True);vehicle(-5,5.3,'teal',True)
 elif i==10:
  ground('grass');b(0,4,.035,6.6,60,.12,'pave')
  for x in [-8,8]:
   for y in [8,18,27]:
    building(x,y,5.4,6.0,R.randint(4,7),False)
    b(x,y,5.35,4.3,4.1,.24,'green')
    # solar panels on roof-like canopy along sidewalk
    b(x*.60,y,2.5,.12,.12,5,'metal');b(x*.60,y,5.02,3.65,3.3,.14,'navy2')
    for j in range(3):b(x*.60-1.12+j*1.12,y,5.12,1.05,3.20,.06,'blue2')
   for y in [2,8,14,20]:tree(x*.57,y,1.16,False,True)
  b(0,9,1.9,5.6,.15,3.8,'cream');building_sign(0,8.87,3.35,'COOLING CENTER','teal',4.7)
  b(-1.12,8.78,1.3,1.86,.08,2.55,'glass');b(1.12,8.78,1.3,1.86,.08,2.55,'glass')
  # awning, shaded seating, cooling fountain
  b(0,5.85,3.18,5.7,2.6,.16,'teal')
  for x in [-2.6,2.6]:b(x,4.62,1.56,.13,.13,3.1,'metal')
  for x in [-2.2,2.2]:b(x,4.8,.49,1.7,.45,.15,'wood')
  for j,(x,y) in enumerate([(-1.0,.1),(.6,1.2),(-3.3,4),(2.5,4),(1.2,8.2)]):
   h=person(x,y,30+j*7,['navy','yellow','teal','pink','orange'][j],pi,.98,female=j==3)
  p['mists']=[]
  for j in range(12):
   q=b(-2.5+R.random()*5,4.7+R.random()*.60,2.9-R.random()*.25,.09,.09,.09,'foam');DYN.add(q.name);p['mists'].append((q,q.location.copy(),R.random()))
 else:
  street(False,True);voxel_sun(2,75,17,5.6)
  h=person(-5.0,.1,31,'navy',pi,1);bag(h);person(-5.8,.1,8,'yellow',pi,.72)
  p['pet']=dog(-4.2,.1,pi,.78)
  for j,(x,y) in enumerate([(-5.7,7),(5.4,4),(-5.4,12),(5.4,14)]):person(x,y,25+j*5,R.choice(['teal','pink','orange','violet']),pi,.96)
  vehicle(-2,-6,'blue2');vehicle(2,14,'teal',True)
 batch();return c,p
def animate(i,t,d,c,p):
 u=t/d
 for q,loc,ph in trees:q.location=loc+Vector((.032*sin(t*2+ph),.026*cos(t*1.45+ph),.012*sin(t*1.8+ph)))
 if i==0:
  for j,h in enumerate(H):
   x=[-5.1,-5.9,5.3,-5.5,5.4,-5.9][j];y=[1,6,2,13,9,17][j]
   walk(h,t,d,(x,y,.10),(x,y+(-4.6 if j%2==0 else 4.9),.10),1.05,.52)
   if j==0 and 2.7<t<4.5:sweat(h,t)
  veh[0].location.y=-9+22*u;veh[0].rotation_euler.z=pi/2;veh[1].location.y=15-24*u;veh[1].rotation_euler.z=-pi/2
  cam2(c,t,d,((-5.45,-9.1,1.95),(-2.6,10,4.15)),((-4.95,-7.8,2.05),(-2.5,12,4.6)),30,(((-6.0,-5.0,2.05),(-4.5,3.5,1.65)),((-5.8,-4.5,2),(-4.6,2.6,1.65)),34))
 elif i==1:
  p['blades'].rotation_euler.y=t*15
  h=H[0]
  if t<3.1:act(h,t,True);sweat(h,t)
  else:walk(h,t-3.1,d-3.1,(-2.6,-.15,.04),(.95,-.65,.04),1.05,.52);act(h,t,True)
  act(H[1],t,False,True)
  cam2(c,t,d,((-.4,-6.8,2.3),(.1,1.4,1.55)),((.7,-6.3,2.15),(.1,1.15,1.45)),34,(((3.2,-5.6,2.1),(1.05,1.4,1.25)),((2.9,-5.0,2),(1.15,1.0,1.32)),34))
 elif i==2:
  for j,h in enumerate(H):
   x=[-2.9,-.7,2,4.5,-5][j];y=[.9,1.3,2.4,5,5][j];walk(h,min(t,4.15),4.15,(x-1.25,y,.03),(x+.4,y+.7,.03),1.05,.51)
   if t>=4.15:act(h,t,j==1,j!=1);sweat(h,t) if j in [0,2,4] else None
  h=H[0][0];p['timber'].location=(h.location.x+.05,h.location.y-.45,.89 if t<4.15 else .19)
  p['hook'].location.x=1+4.3*sin(t*.27);p['hook'].location.z=9-1.55*min(1,t/4.)
  cam2(c,t,d,((-5.65,-8.1,2.2),(0,4.0,3.35)),((-4.5,-7.35,2.25),(.4,4.0,3.15)),30,(((4.3,-6.3,1.95),(.1,2.0,1.45)),((3.3,-5.65,2.06),(.3,2.0,1.45)),35))
 elif i==3:
  for j,h in enumerate(H):
   if j<2:
    x=[-1.4,1.2][j];y=[-2,-1][j];walk(h,min(t,4.5),4.5,(x-1.4,y,.04),(x,.9,.04),1.1,.52)
    if t>=4.5:act(h,t,j==0,True)
   elif j in [2,3]:act(h,t,False,True)
   else:walk(h,t,d,(4.3,-1.5,.04),(4.3,2,.04),1.05,.45)
  q=H[1][0].location;p['basket'].location=(q.x+.39,q.y-.2,.23+.045*sin(t*5))
  cam2(c,t,d,((2.8,-7.25,2.5),(0,2.2,1.43)),((1.2,-6.6,2.25),(0,2.0,1.42)),34,(((-3.0,-5.4,2.05),(-.9,2.35,1.5)),((-2.4,-4.9,2),(-.8,2.4,1.4)),36))
 elif i==4:
  for j,h in enumerate(H):
   x=[-1.8,-.3,1.4,-1.1,1.8][j];y=[-1.2,1,2,3.6,4.4][j];walk(h,min(t,6),6,(x,y-1.0,.03),(x,y+.85,.03),.91,.43)
   if t>=6:act(h,t,False,True)
  for j,q in enumerate(p['drops']):q.location.z=1.08-((t*1.65+j*.23)%1.03)
  p['tank'].location.x=2.0-1.4*min(1,t/3.0)
  cam2(c,t,d,((3.75,-8.9,2.4),(0,4.0,1.8)),((2.4,-7.9,2.3),(0,4.3,1.8)),32,(((-2.6,-4.9,2.0),(0,4.8,1.2)),((-1.96,-4.5,1.94),(0,5.0,1.2)),36))
 elif i==5:
  for j,h in enumerate(H):
   x=[-5,-5.4,5.1,-5.4,5.5][j];y=[.2,4.5,2,9,12][j];walk(h,t,d,(x,y,.10),(x,y+(-3.8 if j%2==0 else 3.5),.10),1.0,.49)
   if j in [0,1,3] and ((t+j)%4)<2.1:sweat(h,t+j)
  veh[0].location.y=-8+17*u;veh[0].rotation_euler.z=pi/2;veh[1].location.y=13-17*u;veh[1].rotation_euler.z=-pi/2
  cam2(c,t,d,((-5.75,-8.4,1.95),(-2.8,12,5)),((-5.2,-7.2,1.92),(-2.9,12,5.4)),30,(((-5.8,-5.6,1.9),(-4.95,2.2,2.05)),((-5.8,-4.7,1.9),(-4.95,1.4,2.05)),34))
 elif i==6:
  power=t<3.5
  mat('light','FFF3B0' if power else '334660');mat('light2','FFE1A0' if power else '223B56');S.view_settings.exposure=.24 if power else -.08
  for j,h in enumerate(H):
   x=[-5.3,-5.8,5,-5.5][j];y=[1.2,4,1.6,10][j];walk(h,min(t,3.5),3.5,(x,y,.10),(x,y-1.6,.10),1.05,.49)
   if not power:act(h,t,True,True)
  veh[0].location.y=-7+13*min(t,4)/4;veh[0].rotation_euler.z=pi/2;veh[1].location.y=15-10*min(t,4)/4;veh[1].rotation_euler.z=-pi/2
  cam2(c,t,d,((-4.95,-8.8,1.85),(-2.3,15,5.0)),((-4.85,-7.7,1.92),(-2.3,16,5.2)),30,(((-5.55,-5.2,1.8),(-4.8,2.0,1.6)),((-5.5,-4.4,1.8),(-4.8,1.8,1.6)),35))
 elif i==7:
  for j,h in enumerate(H):
   x=[-2,-.55,1.15,-2.4,1.8][j];y=[.2,.7,.7,3.8,5][j];walk(h,t,d,(x,y-1.4,.04),(x,y+2.2,.04),.72 if j==0 else 1.06,.33 if j==0 else .50)
   if j==0 and t>3:sweat(h,t*.7)
  q,tail,legs=p['dog'];q.location.y=-.2+2.9*u;tail.rotation_euler.y=.45*sin(t*7)
  for j,l in enumerate(legs):l.rotation_euler.x=.45*sin(t*8.2+j*pi/2)
  p['ambulance'].location.x=4.0-2.0*min(t/4,1)
  cam2(c,t,d,((2.8,-7.1,2.1),(0,3.2,2.0)),((1.9,-6.3,2.2),(0,3.4,2.0)),32,(((-2.8,-4.7,1.8),(-.5,3.0,1.45)),((-2.0,-4.1,1.9),(0,3.2,1.45)),35))
 elif i==8:
  for q,loc,ph in p['waves']:q.location=loc+Vector((.19*sin(t*1.7+ph),.40*sin(t*.9+ph),0))
  for j,h in enumerate(H):
   x=[-5.05,-5.75,5.4,-5.2,5.4][j];y=[0,3,2,7,9][j];walk(h,t,d,(x,y,.10),(x,y-4.2,.10),.95,.45)
   if j==0:h[4][0].rotation_euler.x=-1.04;h[4][1].rotation_euler.x=-1.04
  q=H[0][0].location;p['box'].location=(q.x,q.y-.48,.93+.04*sin(t*6))
  veh[1].location.y=12-15*u;veh[1].rotation_euler.z=-pi/2
  cam2(c,t,d,((-4.7,-9.5,2.28),(-1.6,11,2.2)),((-4.6,-8.8,2.05),(-1.5,11,2.0)),31,(((-6.2,-5.3,2.0),(-4.75,2.4,1.7)),((-6.1,-5.0,1.92),(-4.7,1.5,1.65)),34))
 elif i==9:
  for j,h in enumerate(H):
   x=[-1.2,.45,-3.1,3.2,0,2.6][j];y=[-2,-.6,1.6,1.1,3.4,4.5][j];walk(h,t,d,(x,y-1.3,.10),(x,y+3.7,.10),1.10,.50)
   if j<4:
    q=h[0].location;p['luggage'][j].location=(q.x+.5,q.y-.45,.10+.011*sin(t*7))
  veh[0].location.y=4.2-5.2*u;veh[0].rotation_euler.z=pi/2;veh[1].location.y=5.3+4.8*u;veh[1].rotation_euler.z=pi/2
  cam2(c,t,d,((2.8,-8.3,2.3),(.1,4.2,2)),((1.1,-7.7,2.16),(.1,4.3,2)),32,(((-2.2,-5.7,2),(0,4.7,1.6)),((-1.7,-5.2,2),(0,4.9,1.6)),34))
 elif i==10:
  for q,loc,ph in p['mists']:q.location=loc+Vector((.09*sin(t*3.1+ph),.07*cos(t*1.7+ph),-((t*.75+ph)%1.7)))
  for j,h in enumerate(H):
   x=[-1,.6,-3.3,2.5,1.2][j];y=[.1,1.2,4,4,8.2][j];walk(h,min(t,7),7,(x,y-1.4,.11),(x,y+2.3,.11),1.08,.47)
   if t>=7:act(h,t,False,True)
  cam2(c,t,d,((2.82,-8.5,2.25),(0,8,3)),((1.7,-7.3,2.1),(0,8,3.05)),31,(((-2.8,-5.2,2.02),(0,6.3,1.75)),((-1.7,-4.4,1.94),(0,6.5,1.8)),34))
 else:
  for j,h in enumerate(H):
   x=[-5,-5.8,-5.7,5.4,-5.4,5.4][j];y=[.1,.1,7,4,12,14][j];walk(h,t,d,(x,y,.10),(x,y+4.0,.10),.81 if j<2 else 1.05,.40 if j<2 else .48)
  q,tail,legs=p['pet'];q.location.y=.1+4*u;tail.rotation_euler.y=.48*sin(t*6.5)
  for j,l in enumerate(legs):l.rotation_euler.x=.46*sin(t*8.5+j*pi/2)
  veh[0].location.y=-8+18*u;veh[0].rotation_euler.z=pi/2;veh[1].location.y=14-19*u;veh[1].rotation_euler.z=-pi/2
  cam2(c,t,d,((-5.75,-7.8,1.95),(-2.6,14,4.8)),((-5.65,-6.1,2.06),(-2.5,15,5.3)),30,(((-5.6,-5.30,2.2),(-4.15,8.8,3.1)),((-5.2,-4.45,2.4),(-4.10,10.6,4.2)),31))
def render(i):
 c,p=stage(i);folder=f'{ROOT}/frames/{i:02d}';os.makedirs(folder,exist_ok=True);N=D[i]*FPS
 if os.getenv('TEST'):
  start=time.time()
  for j,t in enumerate([.8,3.8,6.5] if os.getenv('BENCH') else [.8]):
   animate(i,t,D[i],c,p);S.render.filepath=f'{ROOT}/preview_{i:02d}_{j}.jpg';bpy.ops.render.render(write_still=True)
  print('BENCH',i,round(time.time()-start,2),flush=True);return
 start=time.time()
 for j in range(N):
  f=f'{folder}/f_{j:04d}.jpg'
  if os.path.exists(f) and os.path.getsize(f)>1000:continue
  animate(i,j/FPS,D[i],c,p);S.render.filepath=f;bpy.ops.render.render(write_still=True)
  if j%48==0 or j==N-1:print('PROGRESS',i,j+1,N,round(time.time()-start,1),flush=True)
 print('DONE',i,N,flush=True)
for i in [int(v) for v in os.environ.get('SCENES','0').split(',')]:render(i)
