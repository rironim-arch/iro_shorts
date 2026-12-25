"""Download explicitly chosen CC0 assets and check known hashes."""
import json,urllib.request,pathlib,hashlib,os
from concurrent.futures import ThreadPoolExecutor
P=pathlib.Path('.')
HEADERS={'User-Agent':'IRO-Studio / public CC0 assets'}
def fetch(url,dst,md5=None):
 dst=pathlib.Path(dst);dst.parent.mkdir(parents=True,exist_ok=True)
 if dst.exists() and (not md5 or hashlib.md5(dst.read_bytes()).hexdigest()==md5):return
 r=urllib.request.urlopen(urllib.request.Request(url,headers=HEADERS),timeout=120)
 with open(str(dst)+'.part','wb') as f:
  while True:
   b=r.read(1024*1024)
   if not b:break
   f.write(b)
 if md5:assert hashlib.md5(pathlib.Path(str(dst)+'.part').read_bytes()).hexdigest()==md5,dst
 os.replace(str(dst)+'.part',dst)
def main():
 stage=int(os.getenv('IRO_STAGE','-1'))
 assets=[('https://assets.science.nasa.gov/content/dam/science/cds/svs/a000000/a004700/a004720/lroc_color_16bit_srgb_4k.tif','moon_new.tif',None)]
 if stage in [-1,0,1,2,7]:assets.append(('https://dl.polyhaven.org/file/ph-assets/HDRIs/hdr/8k/shanghai_bund_8k.hdr','shanghai8k.hdr','823724925f85ec1e7c32f271760ca806'))
 if stage in [-1,3,4,5,6,8]:assets.append(('https://dl.polyhaven.org/file/ph-assets/HDRIs/hdr/4k/shanghai_bund_4k.hdr','shanghai.hdr','8ea5ea7bbd5f862aa6010334bab8a822'))
 names={0:['potted_plant_01'],1:['street_lamp_01'],2:['street_lamp_01'],3:[],4:['steel_frame_shelves_02','cardboard_box_01'],5:['painted_wooden_bench'],6:[],7:['street_lamp_01'],8:[]}
 for n in names[stage] if stage!=-1 else sorted(set(sum(names.values(),[]))):
  with urllib.request.urlopen(urllib.request.Request('https://api.polyhaven.com/files/'+n,headers=HEADERS),timeout=30) as resp:x=json.load(resp)['gltf']['1k']['gltf']
  d=P/'models'/n
  assets.append((x['url'],d/(n+'_1k.gltf'),x['md5']))
  for name,item in x['include'].items():assets.append((item['url'],d/name,item['md5']))
 if stage in [-1,3]:assets.append(('https://raw.githubusercontent.com/KhronosGroup/glTF-Sample-Assets/main/Models/CarConcept/glTF-Binary/CarConcept.glb','models/car_concept/CarConcept.glb',None))
 if stage in [-1,6,8]:assets.append(('https://assets.science.nasa.gov/content/dam/science/cds/svs/a000000/a002900/a002915/bluemarble-2048.png','earth2k.png',None))
 def retry(x):
  import time
  for i in range(3):
   try:fetch(*x);return
   except Exception:
    if i==2:raise
    time.sleep(2**i)
 with ThreadPoolExecutor(6) as pool:list(pool.map(retry,assets))
 if stage in [-1,3]:assert hashlib.sha256(pathlib.Path('models/car_concept/CarConcept.glb').read_bytes()).hexdigest()=='c272098089d78c5cd9fd9f24ff50ee8acf8d932c55f2d55fc10adb6c8998966b'
 if stage in [-1,6,8]:assert hashlib.sha256(pathlib.Path('earth2k.png').read_bytes()).hexdigest()=='ae6214b078ed0864c96f74bcb10ae3021f6eb116f8059797efe0fa9ea8b89d35'
 b=pathlib.Path('moon_new.tif').read_bytes()
 assert b[:4] in [b'II*\0',b'MM\0*'],'NASA texture not TIFF'
 assert hashlib.sha256(b).hexdigest()=='9731fa8af425b6c2f88f277ecca82bf8c603f3743894f64ed7b25c5bfefa22ff','NASA TIFF hash mismatch'
if __name__=='__main__':main()
