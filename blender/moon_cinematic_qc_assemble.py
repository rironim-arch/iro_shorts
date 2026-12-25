from pathlib import Path
import subprocess
p=Path('clips')
out=Path('final');out.mkdir(exist_ok=True)
def run(*a):subprocess.run(a,check=True)
assert len(list(p.glob('scene_*.mp4')))==3
with open('playlist.txt','w') as f:
 for x in sorted(p.glob('scene_*.mp4')):f.write("file '"+str(x.resolve())+"'\n")
run('ffmpeg','-v','error','-y','-f','concat','-safe','0','-i','playlist.txt','-c','copy','silent.mp4')
# Real animation proof only, not full production. Accurate fictional endpoint values.
header="""[Script Info]
ScriptType: v4.00+
PlayResX: 720
PlayResY: 1280
ScaledBorderAndShadow: yes
[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Time,NanumMyeongjo,30,&H00FFFFFF,&H000000FF,&H70000000,&H90000000,0,0,0,0,100,100,0,0,1,1,2,7,43,40,180,1
Style: Small,NanumMyeongjo,18,&H00FFFFFF,&H000000FF,&H70000000,&H90000000,0,0,0,0,100,100,0,0,1,1,1,7,43,40,180,1
[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
def tm(n):
 x=round(n*100/24);return f'0:00:{x//100:02d}.{x%100:02d}'
d=[70000,50000,30000,18000]
with open('timeline.ass','w') as f:
 f.write(header)
 for n in range(144):
  i=n//48;t=(n%48)/47;v=round(d[i]+(d[i+1]-d[i])*t)
  hours=round(24*(6+i+t));day=hours//24;hh=hours%24
  f.write(f'Dialogue: 0,{tm(n)},{tm(n+1)},Time,,0,0,0,,가상 {day}일차 {hh:02d}시\\N{v:,} km\n')
 f.write(f'Dialogue: 1,{tm(0)},{tm(144)},Small,,0,0,0,,{{\\pos(43,260)}}지구–달 중심 간 거리 · 가상 연출 검토\n')
run('ffmpeg','-v','error','-y','-i','silent.mp4','-vf','ass=timeline.ass','-an','-c:v','libx264','-preset','fast','-crf','18','-pix_fmt','yuv420p','-movflags','+faststart',str(out/'moon_cinematic_motion_QC.mp4'))
run('ffprobe','-v','error','-show_entries','format=duration:stream=width,height,r_frame_rate,nb_frames','-of','json',str(out/'moon_cinematic_motion_QC.mp4'))
run('ffmpeg','-v','error','-y','-i',str(out/'moon_cinematic_motion_QC.mp4'),'-vf','fps=1,scale=240:426,tile=3x2','-frames:v','1',str(out/'motion_contact.jpg'))
