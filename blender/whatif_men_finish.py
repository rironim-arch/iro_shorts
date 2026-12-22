import os, math, random, wave, array, pathlib
from math import sin
idx=int(os.environ['IRO_SCENE'])
fps=30
D=[8,9,10,10,10,11,10,10,11,11,10,10]
T=[0,10,3600,86400,604800,2592000,15552000,31536000,157680000,315360000,946080000,3153600000]
duration=D[idx];os.makedirs('out',exist_ok=True)
header='''[Script Info]
ScriptType: v4.00+
PlayResX: 540
PlayResY: 960
ScaledBorderAndShadow: yes
[V4+ Styles]
Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding
Style: Clock,NanumMyeongjo,35,&H00FFFFFF,&H00FFFFFF,&H00202020,&H50000000,0,0,0,0,100,100,0,0,1,1.15,1,7,29,24,128,1
Style: Label,NanumMyeongjo,18,&H00FFFFFF,&H00FFFFFF,&H00202020,&H50000000,0,0,0,0,100,100,0,0,1,1,1,7,29,24,100,1
Style: Metric,NanumMyeongjo,20,&H0067DAFF,&H0067DAFF,&H00202020,&H50000000,0,0,0,0,100,100,0,0,1,1,1,7,29,24,180,1
Style: Caption,NanumMyeongjo,30,&H00FFFFFF,&H00FFFFFF,&H00202020,&H50000000,-1,0,0,0,100,100,0,0,1,1.6,1.1,5,30,30,0,1
Style: Small,NanumMyeongjo,14,&H00FFFFFF,&H00FFFFFF,&H00202020,&H50000000,0,0,0,0,100,100,0,0,1,1,1,9,20,26,100,1
[Events]
Format: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text
'''
def ts(t):
    n=round(t*100)
    return f'{n//360000}:{n//6000%60:02}:{n//100%60:02}.{n%100:02}'
lines=[header]
def event(a,b,style,txt,layer=0):
    if b>a:lines.append(f'Dialogue: {layer},{ts(a)},{ts(b)},{style},,0,0,0,,{txt}\n')
bs=chr(92);center='{'+bs+'pos(270,448)}';yellow='{'+bs+'c&H0067DAFF&}';white='{'+bs+'c&H00FFFFFF&}';nl=bs+'N'
captions=[
 [('만약 지구상의 남자가','모두 사라진다면?'),('이후 남아도 태어날 수 없는','가상의 세계입니다.')],
 [('약 40억 명이 사라집니다.','운전자 없는 차들이 충돌합니다.'),('일부 비행기도','조종사를 잃습니다.')],
 [('아이들은 아빠를 찾고','어머니는 아들에게 전화합니다.'),('하지만 전화기 너머엔','아무런 응답도 없습니다.')],
 [('건설 현장과 항만, 물류센터에','커다란 인력 공백이 생깁니다.'),('일부 시설은 멈추고','수많은 집과 차가 주인을 잃습니다.')],
 [('여성들이 빈자리를 채우고','필수 시설을 다시 가동합니다.'),('새로운 인력 배치와 자동화로','사회는 적응하기 시작합니다.')],
 [('빈집은 늘어나지만','일부 생필품은 부족해집니다.'),('그런데 세계가 주목하는','새로운 자원이 등장합니다.'),('바로 냉동 보관된','정자입니다.')],
 [('정자은행의 한정된 재고에','수요가 집중될 수 있습니다.'),('가격이 치솟고','암시장이 생길지도 모릅니다.')],
 [('기존 임신과 냉동 정자로','아이들은 여전히 태어납니다.'),('하지만 남아가 없는 세계.','새로운 생식 방법이 필요합니다.')],
 [('여성의 체세포에서 정자를','만들려는 연구가 빨라집니다.'),('만약 안전한 상용화에 성공한다면','초기 비용은 수억 원일 수도 있습니다.')],
 [('돈이 있는 사람은 아이를 갖고','없는 사람은 순서를 기다립니다.'),('생식 기술을 독점하는 기업에','막대한 영향력이 생길 수 있습니다.')],
 [('기술을 대중화한 나라와','그렇지 못한 나라의 격차가 커집니다.'),('일부 학교에는','아이들의 웃음소리가 사라집니다.')],
 [('기술에 성공하면 새로운 미래.','실패하면 마지막 세대일지도 모릅니다.'),('생명의 탄생마저','돈으로 결정된다면?'),('당신은 그런 세상을','받아들일 수 있습니까?')]
]
# Time convention: one simulation year = 365 days; time never reverses.
endclock=duration if idx<11 else 6.5
event(0,endclock,'Label','사라진 후')
event(0,duration,'Small','가상 시뮬레이션')
for i in range(round(endclock*fps)):
    t=i/fps
    if idx==0:e=max(0,int(t-4.15))
    else:
        prev=T[idx-1]+max(0,D[idx-1]-(4.15 if idx==1 else 1.3))
        e=int(prev+(T[idx]-prev)*min(1,t/1.3)) if t<1.3 else int(T[idx]+t-1.3)
    days=e//86400;years,ds=divmod(days,365)
    h=e//3600%24;m=e//60%60;sec=e%60
    clock=(f'{years}년 {ds}일 {h:02}:{m:02}:{sec:02}' if years else f'{days}일 {h:02}:{m:02}:{sec:02}' if days else f'{e//3600}:{m:02}:{sec:02}')
    event(t,(i+1)/fps,'Clock',clock)
    metric=''
    if idx==0 and t>=4.15:metric=f'인구 감소 약 {min(40,(t-4.15)*40/.5):.0f}억 명'
    if idx==6 and t>1:
        # Fictional illustrative price index, not actual market pricing.
        metric=f'정자 가격 지수(가상) {100+int(900*min(1,(t-1)/8)):,}'
    if idx==8 and t>4:
        metric=f'가상 초기 시술비 {min(200,50+int((t-4)*150/6)):,}백만원'
    if metric:event(t,(i+1)/fps,'Metric',metric)
