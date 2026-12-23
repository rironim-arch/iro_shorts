#!/usr/bin/env python3
"""Assemble the 12-scene 120-second heat WHAT IF video. Uses actual Charon recording,
locally synthesized action & environmental Foley, no music, Korean ASS captions."""
from pathlib import Path
import os, time, math, subprocess as sp
import numpy as np
from scipy.io import wavfile
from scipy import signal
ROOT=Path(os.environ.get('HEAT_ROOT',Path(__file__).resolve().parent/'build'))
OUT=Path(os.environ.get('HEAT_OUT','/mnt/data'));OUT.mkdir(parents=True,exist_ok=True)
SRC=Path(os.environ.get('CHARON_WAV',Path(__file__).with_name('charon_original.wav')))
RATE=24000; N=RATE*10; FPS=24; D=10
B=[0,10.6218,18.9195,27.1722,35.3903,43.1161,53.1883,62.1181,70.1033,79.6746,87.2038,96.9981,107.23]
# Internal pauses from waveform, original audio timestamps. Captions summarize spoken clause.
CAP=[
[(0,2.29,'고작 5도라고','생각하십니까?'),(2.29,7.18,'2025년 지구 평균기온','14.97℃'),(7.18,10.62,'지구가 더 뜨거워진다면?','우리의 일상은 어떻게 달라질까?')],
[(10.62,14.18,'밤새 에어컨을 틀고도','제대로 잠들지 못합니다.'),(14.18,18.92,'더위만큼 무서운 건','매달 날아오는 전기요금입니다.')],
[(18.92,23.39,'야외 노동의 작업시간이','줄어들기 시작합니다.'),(23.39,27.17,'일할 수 있는 시간이 줄면','소득에도 영향을 받습니다.')],
[(27.17,31.07,'폭염과 가뭄으로','농작물 생산이 불안정해집니다.'),(31.07,35.39,'평범했던 과일과 채소도','부담스러워질 수 있습니다.')],
[(35.39,39.27,'물 부족이 심각한 지역에서는','제한급수가 시행될 수 있습니다.'),(39.27,43.12,'마음껏 사용하던 물도','관리해야 하는 자원이 됩니다.')],
[(43.12,47.10,'과거 50년에 한 번 발생하던','극단적 고온 현상.'),(47.10,53.19,'산업화 이전보다 4℃ 오르면','발생 빈도는 약 39배로 전망됩니다.')],
[(53.19,57.64,'모든 가정이 에어컨을 가동하면','전력망의 부담이 커집니다.'),(57.64,62.12,'폭염 속 정전은','생존의 문제가 됩니다.')],
[(62.12,64.42,'온열질환 환자가','늘어납니다.'),(64.42,70.10,'노인, 어린아이, 반려동물에게','여름은 더욱 위험해집니다.')],
[(70.10,75.68,'해안 침수 위험이 커지고','취약 주택의 보험료도 오를 수 있습니다.'),(75.68,79.67,'일부는 평생 모아 마련한 집을','떠나야 할 수도 있습니다.')],
[(79.67,84.06,'사람들은 서늘하고 물이 풍부한','지역으로 이동합니다.'),(84.06,87.20,'주택과 일자리를 둘러싼','경쟁이 심해집니다.')],
[(87.20,92.79,'학교·직장의 시간이 바뀌고','냉방시설과 그늘막이 늘어납니다.'),(92.79,97.00,'하지만 모두가 그 비용을','감당할 수 있는 것은 아닙니다.')],
[(97.00,99.75,'지구는 멸망하지','않을지도 모릅니다.'),(99.75,103.04,'하지만 살아가는 데 드는','비용은 달라집니다.'),(103.04,107.23,'당신은 지금과 같은 월급으로','그 세상을 살아갈 수 있겠습니까?')]
]
AGE=[1.47,2,2,3,3,4,4,4,5,5,5,5]
MET=['2025년 관측값','열대야 · 전기요금','야외 노동 · 근로소득','농산물 · 식비','물 부족 · 생활용수','극한 고온 · IPCC 전망','전력 수요 · 정전 위험','온열질환 · 취약계층','해안 침수 · 주거비','기후 이주 · 일자리','도시 · 기후 적응','달라지는 생활비']
def run(args):
 sp.run(['ffmpeg','-hide_banner','-loglevel','error','-y','-filter_threads','1']+list(map(str,args)),check=True)
