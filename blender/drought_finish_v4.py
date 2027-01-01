"""Assemble original 90-second footage, Korean Charon narration and original non-musical foley."""
import json, os, wave, math, subprocess
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parent
SC=json.loads((ROOT/'drought_scenes_v4.json').read_text())
work=Path.cwd();out=work/'drought_final';out.mkdir(exist_ok=True)
SR=48000;D=sum(x['dur'] for x in SC);assert D==90
RNG=np.random.default_rng(811)
def cmd(a):subprocess.run(a,check=True)
def read_wav(p):
 with wave.open(str(p),'rb') as w:
  assert w.getsampwidth()==2 and w.getframerate()==SR
  a=np.frombuffer(w.readframes(w.getnframes()),dtype='<i2').astype(np.float32)/32768
  return a.reshape(-1,w.getnchannels()).mean(1)
def length(p):
 with wave.open(str(p),'rb') as w:return w.getnframes()/w.getframerate()
def save(p,a):
 with wave.open(str(p),'wb') as w:
  w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes(np.int16(np.clip(a,-1,1)*32767).tobytes())
def mix_at(dst,t,s,gain=1):
 i=max(0,int(t*SR));m=min(len(s),len(dst)-i)
 if m>0:dst[i:i+m]+=s[:m]*gain
def effect(kind,dur):
 n=int(dur*SR);t=np.arange(n)/SR;x=RNG.normal(0,1,n)
 if kind=='metal':
  y=(.33*np.sin(2*np.pi*610*t)+.18*np.sin(2*np.pi*1120*t)+.15*np.sin(2*np.pi*2390*t)+.2*x)*np.exp(-t*17)
 elif kind=='snap':y=(.62*x+.28*np.sin(2*np.pi*154*t))*np.exp(-t*42)
 elif kind=='heavy':y=(.65*np.sin(2*np.pi*65*t)+.26*np.sin(2*np.pi*116*t)+.22*x)*np.exp(-t*11)
 elif kind=='fabric':y=(.37*x+.11*np.sin(2*np.pi*95*t))*np.sin(np.pi*np.minimum(1,t/dur))**2
 elif kind=='step':y=(.24*x+.44*np.sin(2*np.pi*79*t))*np.exp(-t*21)
 elif kind=='cart':y=(.13*x+.16*np.sin(2*np.pi*122*t)+.10*np.sin(2*np.pi*185*t))*np.sin(np.pi*np.minimum(1,t/dur))**2
 elif kind=='wind':
  low=np.convolve(x,np.ones(70)/70,mode='same');y=(.8*low+.05*x)*np.sin(np.pi*np.minimum(1,t/dur))**2
 elif kind=='water':
  y=(.11*x+.09*np.sin(2*np.pi*(270*t+20*np.sin(2*np.pi*.6*t))))*np.sin(np.pi*np.minimum(1,t/dur))**2
 elif kind=='crackle':
  y=(.09*x+.35*x*(np.abs(x)>2.35))*np.sin(np.pi*np.minimum(1,t/dur))**2
 elif kind=='engine':
  y=(.17*np.sin(2*np.pi*(70*t+4*t*t))+.12*np.sin(2*np.pi*142*t)+.04*x)*np.sin(np.pi*np.minimum(1,t/dur))**2
 elif kind=='beep':y=.3*np.sin(2*np.pi*900*t)*np.sin(np.pi*np.minimum(1,t/dur))**2
 else:y=.15*x*np.sin(np.pi*np.minimum(1,t/dur))**2
 return y.astype(np.float32)
def stamp(t):
 z=round(t*100);h,z=divmod(z,360000);m,z=divmod(z,6000);s,c=divmod(z,100);return f'{h}:{m:02}:{s:02}.{c:02}'
header="""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 0
ScaledBorderAndShadow: yes
[V4+ Styles]
Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding
Style: Cap,Noto Sans CJK KR,55,&H00FFFFFF,&H00FFFFFF,&H00151B21,&H90000000,-1,0,0,0,100,100,0,0,1,3.5,1.5,5,60,95,0,1
Style: Panel,Noto Sans CJK KR,20,&H001B232B,&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,0,0,7,0,0,0,1
Style: Time,Noto Serif CJK KR,68,&H0046E5FF,&H00FFFFFF,&H000C1922,&H80000000,-1,0,0,0,100,100,0,0,1,1.2,1,7,0,0,0,1
Style: Tag,Noto Sans CJK KR,31,&H00E7E9EB,&H00FFFFFF,&H00000000,&H00000000,-1,0,0,0,100,100,1,0,1,0,0,7,0,0,0,1
Style: Metric,Noto Sans CJK KR,38,&H00F7F7F3,&H00FFFFFF,&H00000000,&H00000000,-1,0,0,0,100,100,0,0,1,0,0,7,0,0,0,1
Style: Small,Noto Sans CJK KR,29,&H00D1DFE6,&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,0,0,0,0,0,7,0,0,0,1
[Events]
Format: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text
"""
# Correct Small style column count explicitly.
header=header.replace('100,100,0,0,1,0,0,0,0,0,7,0,0,0,1','100,100,0,0,1,0,0,7,0,0,0,1')
ev=[]
def dialogue(a,b,style,txt,layer=2):
 if b>a:ev.append(f'Dialogue: {layer},{stamp(a)},{stamp(b)},{style},,0,0,0,,{txt}')
