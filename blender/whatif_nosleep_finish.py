import os, pathlib, wave, json, subprocess, sys
D=[6,5,8,12,12,13,6,8,11,11,14,14]
titles=['가상 시나리오','첫날 · 새벽 3시','첫날','일주일 후','한 달 후','6개월 후','1년 후','1년 후','3년 후','5년 후','10년 후','당신의 선택']
sub=['인간이 잠을 자지 않아도 된다면?','새벽 3시,\\N전혀 졸리지 않습니다','인생에 없던\\N8시간이 생겼습니다','밤에도 열리는 도시,\\N24시간 영업이 일상이 됩니다','침대는 사라지고\\N침실은 새로운 공간으로','잠잘 권리 대신\\N쉴 권리가 필요해집니다','낮에는 회사원,\\N밤에는 배달기사','새벽까지 이어지는\\N공부 경쟁','전력 소비와 빛 공해가\\N새로운 문제가 됩니다','누군가는 여행을,\\N누군가는 더 많은 노동을','하루 8시간 × 10년\\N29,200시간','또 다른 8시간을\\N어디에 쓰시겠습니까?']
def ts(x):
    h=int(x//3600);m=int(x//60)%60;s=int(x)%60;c=round((x-int(x))*100)
    return f'{h}:{m:02d}:{s:02d}.{c:02d}'
header="""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2
ScaledBorderAndShadow: yes
[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Time,NanumMyeongjo,54,&H00FFFFFF,&H00FFFFFF,&H70202525,&H00000000,-1,0,0,0,100,100,0,0,1,1.5,2,7,65,65,248,1
Style: Caption,NanumGothic,57,&H00FFFFFF,&H00FFFFFF,&H80202729,&H00000000,-1,0,0,0,100,100,0,0,1,2.5,3,5,82,82,0,1
Style: Cover,NanumGothic,90,&H00FFFFFF,&H00FFFFFF,&H70202525,&H00000000,-1,0,0,0,100,100,0,0,1,3,4,5,70,70,0,1
[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
def dlg(st,et,sty,txt):return f'Dialogue: 0,{ts(st)},{ts(et)},{sty},,0,0,0,,{txt}\n'
if len(sys.argv)>1 and sys.argv[1]=='voice':
    original=pathlib.Path('voice/charon_original.wav');out=pathlib.Path('voice/trimmed.wav')
    cuts=[(6.90,7.245),(30.79,31.135),(81.0,81.345),(106.5,106.845)]
    with wave.open(str(original),'rb') as w:
        p=w.getparams();sr=w.getframerate();width=w.getsampwidth()*w.getnchannels();data=w.readframes(w.getnframes())
    # All cuts are centered inside silencedetect intervals measured on original source.
    indices=[(round(a*sr)*width,round(b*sr)*width) for a,b in cuts]
    parts=[];start=0
    for a,b in indices:parts.append(data[start:a]);start=b
    parts.append(data[start:])
    with wave.open(str(out),'wb') as w:w.setparams(p);w.writeframes(b''.join(parts))
    subprocess.run(['ffmpeg','-v','error','-y','-i',str(out),'-af','atempo=1.15','-c:a','pcm_s16le','voice/charon_115.wav'],check=True)
    exit(0)
idx=int(os.environ['IRO_SCENE']);d=D[idx]
pathlib.Path('out').mkdir(exist_ok=True)
text=sub[idx]
# Emphasize only the core phrase, no box or timeline bar.
text=text.replace('8시간',r'{\c&H4AC9FF&}8시간{\c&HFFFFFF&}').replace('29,200시간',r'{\c&H4AC9FF&}29,200시간{\c&HFFFFFF&}')
body=header+dlg(0,d,'Time',titles[idx])+dlg(.3,d-.18,'Caption',r'{\pos(540,1080)}'+text)
pathlib.Path('out/timeline.ass').write_text(body,encoding='utf-8')
pathlib.Path('out/cover.ass').write_text(header+dlg(0,10,'Cover',r'{\pos(540,740)}인간이 잠을\N자지 않아도 된다면?'),encoding='utf-8')