def rms(x):return np.sqrt(np.mean(x*x)+1e-12)
def fade(x,msec):
 n=min(int(RATE*msec/1000),len(x)//2)
 if n:
  w=np.linspace(0,1,n);x[:n]*=w[...,None] if x.ndim==2 else w;x[-n:]*=w[::-1,None] if x.ndim==2 else w[::-1]
 return x
def save_wav(path,x):wavfile.write(path,RATE,(np.clip(x,-.999,.999)*32767).astype(np.int16))
rng=np.random.default_rng(241224)
t=np.arange(N)/RATE
def noise(length,lo,hi):
 n=int(length*RATE);x=rng.standard_normal(n)
 x=signal.sosfilt(signal.butter(2,[lo,hi],btype='bandpass',fs=RATE,output='sos'),x)
 return x/(rms(x)+1e-9)
def stereo(x,pan=0):
 return np.stack((x*np.sqrt((1-pan)/2),x*np.sqrt((1+pan)/2)),axis=1)
def insert(track,x,start,vol,pan=0):
 j=max(0,int(start*RATE));n=min(len(x),len(track)-j)
 if n>0:track[j:j+n]+=stereo(x[:n],pan)*vol
def dec(length,rate):
 return np.exp(-np.arange(int(length*RATE))/RATE*rate)
def thud():
 tt=np.arange(int(.17*RATE))/RATE
 return fade((.55*noise(.17,115,1300)+.65*np.sin(2*np.pi*(83*tt-54*tt*tt)))*np.exp(-tt*27),5)
def foot(track,start=0.4,end=9.6,step=.46,vol=.04,pan=0):
 for k,ts in enumerate(np.arange(start,end,step)):
  insert(track,thud(),ts,vol*rng.uniform(.7,1.2),pan+(.1 if k%2 else -.1))
def beep(f=950,length=.12):
 tt=np.arange(int(RATE*length))/RATE
 return fade(np.sin(2*np.pi*f*tt)*.8+np.sin(2*np.pi*f*tt*2)*.15,12)
def engine(length,f=47):
 tt=np.arange(int(length*RATE))/RATE
 freq=f+18*np.sin(np.pi*tt/length);phi=2*np.pi*np.cumsum(freq)/RATE
 return fade((.42*np.sin(phi)+.22*np.sin(2*phi)+.14*np.sin(3*phi)+.55*noise(length,65,440))*(.3+.7*np.sin(np.pi*tt/length)),330)
def fan():
 return .40*noise(10,90,460)+.24*noise(10,600,1800)+.10*np.sin(2*np.pi*118*t)*(1+.28*np.sin(2*np.pi*3*t))
def tap_drop():
 tt=np.arange(int(.21*RATE))/RATE
 return fade((.55*np.sin(2*np.pi*(860*tt-1450*tt*tt))+.4*noise(.21,380,4600))*np.exp(-tt*28),5)
def metal():
 tt=np.arange(int(.36*RATE))/RATE
 return fade((.42*np.sin(2*np.pi*620*tt)*np.exp(-tt*18)+.35*np.sin(2*np.pi*1490*tt)*np.exp(-tt*21)+.6*noise(.36,270,4300)*np.exp(-tt*39)),5)
def ambience(i):
 a=np.zeros((N,2))
 if i==1:
  x=fan();insert(a,x,0,.023,-.26)
 elif i==3:
  insert(a,noise(10,190,1100)*(1+.13*np.sin(2*np.pi*.3*t)),0,.015,.15)
  insert(a,noise(10,60,240),0,.008,-.4)
 elif i==4:
  insert(a,noise(10,100,1300)*(1+.32*np.sin(2*np.pi*.37*t)),0,.018,-.1)
 elif i==6:
  x=fan()*(1-np.clip((t-4.85)*2.0,0,1));insert(a,x,0,.021,.13)
  insert(a,noise(10,100,750),0,.009,-.1)
 elif i==8:
  insert(a,noise(10,220,3400)*(1+.20*np.sin(2*np.pi*.7*t)),0,.031,-.18)
 elif i==7:
  insert(a,noise(10,110,700),0,.010,-.2)
 else:
  insert(a,noise(10,80,780)*(1+.20*np.sin(2*np.pi*.29*t)),0,.020,-.12)
  if i in [2,5,9,10,11]:
   cic=(.4+.6*np.maximum(0,np.sin(2*np.pi*1.25*t)))*np.sin(2*np.pi*2720*t+.8*np.sin(2*np.pi*9*t));insert(a,cic,0,.007,.4)
 return fade(a,170)
def actions(i):
 a=np.zeros((N,2))
 if i==0:
  foot(a,0.3,9.6,.48,.061,-.18);insert(a,engine(3.3),1.25,.055,.4);insert(a,engine(3.1,61),6.15,.044,-.38)
 elif i==1:
  insert(a,beep(1120,.13),1.1,.04,-.4)
  for ts in [2.15,2.55,6.0,6.4]:
   insert(a,fade(noise(.26,250,1900)*dec(.26,14),8),ts,.031,.22)
 elif i==2:
  foot(a,.4,9.3,.43,.047,-.3)
  for ts in [1.4,2.5,4.1,5.8,7.2,8.7]:insert(a,metal(),ts,.074,.32)
  insert(a,engine(3.8,35),3.1,.045,.1)
 elif i==3:
  foot(a,.3,4.8,.46,.055,-.2);foot(a,6.2,9.6,.49,.045,.20)
  for ts in [3.2,6.0,7.1,8.2]:
   insert(a,beep(1260,.10),ts,.055,.37)
   insert(a,thud(),ts+.20,.032,.27)
 elif i==4:
  foot(a,.2,9.6,.49,.056,-.27)
  for ts in np.arange(1,9.6,.58):insert(a,tap_drop(),ts,.051,.4)
 elif i==5:
  foot(a,.4,9.5,.40,.055,-.18)
  insert(a,engine(3.4),.4,.035,.43)
  for ts in [4.8,5.2,6.2]:insert(a,beep(880,.15),ts,.025,.28)
 elif i==6:
  foot(a,.5,9.6,.51,.050,-.2)
  insert(a,engine(3.8),.7,.040,.50)
  insert(a,fade(noise(.38,120,3000)*dec(.38,20),6),4.85,.085,.15)
  for ts in [5.3,5.65]:insert(a,beep(490,.15),ts,.031,.30)
 elif i==7:
  foot(a,.3,9.6,.43,.056,-.22)
  l=3.1;tt=np.arange(int(l*RATE))/RATE;f=720+190*np.sin(2*np.pi*.61*tt);phi=np.cumsum(f)*2*np.pi/RATE
  insert(a,fade(np.sin(phi)*.72+np.sin(2*phi)*.13,300),1,.047,.51)
  for ts in [5.5,5.83,7.1]:
   tt=np.arange(int(.18*RATE))/RATE;v=(.48*np.sin(2*np.pi*(150*tt-90*tt*tt))+.60*noise(.18,230,2300))*np.exp(-tt*17)
   insert(a,fade(v,8),ts,.039,-.40)
 elif i==8:
  for ts in np.arange(.3,9.6,.52):
   insert(a,fade(noise(.35,230,3700)*dec(.35,11),10),ts,.053,-.2)
 elif i==9:
  foot(a,.3,9.8,.44,.056,-.2);insert(a,engine(4.8,39),1.3,.055,.39)
  for ts in np.arange(.5,9.3,.65):insert(a,fade(noise(.20,190,950)*dec(.2,10),5),ts,.032,.16)
 elif i==10:
  foot(a,.3,9.5,.45,.056,-.25);insert(a,fade(noise(4.0,900,4800),200),4.8,.028,.36)
 elif i==11:
  foot(a,.4,9.2,.49,.048,-.22)
  insert(a,engine(3.8),1.1,.038,.37);insert(a,engine(3.0,52),6.4,.030,.45)
 return fade(a,85)
# audio: map speech time precisely to ten-second clips using natural tempo except long scenes.
voice,env,foley=[],[],[]
off=[]; tempos=[]
for i in range(12):
 duration=B[i+1]-B[i];tempo=max(1,duration/9.60);time0=.12+(9.73-duration/tempo)/2
 off.append(time0);tempos.append(tempo)
 fname=ROOT/f'speech_{i:02d}.wav'
 run(['-ss',f'{B[i]:.5f}','-i',SRC,'-t',f'{duration/tempo:.5f}','-af',f'atempo={tempo:.6f}','-ar',RATE,'-ac','1',fname])
 sr,x=wavfile.read(fname);x=x.astype(np.float32)/32768; x=fade(x,12)
 v=np.zeros(N,dtype=np.float32);j=int(time0*RATE);n=min(N-j,len(x));v[j:j+n]=x[:n]
 # normalize speech with target RMS on active samples; modest dynamic compression for consistency
 active=np.abs(v)>.012;target=.14; g=np.clip(target/(rms(v[active])+1e-9),.60,2.8)
 v=np.tanh(v*g*1.12)/1.12
 voice.append(v);env.append(ambience(i));foley.append(actions(i))
v=np.concatenate(voice);e=np.concatenate(env);f=np.concatenate(foley)
# Duck sound by voice activity smoothly, not a sharp gate
window=np.ones(int(RATE*.045))/int(RATE*.045)
loud=np.sqrt(np.maximum(0,signal.fftconvolve(v*v,window,mode='same')))
duck=1-.43*np.clip(loud/.075,0,1)
e=e*duck[:,None];f=f*(.84+.16*duck[:,None])
mix=stereo(v)*1.18+e+f
peak=np.max(np.abs(mix))
mix*=min(1,.94/(peak+1e-9))
save_wav(ROOT/'narration.wav',stereo(v));save_wav(ROOT/'ambience.wav',e);save_wav(ROOT/'action.wav',f);save_wav(ROOT/'mix.wav',mix)
print('AUDIO READY', 'peak',np.max(np.abs(mix)), 'voice seconds',len(v)/RATE,flush=True)

header="""[Script Info]
ScriptType: v4.00+
PlayResX: 540
PlayResY: 960
WrapStyle: 2
ScaledBorderAndShadow: yes
[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Label,Noto Sans CJK KR,24,&H00FFFFFF,&H00FFFFFF,&H00201916,&H80201916,-1,0,0,0,100,100,0,0,1,1.8,0,7,28,28,103,1
Style: Clock,Noto Serif CJK KR,62,&H004ADFFF,&H00FFFFFF,&H00201916,&H80201916,-1,0,0,0,100,100,0,0,1,2.4,0,7,28,28,133,1
Style: Absolute,Noto Sans CJK KR,26,&H00FFFFFF,&H00FFFFFF,&H00201916,&H80201916,-1,0,0,0,100,100,0,0,1,1.8,0,7,29,29,205,1
Style: Small,Noto Sans CJK KR,18,&H00FFFFFF,&H00FFFFFF,&H00201916,&H80201916,0,0,0,0,100,100,0,0,1,1.3,0,9,28,28,103,1
Style: Metric,Noto Sans CJK KR,22,&H00FFFFFF,&H00FFFFFF,&H00201916,&H80201916,-1,0,0,0,100,100,0,0,1,1.6,0,7,29,29,240,1
Style: Caption,Noto Sans CJK KR,29,&H00FFFFFF,&H00FFFFFF,&H00201916,&H80201916,-1,0,0,0,100,100,0,0,1,2.8,0,5,25,25,0,1
Style: Cover,Noto Sans CJK KR,64,&H00FFFFFF,&H00FFFFFF,&H00201916,&H80201916,-1,0,0,0,100,100,0,0,1,4,1,5,25,25,0,1
[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
def ts(sec):
 centis=round(max(0,sec)*100);h,centis=divmod(centis,360000);m,centis=divmod(centis,6000);s,k=divmod(centis,100)
 return f'{h}:{m:02}:{s:02}.{k:02}'
def event(start,end,style,txt):
 return f'Dialogue: 0,{ts(start)},{ts(end)},{style},,0,0,0,,{txt}\n'
for i in range(12):
 ass=header
 ass+=event(0,10,'Label','산업화 이전 대비')
 ass+=event(0,10,'Small','가상 시뮬레이션')
 ass+=event(0,10,'Metric',MET[i])
 for j in range(120):
  now=j/12;end=(j+1)/12;u=min(now/1.08,1)
  prev=AGE[max(0,i-1)];v=prev+(AGE[i]-prev)*(u*u*(3-2*u))
  if i==0:delta='+1.47℃';absolute='14.97℃'
  else:delta=f'+{v:.1f}℃';absolute=f'약 {13.50+v:.1f}℃'
  ass+=event(now,end,'Clock',delta)
  ass+=event(now,end,'Absolute','지구 평균기온  '+absolute)
 for k,(a,b,p,q) in enumerate(CAP[i]):
  st=off[i]+(a-B[i])/tempos[i];en=off[i]+(b-B[i])/tempos[i]
  if k==0:st=max(.1,st-.15)
  if k==len(CAP[i])-1:en=9.85
  size=32 if max(len(p),len(q))>18 else 36
  ass+=event(st,en,'Caption',r'{\pos(270,570)\fad(90,85)\fs'+str(size)+'}'+p+r'\N{\c&H004ADFFF&}'+q)
 (ROOT/f'cap_{i:02d}.ass').write_text(ass,encoding='utf-8')
(ROOT/'cover.ass').write_text(header+event(0,5,'Cover',r'{\pos(270,548)}지구 평균기온이\N{\c&H004ADFFF&}5℃ 올라간다면?'),encoding='utf-8')
print('CAPTIONS READY',flush=True)
if os.getenv('AUDIO_ONLY'):raise SystemExit(0)
# Render cover from actual first-scene frame before waiting on full export.
while not (ROOT/'frames/00/f_0030.jpg').exists():time.sleep(2)
time.sleep(.5)
run(['-i',ROOT/'frames/00/f_0030.jpg','-vf',f'eq=saturation=1.1:contrast=1.016,ass={ROOT}/cover.ass','-frames:v','1','-q:v','2',OUT/'whatif_heat_5C_cover.jpg'])
# Encode each 10-second cut once. Burn captions per cut; stream-copy final concatenation.
pending=set(range(12))
while pending:
 for i in sorted(pending):
  folder=ROOT/f'frames/{i:02d}'
  end=folder/'f_0239.jpg'
  if end.exists() and end.stat().st_size>1000:
   time.sleep(.5)
   print('ENCODING',i,flush=True)
   run(['-framerate',FPS,'-i',folder/'f_%04d.jpg','-frames:v',240,'-vf',f'eq=saturation=1.10:contrast=1.016,ass={ROOT}/cap_{i:02d}.ass','-an','-c:v','libx264','-threads',2,'-preset','veryfast','-crf',17,'-pix_fmt','yuv420p',ROOT/f'clip_{i:02d}.mp4'])
   pending.remove(i);print('ENCODED',i,flush=True)
 time.sleep(2)
(ROOT/'concat.txt').write_text(''.join(f"file '{ROOT}/clip_{i:02d}.mp4'\n" for i in range(12)))
run(['-f','concat','-safe',0,'-i',ROOT/'concat.txt','-i',ROOT/'mix.wav','-map','0:v:0','-map','1:a:0','-c:v','copy','-c:a','aac','-b:a','192k','-ar','48000','-t','120','-movflags','+faststart',OUT/'whatif_heat_5C_voxel_FHD.mp4'])
print('ALL DONE',flush=True)