def chunks(txt):
 words=txt.split();ls=[];ln=''
 for w in words:
  if ln and len(ln+' '+w)>20:ls.append(ln);ln=w
  else:ln=(ln+' '+w).strip()
 if ln:ls.append(ln)
 return [r'\N'.join(ls[i:i+2]) for i in range(0,len(ls),2)]
voice=np.zeros(int(D*SR),np.float32);fx=np.zeros_like(voice)
events=[
 [(0.3,'water',1.2,.20),(4.3,'engine',1.9,.12),(6.1,'step',.21,.10),(6.7,'step',.22,.10),(9.2,'wind',2.8,.14)],
 [(0.5,'wind',2.6,.14),(2.5,'step',.22,.1),(3.1,'step',.22,.1),(3.7,'water',1.2,.17),(5.6,'engine',1.25,.11)],
 [(0.3,'wind',2.6,.15),(3.1,'engine',1.3,.12),(6.4,'step',.24,.1),(7.0,'step',.24,.1),(7.9,'cart',.65,.12)],
 [(0.7,'engine',1.6,.13),(2.1,'step',.22,.1),(3.1,'step',.22,.1),(4.2,'water',1.6,.16),(7.2,'engine',1.5,.12),(9.4,'metal',.55,.18)],
 [(0.4,'wind',2.6,.17),(1.1,'crackle',4.2,.16),(5.0,'engine',2.1,.16),(6.0,'step',.25,.12),(6.65,'step',.25,.12),(9.5,'wind',2.8,.18)],
 [(0.1,'engine',3.3,.17),(3.8,'engine',2.6,.13),(5.1,'step',.24,.12),(5.8,'step',.24,.11),(7.7,'water',2.0,.12)],
 [(0.4,'engine',2.0,.12),(3.1,'step',.22,.1),(3.7,'step',.22,.1),(6.0,'water',1.4,.16),(8.3,'engine',1.2,.1)],
 [(2.2,'water',2.7,.07),(6.1,'water',2.2,.065),(8.0,'fabric',.7,.045)]
]
start=0;timing=[]
for i,row in enumerate(SC):
 dur=row['dur'];src=work/'voice'/f'voice_{i:02d}.wav';assert src.exists(),src
 raw=length(src)
 speed=max(1.25,raw/max(1,dur-.35))
 # Avoid a bad cut: allow adaptation if the approved script takes longer than its nominal allocation.
 filt=[];v=speed
 while v>2:filt.append('atempo=2');v/=2
 filt.append(f'atempo={v:.5f}')
 dst=out/f'voice_fast_{i:02d}.wav'
 cmd(['ffmpeg','-hide_banner','-loglevel','error','-y','-i',str(src),'-af',','.join(filt),'-ar',str(SR),'-ac','1','-c:a','pcm_s16le',str(dst)])
 a=read_wav(dst);maxn=int((dur-.22)*SR);a=a[:maxn];a*=min(1.15,.82/max(.01,np.max(np.abs(a))))
 mix_at(voice,start+.12,a)
 n=int(dur*SR);t=np.arange(n)/SR
 # Quiet location ambience, no melody or BGM.
 base=RNG.normal(0,.012,n).astype(np.float32)
 a0=np.cumsum(base);a0=(a0-np.mean(a0))/max(1,np.std(a0))*.009
 hum=(.009*np.sin(2*np.pi*(47 if i in [2,3,6] else 55)*t)+.006*np.sin(2*np.pi*103*t))
 ambience=(a0+hum).astype(np.float32)
 env=np.minimum(1,np.minimum(t/.15,(dur-t)/.15));mix_at(fx,start,ambience*env,.7)
 for tt,kind,du,gain in events[i]:
  if tt<dur:mix_at(fx,start+tt,effect(kind,du),gain)
 end=start+dur
 dialogue(start,end,'Panel',r'{\pos(48,248)\an7\p1\c&H24180F&\alpha&H22&}m 0 0 l 535 0 535 244 0 244 0 0{\p0}',0)
 dialogue(start,end,'Panel',r'{\pos(48,248)\an7\p1\c&H46E5FF&\alpha&H00&}m 0 0 l 6 0 6 244 0 244 0 0{\p0}',1)
 dialogue(start,end,'Tag',r'{\pos(74,263)}WHAT IF  ·  가상 시나리오')
 dialogue(start,end,'Time',r'{\pos(74,308)}'+row['time'])
 dialogue(start,end,'Metric',r'{\pos(78,391)}'+row['metric'])
 dialogue(start,end,'Small',r'{\pos(79,449)}가상 시나리오 · 강수량 0 mm')
 # Weighted caption phrases follow the original recorded duration and approved words only.
 allc=[c for line in row['lines'] for c in chunks(line)]
 weights=[max(7,len(c.replace(r'\N',''))) for c in allc];total=sum(weights)
 curr=start+.12;endvoice=min(end-.12,start+.12+len(a)/SR)
 for j,(c,w) in enumerate(zip(allc,weights)):
  nxt=endvoice if j==len(allc)-1 else curr+(endvoice-start-.12)*w/total
  dialogue(curr,nxt,'Cap',r'{\pos(540,1040)}'+c,4);curr=nxt
 timing.append({'stage':i,'original_seconds':round(raw,3),'speed':round(speed,3),'voice_seconds':round(len(a)/SR,3),'stage_seconds':dur})
 start=end
