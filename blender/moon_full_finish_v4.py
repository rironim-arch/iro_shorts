import subprocess,os,math,json,wave
from pathlib import Path
import numpy as np
ROOT=Path('.')
out=Path('final');out.mkdir(exist_ok=True)
D=[235,242,224,211,251,233,206,229,329]
edges=np.cumsum([0]+D)/24
def run(*a):subprocess.run(a,check=True)
def probe(f):
 return json.loads(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration,size:stream=codec_name,codec_type,width,height,r_frame_rate,nb_frames','-of','json',str(f)]))
for i,d in enumerate(D):
 f=Path('clips')/f'scene_{i:02d}.mp4'
 p=probe(f);v=next(z for z in p['streams'] if z['codec_type']=='video')
 assert int(v['nb_frames'])==d and v['width']==1080 and v['height']==1920 and v['r_frame_rate']=='24/1',p
with open('playlist.txt','w') as f:
 for i in range(9):f.write("file '"+str((Path('clips')/f'scene_{i:02d}.mp4').resolve())+"'\n")
run('ffmpeg','-v','error','-y','-f','concat','-safe','0','-i','playlist.txt','-c','copy','silent.mp4')
# Use the actual 103.89s Charon source and remove 0.50s from one measured silence, not speech.
voice=Path('voice/charon_original.wav')
assert voice.exists()
run('ffmpeg','-v','error','-y','-i',str(voice),'-filter_complex','[0:a]atrim=end=22.65,asetpts=PTS-STARTPTS[a];[0:a]atrim=start=23.15,asetpts=PTS-STARTPTS[b];[a][b]concat=n=2:v=0:a=1,atempo=1.15,apad,atrim=end=90[out]','-map','[out]','-ar','24000','-ac','1','voice_90.wav')
# Original scene sound effects, not music: filtered stochastic wind/water/traffic/rumble.
rate=24000;N=90*rate;rng=np.random.default_rng(707);t=np.arange(N)/rate;fx=np.zeros(N,dtype=np.float32)
def texture(a,b,level,low,high,mod=.35):
 i=int(a*rate);j=int(b*rate);n=j-i
 z=rng.normal(0,1,n);spec=np.fft.rfft(z);f=np.fft.rfftfreq(n,1/rate)
 band=(1-np.exp(-(f/max(low,1))**2))*np.exp(-(f/max(high,1))**2)
 z=np.fft.irfft(spec*band,n);z=z/(np.std(z)+1e-7)
 x=np.arange(n)/rate;env=np.minimum(1,np.minimum(x/.45,(n/rate-x)/.45));env=np.maximum(0,env)
 env*=1-mod/2+mod/2*np.sin(2*np.pi*.43*x+1)
 fx[i:j]+=z*env*level
def pulse(at,dur,freq,level):
 i=int(at*rate);n=int(dur*rate);x=np.arange(n)/rate
 env=np.sin(np.pi*np.minimum(1,x/dur))**2
 fx[i:i+n]+=level*np.sin(2*np.pi*freq*x)*env
texture(0,9.8,.009,100,850)
texture(9.8,19.9,.015,70,1700)
texture(19.9,29.2,.024,55,1600,.6)
pulse(26.0,.20,920,.026);pulse(26.25,.20,920,.024)
texture(29.2,38,.017,45,300,.18)
pulse(35,.25,280,.013)
texture(38,48.4,.010,55,500)
pulse(43.2,.12,90,.023)
texture(48.4,58.1,.011,100,950,.4)
# Space shot: no physical space sound. Short low impact effects under land scene only.
texture(66.75,76.3,.017,30,800,.6)
for a in [69.8,71.8,73.3]:texture(a,a+1.8,.019,24,115,.8)
fx=np.clip(fx,-.12,.12)
with wave.open('fx.wav','wb') as f:f.setparams((1,2,rate,N,'NONE','not compressed'));f.writeframes(np.int16(fx*32767).tobytes())
run('ffmpeg','-v','error','-y','-i','voice_90.wav','-i','fx.wav','-filter_complex','[0:a][1:a]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.95:latency=1[a]','-map','[a]','-ar','48000','-ac','1','mix.wav')
# Phrase boundaries follow measured pauses of the actual waveform; split long phrasing into two lines.
captions=[
(0,2.36,'어느 날, 퇴근길에\n하늘을 올려다본 당신.'),
(2.70,4.10,'평소와 다름없는 밤이지만,'),
(4.59,6.60,'달이 지구를 향해\n가까워지기 시작합니다.'),
(7.25,9.19,'아직 아무도 다가올\n재앙을 알지 못합니다.'),
(9.80,11.61,'달은 평소보다\n두 배 가까이 커집니다.'),
(12.26,14.78,'사람들은 거대한 달을 배경으로\n사진을 찍습니다.'),
(15.40,17.52,'하지만 바다에 작용하는\n달의 조석력은'),
(17.80,19.56,'이미 평소의 약 일곱 배에\n달합니다.'),
(19.89,22.48,'밀물이 반복될 때마다\n해안 도시가 물에 잠깁니다.'),
(23.07,25.22,'지하주차장이 침수되고\n도로가 사라집니다.'),
(25.78,28.44,'당신의 휴대전화에도\n긴급 대피 문자가 도착합니다.'),
(29.20,31.20,'당신은 가족을 태우고\n내륙으로 향합니다.'),
(31.79,34.32,'하지만 고속도로는\n대피 차량으로 가득합니다.'),
(34.92,37.35,'주유소에는 기름을 구하려는\n사람들이 몰려듭니다.'),
(38.00,40.47,'달의 조석력은\n평소의 약 사백오십사 배.'),
(41.09,43.15,'발전 시설과 물류 시설이\n피해를 입고,'),
(43.44,45.14,'도시의 불빛이\n하나둘 꺼집니다.'),
(45.70,47.84,'마트에서는 식량과 생수가\n사라집니다.'),
(48.46,50.07,'하늘을 뒤덮은 거대한 달.'),
(50.70,54.44,'강력한 조석력은 바다뿐만 아니라\n지구의 지각까지 변형시킵니다.'),
(55.05,57.55,'당신은 가족의 손을 잡고\n대피소로 향합니다.'),
(58.14,59.73,'달은 로슈 한계에 접근합니다.'),
(60.34,63.76,'지구의 강력한 조석력을 견디지\n못한 달은 서서히 변형되고,'),
(64.22,66.07,'거대한 암석 덩어리로\n부서질 수 있습니다.'),
(66.72,69.22,'수많은 암석 파편이\n지구 주변을 돌기 시작합니다.'),
(69.77,71.19,'일부는 대기권으로 떨어지고,'),
(71.64,73.55,'밤하늘은 거대한 불빛으로\n물듭니다.'),
(74.12,75.62,'인류의 생존마저 위협받습니다.'),
(76.30,77.65,'만약 당신이 살아남는다면,'),
(78.12,81.22,'달 대신 토성처럼 거대한 고리를\n마주할지도 모릅니다.'),
(81.80,84.66,'인류가 본 가장 아름답고도\n비극적인 하늘.'),
(85.30,86.59,'다행히 현실의 달은'),
(86.87,89.90,'매년 약 삼 점 팔 센티미터씩\n지구에서 멀어지고 있습니다.')
]
import re
script=Path('voice/script.txt').read_text()
norm=lambda t:re.sub(r'\s+','',t)
assert norm(script)==norm(''.join(c[2] for c in captions)), 'Narration and captions mismatch'
(out/'narration_script.txt').write_text(script)
def atime(x):
 v=int(round(x*100));return f'{v//360000}:{v//6000%60:02d}:{v//100%60:02d}.{v%100:02d}'
header="""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
ScaledBorderAndShadow: yes
[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Time,NanumMyeongjo,48,&H00FFFFFF,&H000000FF,&H80000000,&H90000000,0,0,0,0,100,100,0,0,1,1.6,2.5,7,66,65,254,1
Style: Small,NanumMyeongjo,27,&H00FFFFFF,&H000000FF,&H80000000,&H90000000,0,0,0,0,100,100,0,0,1,1.0,1.8,7,66,65,254,1
Style: Caption,NanumGothic,52,&H00FFFFFF,&H000000FF,&H00211E1A,&H90000000,1,0,0,0,100,100,0,0,1,2.5,2.8,5,70,70,0,1
Style: Title,NanumGothic,72,&H00FFFFFF,&H000000FF,&H00211E1A,&H90000000,1,0,0,0,100,100,0,0,1,3.5,3.5,5,60,60,0,1
[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
def event(a,b,style,txt,layer=0):return f'Dialogue: {layer},{atime(a)},{atime(b)},{style},,0,0,0,,{txt}\n'
dist=[384400,360000,200000,100000,70000,50000,30000,18000,18000,18000]
days=[0,24,48,96,120,144,168,192,216,240]
with open('timeline_full.ass','w') as f:
 f.write(header)
 for n in range(2160):
  sec=n/24;i=min(8,int(np.searchsorted(edges,sec,side='right')-1));t=(sec-edges[i])/(edges[i+1]-edges[i])
  hour=int(days[i]+(days[i+1]-days[i])*t);d=int(dist[i]+(dist[i+1]-dist[i])*t)
  if i<7:
   v=f'가상 {hour//24+1}일차 {hour%24:02d}시\\N{d:,} km'
  else:v='붕괴 가능성 · 가상 이후' if i==7 else '가상 고리 형성 가능성'
  f.write(event(sec,(n+1)/24,'Time',v))
 f.write(event(0,edges[7],'Small','{\\pos(66,380)}지구–달 중심 간 거리 · 가상 시뮬레이션',1))
 f.write(event(edges[7],90,'Small','{\\pos(66,330)}가상 연출 · 실제 미래 예측이 아님',1))
 for a,b,c in captions:
  for w in ['두 배','일곱 배','사백오십사 배','로슈 한계','긴급 대피','거대한 고리','삼 점 팔 센티미터']:
   c=c.replace(w,'{\\c&H0046D9FF&}'+w+'{\\c&H00FFFFFF&}')
  f.write(event(a,b,'Caption','{\\pos(540,1050)}'+c.replace('\n','\\N'),2))
 # Header is a short restrained hook and not a second competing paragraph.
 f.write(event(0,1.6,'Title','{\\pos(540,790)\\fad(80,300)}달이 지구에 가까워진다면?',3))
 f.write(event(87.4,90,'Small','{\\pos(66,1420)}NASA SVS · Poly Haven CC0 · Car Concept CC BY 4.0',3))
run('ffmpeg','-v','error','-y','-i','silent.mp4','-i','mix.wav','-vf','ass=timeline_full.ass','-map','0:v:0','-map','1:a:0','-c:v','libx264','-preset','fast','-crf','19','-pix_fmt','yuv420p','-r','24','-c:a','aac','-b:a','160k','-movflags','+faststart','-t','90',str(out/'moon_90s_cinematic_v4.mp4'))
p=probe(out/'moon_90s_cinematic_v4.mp4');v=next(x for x in p['streams'] if x['codec_type']=='video');assert int(v['nb_frames'])==2160 and v['width']==1080 and v['height']==1920 and abs(float(p['format']['duration'])-90)<.05 and any(x['codec_name']=='aac' for x in p['streams']),p
(out/'video_info.json').write_text(json.dumps(p,indent=2))
run('ffmpeg','-v','error','-y','-i',str(out/'moon_90s_cinematic_v4.mp4'),'-vf','fps=1/5,scale=216:384,tile=6x3','-frames:v','1',str(out/'preview.jpg'))
cover="""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Main,NanumGothic,104,&H00FFFFFF,&H000000FF,&H001A1B21,&H80000000,1,0,0,0,100,100,0,0,1,5,4,5,60,60,30,1
Style: Small,NanumMyeongjo,46,&H00FFFFFF,&H000000FF,&H00211E1A,&H80000000,0,0,0,0,100,100,0,0,1,2,3,5,60,60,30,1
[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
Dialogue: 0,0:00:00.00,0:00:20.00,Main,,0,0,0,,{\\pos(540,1050)}달이 너무\\N가까워졌다
Dialogue: 1,0:00:00.00,0:00:20.00,Small,,0,0,0,,{\\pos(540,850)}WHAT IF · 가상 시뮬레이션
"""
Path('cover.ass').write_text(cover)
run('ffmpeg','-v','error','-y','-ss','5','-i','clips/scene_06.mp4','-vf','ass=cover.ass','-frames:v','1',str(out/'moon_cover.jpg'))
(out/'asset_credits.txt').write_text('Hypothetical Blender visualization, not a real prediction.\nMoon color: NASA SVS / Ernie Wright, CGI Moon Kit https://science.nasa.gov/svs/cgi-moon-kit/\nEarth: NASA/Goddard Space Flight Center Scientific Visualization Studio / Reto Stockli, NASA Earth Observatory, Eric Sokolowsky, Blue Marble https://svs.gsfc.nasa.gov/2915/\nHDRI Shanghai Bund by Greg Zaal, and street_lamp_01, potted_plant_01, steel_frame_shelves_02, cardboard_box_01, painted_wooden_bench: Poly Haven CC0 https://polyhaven.com/license\nVehicle: Car Concept by Eric Chadwick / Darmstadt Graphics Group GmbH, based on Unity Fan, Khronos glTF Sample Assets. CC BY 4.0 https://creativecommons.org/licenses/by/4.0/ https://github.com/KhronosGroup/glTF-Sample-Assets/tree/main/Models/CarConcept ; vehicle rescaled, placed, lights changed, identifiable logo / plate geometry excluded and tire material replaced. No trademark endorsement.\nOriginal fictional Korean script and Charon narration provided by existing user project. Sound effects generated procedurally; no music.\n')
