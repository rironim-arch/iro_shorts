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
 assets=[('https://assets.science.nasa.gov/content/dam/science/cds/svs/a000000/a004700/a004720/lroc_color_16bit_srgb_4k.tif','moon_new.tif',None),('https://dl.polyhaven.org/file/ph-assets/HDRIs/hdr/8k/shanghai_bund_8k.hdr','shanghai8k.hdr','823724925f85ec1e7c32f271760ca806')]
 for n in ['street_lamp_01','potted_plant_01']:
  with urllib.request.urlopen(urllib.request.Request('https://api.polyhaven.com/files/'+n,headers=HEADERS),timeout=30) as resp:x=json.load(resp)['gltf']['1k']['gltf']
  d=P/'models'/n
  assets.append((x['url'],d/(n+'_1k.gltf'),x['md5']))
  for name,item in x['include'].items():assets.append((item['url'],d/name,item['md5']))
 with ThreadPoolExecutor(6) as pool:list(pool.map(lambda x:fetch(*x),assets))
 b=pathlib.Path('moon_new.tif').read_bytes()
 assert b[:4] in [b'II*\0',b'MM\0*'],'NASA texture not TIFF'
if __name__=='__main__':main()