mix=np.clip(voice+fx,-.98,.98)
save(out/'voice.wav',voice);save(out/'foley.wav',fx);save(out/'mix.wav',mix)
(out/'drought.ass').write_text(header+'\n'.join(ev)+'\n',encoding='utf-8');(out/'timing.json').write_text(json.dumps(timing,ensure_ascii=False,indent=2),encoding='utf-8')
clips=sorted((work/'clips').glob('scene_*.mp4'));assert len(clips)==19,clips
# Absolute paths in concat file.
(out/'clips.txt').write_text(''.join("file '"+str(p.resolve()).replace("'","'\\''")+"'\n" for p in clips))
final=out/'whatif_drought_10_years_90s.mp4'
vf=f"eq=contrast=1.06:brightness=-0.025:saturation=1.16,colorbalance=bs=.018:gs=.010:rh=.016,ass={str((out/'drought.ass').resolve())}"
cmd(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',str(out/'clips.txt'),'-i',str(out/'mix.wav'),'-map','0:v','-map','1:a','-vf',vf,'-c:v','libx264','-preset','fast','-crf','18','-pix_fmt','yuv420p','-c:a','aac','-b:a','160k','-ar',str(SR),'-movflags','+faststart','-t','90',str(final)])
meta=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_entries','stream=codec_name,width,height,r_frame_rate,nb_frames,duration:format=duration','-of','json',str(final)]))
assert meta['streams'][0]['width']==1080 and meta['streams'][0]['height']==1920 and meta['streams'][0]['nb_frames']=='2160'
assert abs(float(meta['format']['duration'])-90)<.055
(out/'validation.json').write_text(json.dumps(meta,indent=2),encoding='utf8')
cmd(['ffmpeg','-v','error','-y','-i',str(final),'-vf','fps=1/7.5,scale=216:384,tile=6x2','-frames:v','1',str(out/'review.jpg')])
# Curiosity-led cover from the original rendered arena, without timeline overlays.
coverass=out/'cover.ass'
coverass.write_text("""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
ScaledBorderAndShadow: yes
[V4+ Styles]
Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding
Style: Cover,Noto Sans CJK KR,100,&H00FFFFFF,&H00FFFFFF,&H0011161B,&H90000000,-1,0,0,0,100,100,0,0,1,6,3,8,50,50,0,1
Style: Tag,Noto Sans CJK KR,40,&H0046E5FF,&H00FFFFFF,&H0011161B,&H90000000,-1,0,0,0,100,100,4,0,1,3,1,8,50,50,0,1
[Events]
Format: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text
Dialogue: 0,0:00:00.00,0:00:03.00,Tag,,0,0,0,,{\\pos(540,260)}W H A T   I F
Dialogue: 1,0:00:00.00,0:00:03.00,Cover,,0,0,0,,{\\pos(540,355)}10년 동안\\N{\\c&H46E5FF&}비가 안 온다면?
""",encoding='utf8')
raw=out/'cover_raw.png'
cmd(['ffmpeg','-v','error','-y','-ss','1.3','-i',str(work/'clips'/'scene_02_00.mp4'),'-frames:v','1',str(raw)])
cmd(['ffmpeg','-v','error','-y','-loop','1','-i',str(raw),'-vf',f"eq=contrast=1.10:brightness=-0.045:saturation=1.18,vignette=PI/7,ass={str(coverass.resolve())}",'-q:v','2','-frames:v','1',str(out/'whatif_drought_10_years_cover.jpg')])
print(json.dumps(timing,ensure_ascii=False))
