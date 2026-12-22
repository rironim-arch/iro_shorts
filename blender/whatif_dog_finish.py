import os, math, random, wave, array, pathlib
idx=int(os.environ['IRO_SCENE'])
fps=30
durations=[8,8,8,9,9,9,10,9,9,5,6]
targets=[0,600,21600,86400,259200,604800,2592000,7776000,15552000,31536000,94608000]
duration=durations[idx]
os.makedirs('out',exist_ok=True)
header='''[Script Info]
ScriptType: v4.00+
PlayResX: 540
PlayResY: 960
ScaledBorderAndShadow: yes
[V4+ Styles]
Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding
Style: Clock,NanumMyeongjo,32,&H00FFFFFF,&H00FFFFFF,&H00151515,&H70000000,0,0,0,0,100,100,0,0,1,1.3,1,7,30,25,62,1
Style: Label,NanumMyeongjo,17,&H00FFFFFF,&H00FFFFFF,&H00151515,&H70000000,0,0,0,0,100,100,0,0,1,1,1,7,30,20,34,1
Style: Caption,NanumMyeongjo,27,&H00FFFFFF,&H00FFFFFF,&H00151515,&H70000000,-1,0,0,0,100,100,0,0,1,1.6,1,5,28,28,0,1
Style: Small,NanumMyeongjo,13,&H00FFFFFF,&H00FFFFFF,&H00151515,&H70000000,0,0,0,0,100,100,0,0,1,1,1,9,20,30,35,1
[Events]
Format: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text
'''
def ts(t):
    n=round(t*100)
    return f'{n//360000}:{n//6000%60:02}:{n//100%60:02}.{n%100:02}'
lines=[header]
def event(a,b,style,txt,layer=0):
    if b>a:lines.append(f'Dialogue: {layer},{ts(a)},{ts(b)},{style},,0,0,0,,{txt}\n')
bs=chr(92)
center='{'+bs+'pos(270,445)}'
yellow='{'+bs+'c&H0067DAFF&}'
white='{'+bs+'c&H00FFFFFF&}'
nl=bs+'N'
texts=[
    [('만약 반려견을', '깊은 산속에 유기한다면?'),('자동차가', '산길 너머로 사라집니다.')],
    [('멀어지는 자동차를', '필사적으로 따라갑니다.'),('그리고 다시', '멈춰 서서 기다립니다.')],
    [('자동차 소리가 들릴 때마다', '고개를 들어봅니다.'),('하지만 아무도', '녀석을 데리러 오지 않습니다.')],
    [('낯선 산속에서', '혼자 밤을 보냅니다.'),('작은 소리에도', '잠에서 깨어납니다.')],
    [('배고픔과 갈증에', '먹을 것을 찾아 헤맵니다.'),('웅덩이에 고인 물로', '목을 축입니다.')],
    [('버려진 음식물 찌꺼기로', '허기를 달랩니다.'),('차가 지나가면', '또다시 고개를 듭니다.')],
    [('부드러웠던 털이', '진흙과 나뭇가지에 엉킵니다.'),('몸은 야위고', '걸음은 점점 힘겨워집니다.')],
    [('산 아래까지 내려와', '버려진 음식을 찾아다닙니다.'),('아파도 돌봐줄 사람이', '곁에 없습니다.')],
    [('첫 번째 겨울이 찾아옵니다.', '몸을 웅크려 추위를 견딥니다.'),('따뜻한 집도', '가족의 손길도 없습니다.')],
    [('아직 살아남았다면', '사람을 경계할지도 모릅니다.')],
    [('녀석이 살아 있는지조차', '알 수 없습니다.')]
]
end_clock=2.6 if idx==10 else duration
event(0,end_clock,'Label','유기된 후')
if idx==0:event(0,4,'Small','가상 생존 시뮬레이션')
for i in range(round(end_clock*fps)):
    t=i/fps
    if idx==0:e=int(t)
    else:
        prev=targets[idx-1]+max(0,durations[idx-1]-(1.3 if idx>1 else 0))
        if t<1.3:
            e=int(prev+(targets[idx]-prev)*t/1.3)
        else:e=int(targets[idx]+t-1.3)
    d,h=e//86400,e//3600%24
    clock=f'{d:,}일 {h:02}:{e//60%60:02}:{e%60:02}' if d else f'{e//3600}:{e//60%60:02}:{e%60:02}'
    event(t,(i+1)/fps,'Clock',clock)
if idx==10:
    a,b=texts[idx][0]
    event(0,2.6,'Caption',center+a+nl+b,1)
    event(2.6,6,'Caption',center+'제발, 반려견을'+nl+yellow+'유기하지 마세요.'+white+nl+'반려견은 여러분의 가족입니다.',2)
else:
    chunks=texts[idx]
    for j,(a,b) in enumerate(chunks):
        start=j*duration/len(chunks)
        end=(j+1)*duration/len(chunks)
        event(start+.15,end-.10,'Caption',center+a+nl+yellow+b+white,1)
pathlib.Path('out/timeline.ass').write_text(''.join(lines),encoding='utf-8')
# Original synthesized environmental Foley, not music, no voice.
random.seed(200+idx)
rate=44100
data=array.array('h')
wind=0;rain=0;phase=0;breath=0
for i in range(rate*duration):
    t=i/rate;u=t/duration
    raw=random.uniform(-1,1)
    wind=.9985*wind+.0015*raw
    rain=.45*rain+.55*raw
    ambient=wind*(.55 if idx==8 else .25)
    motor=0
    active=idx in [0,1] or (idx==2 and 2<t<4) or (idx==5 and t>6)
    if active:
        vol=.16*math.exp(-max(0,t-1)*.65) if idx in [0,1] else .045*math.sin(math.pi*min(1,max(0,(t-(2 if idx==2 else 6))/2)))**2
        phase+=2*math.pi*(42+min(t,5)*7)/rate
        motor=vol*(math.sin(phase)+.3*math.sin(2*phase)+.11*math.sin(3*phase))
    step=0
    if idx in [0,1,4,5,6,7,9] and t<duration*.56:
        p=(t*(4 if idx<2 else 2.1))%1
        step=.047*math.exp(-p*24)*raw
    drops=rain*.024 if idx in [4,6] else 0
    if idx==4 and t>duration*.45:
        drops+=.032*raw*math.exp(-((t*4)%1)*30)
    rustle=.028*rain*(.5+.5*math.sin(t*18)) if idx in [5,7] and t>2.5 else 0
    breath=.018*raw*(.5+.5*math.sin(t*5))**5 if idx in [6,8,9] else 0
    # Smooth shot boundaries and full silence under final message.
    fade=min(1,t/.25,(duration-t)/.30)
    if idx==10:fade*=max(0,min(1,(2.8-t)/.7))
    v=(ambient+motor+step+drops+rustle+breath)*max(0,fade)
    data.append(int(max(-1,min(1,v))*32767))
with wave.open('out/ambience.wav','wb') as w:
    w.setnchannels(1);w.setsampwidth(2);w.setframerate(rate);w.writeframes(data.tobytes())