chunks=captions[idx]
for j,(a,b) in enumerate(chunks):
    start=j*duration/len(chunks);end=(j+1)*duration/len(chunks)
    event(start+.12,end-.06,'Caption',center+a+nl+yellow+b+white,1)
pathlib.Path('out/timeline.ass').write_text(''.join(lines),encoding='utf-8')
# Cover from scene zero before disappearance. Title only, no ending.
if idx==0:
    cover=[header]
    cover.append('Dialogue: 1,0:00:00.00,0:00:02.00,Caption,,0,0,0,,'+center+'만약 지구상에서'+nl+yellow+'남자가'+white+nl+'모두 사라진다면?'+'\n')
    pathlib.Path('out/cover.ass').write_text(''.join(cover),encoding='utf-8')
# Free synthetic environmental Foley. No music or narration.
random.seed(501+idx)
rate=44100;data=array.array('h');wind=0;hum=0;phase=0
for i in range(rate*duration):
    t=i/rate;raw=random.uniform(-1,1)
    wind=.995*wind+.005*raw;hum=.985*hum+.015*raw
    v=wind*(.22 if idx in [0,1,5,11] else .085)
    if idx in [0,1,5]:
        phase+=2*math.pi*(48+5*t)/rate
        v+=(.038 if idx==5 else .082*math.exp(-max(0,t-4)*.5))*(sin(phase)+.23*sin(2*phase))
    if idx==0:
        z=t-4.15
        if 0<z<.35:v+=.12*math.sin(2*math.pi*74*z)*math.exp(-z*12)
    if idx==1:
        for at in [1.3,2.6]:
            z=t-at
            if 0<z<.25:v+=.15*raw*math.exp(-z*20)
    if idx==2:
        if t<4 and (t%2)<.45:v+=.043*math.sin(2*math.pi*425*t)
    if idx in [3,4]:
        v+=hum*.11
        if idx==4:v+=.037*math.sin(2*math.pi*87*t)+.03*raw*math.exp(-((t*1.2)%1)*16)
    if idx in [6,8,9]:
        v+=.024*math.sin(2*math.pi*61*t)
        if (t%3)<.045:v+=.028*math.sin(2*math.pi*850*t)
    if idx==7:v+=.012*math.sin(2*math.pi*50*t)
    if idx in [0,1,4,5,9,10,11]:
        v+=.025*raw*math.exp(-((t*2.1)%1)*23)
    fade=min(1,t/.2,(duration-t)/.35)
    if idx==11:fade*=max(0,min(1,(6.5-t)/1.6))
    data.append(int(max(-1,min(1,v*fade))*32767))
with wave.open('out/ambience.wav','wb') as w:
    w.setnchannels(1);w.setsampwidth(2);w.setframerate(rate);w.writeframes(data.tobytes())
