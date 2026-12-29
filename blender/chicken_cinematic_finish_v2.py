import os,json,math,wave,re,subprocess
from pathlib import Path
import numpy as np
from scipy import signal
from PIL import Image,ImageDraw,ImageFont
ROOT=Path(__file__).parent;D=[12,9,12,12,11,11,9,14];assert sum(D)==90
S=json.loads("[[\"첫날\",\"달걀 생산 중단\",[\"어느 날 아침, 전 세계의 닭이\",\"달걀 대신 살아 있는 병아리를 낳기 시작합니다.\",\"사람들은 신기해하며 영상을 찍지만,\",\"양계장 사장님들의 표정은 굳어집니다.\"]],[\"3일 후\",\"달걀 품귀\",[\"마트마다 달걀을 사재기하는 사람들이 몰려듭니다.\",\"냉장고에 남아 있는 달걀 한 판이\",\"귀중한 재산이 됩니다.\"]],[\"1개월 후\",\"식품 가격 상승\",[\"김밥집에서는 달걀 지단이 사라지고,\",\"음식점에서는 계란프라이가 비싼 추가 메뉴로 바뀝니다.\",\"빵과 케이크, 마요네즈 가격도 덩달아 오릅니다.\"]],[\"3개월 후\",\"양계장의 위기\",[\"기존에는 수탉 없이도 달걀을 생산했지만,\",\"이제는 교배하고 새끼가 성장할 때까지 기다려야 합니다.\",\"번식 속도가 느려진다면 치킨 가격마저 오릅니다.\"]],[\"1년 후\",\"대체 식재료\",[\"사람들은 달걀 대신 오리알과 메추리알을 찾습니다.\",\"오리와 메추리 농가에는 투자금이 몰리고,\",\"식품 기업들은 대체 식재료를 개발합니다.\"]],[\"3년 후\",\"인공 달걀\",[\"콩과 식물성 단백질로 만든 인공 달걀이 마트에 등장합니다.\",\"식품 기업들은 진짜 달걀의 맛과 식감을 재현하기 위해\",\"치열한 경쟁을 벌입니다.\"]],[\"5년 후\",\"양계산업 재편\",[\"닭은 더 이상 달걀을 생산하는 가축이 아닙니다.\",\"고기 생산을 중심으로 양계산업 전체가 재편됩니다.\"]],[\"10년 후\",\"달라진 식탁\",[\"아이들은 닭이 달걀을 낳았다는 이야기를 신기해합니다.\",\"닭의 번식 방식 하나가 인류의 식탁을 송두리째 바꿨습니다.\",\"여러분이라면 달걀 없는 세상에서 어떤 음식이 가장 그리울까요?\"]]]");SR=48000
rng=np.random.default_rng(12029)
def wavread(p):
 with wave.open(str(p),'rb') as f:return np.frombuffer(f.readframes(f.getnframes()),np.int16).astype(np.float32)/32768.,f.getframerate()
def save(p,a):
 a=np.asarray(np.clip(a,-.985,.985)*32767,np.int16)
 with wave.open(str(p),'wb') as w:w.setnchannels(2 if a.ndim==2 else 1);w.setsampwidth(2);w.setframerate(SR);w.writeframes(a.tobytes())
def fnoise(n,lo,hi):
 x=rng.normal(0,1,n).astype(np.float32);z=signal.sosfilt(signal.butter(2,[lo,hi],btype='bandpass',fs=SR,output='sos'),x).astype(np.float32);return z/(np.std(z)+1e-7)
def ts(x):
 x=max(0,x);return f'{int(x//3600)}:{int(x//60)%60:02d}:{x%60:05.2f}'
def ev(a,b,style,txt,layer=0):
 if b<=a:return ''
 return f'Dialogue: {layer},{ts(a)},{ts(b)},{style},,0,0,0,,{txt}\n'
HEAD=r'''[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 0
ScaledBorderAndShadow: yes
[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,Noto Sans CJK KR,56,&H00FFFFFF,&H00FFFFFF,&H00171B21,&H8A000000,-1,0,0,0,100,100,0,0,1,3.3,1.6,5,60,80,0,1
Style: Panel,Noto Sans CJK KR,26,&H001B232B,&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,0,0,7,0,0,0,1
Style: Time,Noto Serif CJK KR,68,&H0046E5FF,&H00FFFFFF,&H000C1922,&H80000000,-1,0,0,0,100,100,0,0,1,1,1,7,0,0,0,1
Style: Tag,Noto Sans CJK KR,31,&H00E7E9EB,&H00FFFFFF,&H00000000,&H00000000,-1,0,0,0,100,100,1,0,1,0,0,7,0,0,0,1
Style: Metric,Noto Sans CJK KR,38,&H00F7F7F3,&H00FFFFFF,&H00000000,&H00000000,-1,0,0,0,100,100,0,0,1,0,0,7,0,0,0,1
Style: Small,Noto Sans CJK KR,29,&H00D1DFE6,&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,0,0,7,0,0,0,1
[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
'''
# Phrase timings in raw voice seconds, refined with speech recognition when available.
fallback=[
[[.23,3.1],[3.1,5.39],[6.04,8.44],[8.65,11.05]],
[[.21,3.24],[3.8,5.65],[5.65,7.22]],
[[.04,2.63],[2.9,6.68],[7.16,10.4]],
[[.05,2.75],[3.09,6.21],[7.10,10.28]],
[[.24,3.93],[4.62,7.08],[7.30,10.23]],
[[.26,4.24],[4.81,8.35],[8.57,10.0]],
[[.32,3.03],[3.48,6.57]],
[[.26,3.84],[4.54,8.78],[9.49,14.30]]
]
# align ASR word time against expected captions by character edit distance; never add unapproved text.
def normalize(s):return re.sub(r'[^가-힣a-zA-Z0-9]','',s)
def charmap(expect,heard):
 a=normalize(expect);b=normalize(heard);n,m=len(a),len(b)
 dp=np.zeros((n+1,m+1),np.int16);dp[:,0]=np.arange(n+1);dp[0,:]=np.arange(m+1)
 for i in range(1,n+1):
  for j in range(1,m+1):dp[i,j]=min(dp[i-1,j]+1,dp[i,j-1]+1,dp[i-1,j-1]+(a[i-1]!=b[j-1]))
 mapping={};i,j=n,m
 while i and j:
  if dp[i,j]==dp[i-1,j-1]+(a[i-1]!=b[j-1]):mapping[i-1]=j-1;i-=1;j-=1
  elif dp[i,j]==dp[i-1,j]+1:i-=1
  else:j-=1
 return mapping,dp[n,m]/max(1,n)
def split_caption(s):
 # wrap on Korean word boundaries rather than arbitrary character; two lines max. Use pixel measured by CJK font.
 f=ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc',56,index=1)
 words=s.split();full=' '.join(words)
 if f.getlength(full)<900:return full
 best=None
 for k in range(1,len(words)):
  a,b=' '.join(words[:k]),' '.join(words[k:]);wa,wb=f.getlength(a),f.getlength(b)
  sc=max(wa,wb)+abs(wa-wb)*.22
  if best is None or sc<best[0]:best=(sc,a,b)
 return best[1]+r'\N'+best[2] if best else full
def fx(n,i,d):
 z=np.arange(n)/SR;env=.0045*fnoise(n,55,300)+.0022*fnoise(n,340,1700)
 if i in (0,3,4):
  # airy farm and natural bird chirrups, distinct pitch and duration
  env+=.004*fnoise(n,200,1900)
  for st in np.arange(.45,d-.2,.66 if i==0 else 1.2):
   ln=min(int(.16*SR),n-int(st*SR));tt=np.arange(ln)/SR
   fr=(1300+rng.uniform(-200,300)) if i in (0,3) else 440+rng.uniform(-80,80)
   wave1=np.sin(2*pi*(fr*tt+1300*tt**2))*np.exp(-tt*17)*np.minimum(1,tt*110)
   env[int(st*SR):int(st*SR)+ln]+=(.014 if i!=4 else .011)*wave1
  for st in np.arange(1.35,d-1,.95):
   ln=int(.13*SR);tt=np.arange(ln)/SR;j=int(st*SR);env[j:j+ln]+=.008*fnoise(ln,125,1250)*np.exp(-tt*28)
 elif i in (1,2,7):
  env+=.0025*fnoise(n,400,2300)
  for st in np.arange(.6,d-.3,.62 if i==1 else 2.0):
   ln=int(.13*SR);tt=np.arange(ln)/SR;j=int(st*SR)
   sig=.013*fnoise(ln,70,1050)*np.exp(-tt*34)
   if i in (2,7):sig+=.008*np.sin(2*pi*1320*tt)*np.exp(-tt*45)
   env[j:j+ln]+=sig
 else:
  env+=.009*fnoise(n,65,290)+.003*fnoise(n,800,1900)
  for st in np.arange(.5,d-.4,.8):
   ln=int(.16*SR);tt=np.arange(ln)/SR;j=int(st*SR);env[j:j+ln]+=.009*fnoise(ln,400,2500)*np.exp(-tt*24)
 return env*np.minimum(1,z/.12)*np.minimum(1,(d-z)/.16)
pi=math.pi
audit=json.loads("[\n  {\n    \"file\": \"voice_00.wav\",\n    \"segments\": [\n      {\n        \"start\": 0.0,\n        \"end\": 5.2,\n        \"text\": \" 어느 날 아침, 전 세계의 닭이 달걀 대신 살아있는 병아리를 낚이 시작합니다.\",\n        \"words\": [\n          {\n            \"start\": 0.0,\n            \"end\": 0.38,\n            \"word\": \" 어느\"\n          },\n          {\n            \"start\": 0.38,\n            \"end\": 0.56,\n            \"word\": \" 날\"\n          },\n          {\n            \"start\": 0.56,\n            \"end\": 0.9,\n            \"word\": \" 아침,\"\n          },\n          {\n            \"start\": 1.3,\n            \"end\": 1.46,\n            \"word\": \" 전\"\n          },\n          {\n            \"start\": 1.46,\n            \"end\": 1.9,\n            \"word\": \" 세계의\"\n          },\n          {\n            \"start\": 1.9,\n            \"end\": 2.22,\n            \"word\": \" 닭이\"\n          },\n          {\n            \"start\": 2.22,\n            \"end\": 2.74,\n            \"word\": \" 달걀\"\n          },\n          {\n            \"start\": 2.74,\n            \"end\": 3.08,\n            \"word\": \" 대신\"\n          },\n          {\n            \"start\": 3.08,\n            \"end\": 3.76,\n            \"word\": \" 살아있는\"\n          },\n          {\n            \"start\": 3.76,\n            \"end\": 4.32,\n            \"word\": \" 병아리를\"\n          },\n          {\n            \"start\": 4.32,\n            \"end\": 4.72,\n            \"word\": \" 낚이\"\n          },\n          {\n            \"start\": 4.72,\n            \"end\": 5.2,\n            \"word\": \" 시작합니다.\"\n          }\n        ]\n      },\n      {\n        \"start\": 5.72,\n        \"end\": 10.82,\n        \"text\": \" 사람들은 신기하며 영상을 찍지만 양계장 사장님들의 표정은 굳어집니다.\",\n        \"words\": [\n          {\n            \"start\": 5.72,\n            \"end\": 6.54,\n            \"word\": \" 사람들은\"\n          },\n          {\n            \"start\": 6.54,\n            \"end\": 7.16,\n            \"word\": \" 신기하며\"\n          },\n          {\n            \"start\": 7.16,\n            \"end\": 7.5,\n            \"word\": \" 영상을\"\n          },\n          {\n            \"start\": 7.5,\n            \"end\": 8.14,\n            \"word\": \" 찍지만\"\n          },\n          {\n            \"start\": 8.14,\n            \"end\": 9.08,\n            \"word\": \" 양계장\"\n          },\n          {\n            \"start\": 9.08,\n            \"end\": 9.7,\n            \"word\": \" 사장님들의\"\n          },\n          {\n            \"start\": 9.7,\n            \"end\": 10.22,\n            \"word\": \" 표정은\"\n          },\n          {\n            \"start\": 10.22,\n            \"end\": 10.82,\n            \"word\": \" 굳어집니다.\"\n          }\n        ]\n      }\n    ]\n  },\n  {\n    \"file\": \"voice_01.wav\",\n    \"segments\": [\n      {\n        \"start\": 0.0,\n        \"end\": 3.18,\n        \"text\": \" 마트마다 달결을 사재기 하는 사람들이 몰려듭니다.\",\n        \"words\": [\n          {\n            \"start\": 0.0,\n            \"end\": 0.66,\n            \"word\": \" 마트마다\"\n          },\n          {\n            \"start\": 0.66,\n            \"end\": 1.42,\n            \"word\": \" 달결을\"\n          },\n          {\n            \"start\": 1.42,\n            \"end\": 1.84,\n            \"word\": \" 사재기\"\n          },\n          {\n            \"start\": 1.84,\n            \"end\": 2.02,\n            \"word\": \" 하는\"\n          },\n          {\n            \"start\": 2.02,\n            \"end\": 2.48,\n            \"word\": \" 사람들이\"\n          },\n          {\n            \"start\": 2.48,\n            \"end\": 3.18,\n            \"word\": \" 몰려듭니다.\"\n          }\n        ]\n      },\n      {\n        \"start\": 3.76,\n        \"end\": 6.92,\n        \"text\": \" 냉장고에 남아있는 달결 한 판이 귀중한 재산이 됩니다.\",\n        \"words\": [\n          {\n            \"start\": 3.76,\n            \"end\": 4.3,\n            \"word\": \" 냉장고에\"\n          },\n          {\n            \"start\": 4.3,\n            \"end\": 4.7,\n            \"word\": \" 남아있는\"\n          },\n          {\n            \"start\": 4.7,\n            \"end\": 5.16,\n            \"word\": \" 달결\"\n          },\n          {\n            \"start\": 5.16,\n            \"end\": 5.3,\n            \"word\": \" 한\"\n          },\n          {\n            \"start\": 5.3,\n            \"end\": 5.66,\n            \"word\": \" 판이\"\n          },\n          {\n            \"start\": 5.66,\n            \"end\": 6.36,\n            \"word\": \" 귀중한\"\n          },\n          {\n            \"start\": 6.36,\n            \"end\": 6.8,\n            \"word\": \" 재산이\"\n          },\n          {\n            \"start\": 6.8,\n            \"end\": 6.92,\n            \"word\": \" 됩니다.\"\n          }\n        ]\n      }\n    ]\n  },\n  {\n    \"file\": \"voice_02.wav\",\n    \"segments\": [\n      {\n        \"start\": 0.0,\n        \"end\": 2.44,\n        \"text\": \" 김밥집에서는 달걀지단이 사라지고,\",\n        \"words\": [\n          {\n            \"start\": 0.0,\n            \"end\": 0.94,\n            \"word\": \" 김밥집에서는\"\n          },\n          {\n            \"start\": 0.94,\n            \"end\": 2.04,\n            \"word\": \" 달걀지단이\"\n          },\n          {\n            \"start\": 2.04,\n            \"end\": 2.44,\n            \"word\": \" 사라지고,\"\n          }\n        ]\n      },\n      {\n        \"start\": 2.82,\n        \"end\": 6.4,\n        \"text\": \" 음식점에서는 계란프라이가 비싼 추가 메뉴로 바뀝니다.\",\n        \"words\": [\n          {\n            \"start\": 2.82,\n            \"end\": 3.7,\n            \"word\": \" 음식점에서는\"\n          },\n          {\n            \"start\": 3.7,\n            \"end\": 4.62,\n            \"word\": \" 계란프라이가\"\n          },\n          {\n            \"start\": 4.62,\n            \"end\": 5.22,\n            \"word\": \" 비싼\"\n          },\n          {\n            \"start\": 5.22,\n            \"end\": 5.42,\n            \"word\": \" 추가\"\n          },\n          {\n            \"start\": 5.42,\n            \"end\": 5.86,\n            \"word\": \" 메뉴로\"\n          },\n          {\n            \"start\": 5.86,\n            \"end\": 6.4,\n            \"word\": \" 바뀝니다.\"\n          }\n        ]\n      },\n      {\n        \"start\": 7.04,\n        \"end\": 10.18,\n        \"text\": \" 빵과 케이크, 마요네즈 가격도 덩달아 오릅니다.\",\n        \"words\": [\n          {\n            \"start\": 7.04,\n            \"end\": 7.54,\n            \"word\": \" 빵과\"\n          },\n          {\n            \"start\": 7.54,\n            \"end\": 8.16,\n            \"word\": \" 케이크,\"\n          },\n          {\n            \"start\": 8.42,\n            \"end\": 8.88,\n            \"word\": \" 마요네즈\"\n          },\n          {\n            \"start\": 8.88,\n            \"end\": 9.36,\n            \"word\": \" 가격도\"\n          },\n          {\n            \"start\": 9.36,\n            \"end\": 9.88,\n            \"word\": \" 덩달아\"\n          },\n          {\n            \"start\": 9.88,\n            \"end\": 10.18,\n            \"word\": \" 오릅니다.\"\n          }\n        ]\n      }\n    ]\n  },\n  {\n    \"file\": \"voice_03.wav\",\n    \"segments\": [\n      {\n        \"start\": 0.0,\n        \"end\": 2.66,\n        \"text\": \" 기존에는 수탁 없이도 달걀을 생산했지만\",\n        \"words\": [\n          {\n            \"start\": 0.0,\n            \"end\": 0.66,\n            \"word\": \" 기존에는\"\n          },\n          {\n            \"start\": 0.66,\n            \"end\": 1.08,\n            \"word\": \" 수탁\"\n          },\n          {\n            \"start\": 1.08,\n            \"end\": 1.52,\n            \"word\": \" 없이도\"\n          },\n          {\n            \"start\": 1.52,\n            \"end\": 2.02,\n            \"word\": \" 달걀을\"\n          },\n          {\n            \"start\": 2.02,\n            \"end\": 2.66,\n            \"word\": \" 생산했지만\"\n          }\n        ]\n      },\n      {\n        \"start\": 2.66,\n        \"end\": 6.42,\n        \"text\": \" 이제는 교배하고 새끼가 성장할 때까지 기다려야 합니다.\",\n        \"words\": [\n          {\n            \"start\": 2.66,\n            \"end\": 3.46,\n            \"word\": \" 이제는\"\n          },\n          {\n            \"start\": 3.46,\n            \"end\": 4.1,\n            \"word\": \" 교배하고\"\n          },\n          {\n            \"start\": 4.1,\n            \"end\": 4.6,\n            \"word\": \" 새끼가\"\n          },\n          {\n            \"start\": 4.6,\n            \"end\": 5.08,\n            \"word\": \" 성장할\"\n          },\n          {\n            \"start\": 5.08,\n            \"end\": 5.42,\n            \"word\": \" 때까지\"\n          },\n          {\n            \"start\": 5.42,\n            \"end\": 5.92,\n            \"word\": \" 기다려야\"\n          },\n          {\n            \"start\": 5.92,\n            \"end\": 6.42,\n            \"word\": \" 합니다.\"\n          }\n        ]\n      },\n      {\n        \"start\": 6.8,\n        \"end\": 10.0,\n        \"text\": \" 번식 속도가 느려진다면 치킨 가격마저 오릅니다.\",\n        \"words\": [\n          {\n            \"start\": 6.8,\n            \"end\": 7.38,\n            \"word\": \" 번식\"\n          },\n          {\n            \"start\": 7.38,\n            \"end\": 7.78,\n            \"word\": \" 속도가\"\n          },\n          {\n            \"start\": 7.78,\n            \"end\": 8.34,\n            \"word\": \" 느려진다면\"\n          },\n          {\n            \"start\": 8.34,\n            \"end\": 9.06,\n            \"word\": \" 치킨\"\n          },\n          {\n            \"start\": 9.06,\n            \"end\": 9.62,\n            \"word\": \" 가격마저\"\n          },\n          {\n            \"start\": 9.62,\n            \"end\": 10.0,\n            \"word\": \" 오릅니다.\"\n          }\n        ]\n      }\n    ]\n  },\n  {\n    \"file\": \"voice_04.wav\",\n    \"segments\": [\n      {\n        \"start\": 0.0,\n        \"end\": 3.78,\n        \"text\": \" 사람들은 달걀 대신 오리알과 매추리알을 찾습니다.\",\n        \"words\": [\n          {\n            \"start\": 0.0,\n            \"end\": 0.82,\n            \"word\": \" 사람들은\"\n          },\n          {\n            \"start\": 0.82,\n            \"end\": 1.48,\n            \"word\": \" 달걀\"\n          },\n          {\n            \"start\": 1.48,\n            \"end\": 1.82,\n            \"word\": \" 대신\"\n          },\n          {\n            \"start\": 1.82,\n            \"end\": 2.58,\n            \"word\": \" 오리알과\"\n          },\n          {\n            \"start\": 2.58,\n            \"end\": 3.34,\n            \"word\": \" 매추리알을\"\n          },\n          {\n            \"start\": 3.34,\n            \"end\": 3.78,\n            \"word\": \" 찾습니다.\"\n          }\n        ]\n      },\n      {\n        \"start\": 4.54,\n        \"end\": 9.96,\n        \"text\": \" 오리와 매추리 농가에는 투자금이 몰리고, 식품 기업들은 대체 식재료를 개발합니다.\",\n        \"words\": [\n          {\n            \"start\": 4.54,\n            \"end\": 4.98,\n            \"word\": \" 오리와\"\n          },\n          {\n            \"start\": 4.98,\n            \"end\": 5.42,\n            \"word\": \" 매추리\"\n          },\n          {\n            \"start\": 5.42,\n            \"end\": 5.88,\n            \"word\": \" 농가에는\"\n          },\n          {\n            \"start\": 5.88,\n            \"end\": 6.64,\n            \"word\": \" 투자금이\"\n          },\n          {\n            \"start\": 6.64,\n            \"end\": 7.14,\n            \"word\": \" 몰리고,\"\n          },\n          {\n            \"start\": 7.26,\n            \"end\": 7.86,\n            \"word\": \" 식품\"\n          },\n          {\n            \"start\": 7.86,\n            \"end\": 8.5,\n            \"word\": \" 기업들은\"\n          },\n          {\n            \"start\": 8.5,\n            \"end\": 8.9,\n            \"word\": \" 대체\"\n          },\n          {\n            \"start\": 8.9,\n            \"end\": 9.44,\n            \"word\": \" 식재료를\"\n          },\n          {\n            \"start\": 9.44,\n            \"end\": 9.96,\n            \"word\": \" 개발합니다.\"\n          }\n        ]\n      }\n    ]\n  },\n  {\n    \"file\": \"voice_05.wav\",\n    \"segments\": [\n      {\n        \"start\": 0.0,\n        \"end\": 4.1,\n        \"text\": \" 콩과 식물성 단백질로 만든 인공달걀이 마트에 등장합니다.\",\n        \"words\": [\n          {\n            \"start\": 0.0,\n            \"end\": 0.64,\n            \"word\": \" 콩과\"\n          },\n          {\n            \"start\": 0.64,\n            \"end\": 1.16,\n            \"word\": \" 식물성\"\n          },\n          {\n            \"start\": 1.16,\n            \"end\": 1.76,\n            \"word\": \" 단백질로\"\n          },\n          {\n            \"start\": 1.76,\n            \"end\": 1.98,\n            \"word\": \" 만든\"\n          },\n          {\n            \"start\": 1.98,\n            \"end\": 3.0,\n            \"word\": \" 인공달걀이\"\n          },\n          {\n            \"start\": 3.0,\n            \"end\": 3.56,\n            \"word\": \" 마트에\"\n          },\n          {\n            \"start\": 3.56,\n            \"end\": 4.1,\n            \"word\": \" 등장합니다.\"\n          }\n        ]\n      },\n      {\n        \"start\": 4.68,\n        \"end\": 9.76,\n        \"text\": \" 식품기업들은 진짜 달걀의 맛과 식감을 재현하기 위해 치열한 경쟁을 벌입니다.\",\n        \"words\": [\n          {\n            \"start\": 4.68,\n            \"end\": 5.7,\n            \"word\": \" 식품기업들은\"\n          },\n          {\n            \"start\": 5.7,\n            \"end\": 6.08,\n            \"word\": \" 진짜\"\n          },\n          {\n            \"start\": 6.08,\n            \"end\": 6.64,\n            \"word\": \" 달걀의\"\n          },\n          {\n            \"start\": 6.64,\n            \"end\": 7.06,\n            \"word\": \" 맛과\"\n          },\n          {\n            \"start\": 7.06,\n            \"end\": 7.48,\n            \"word\": \" 식감을\"\n          },\n          {\n            \"start\": 7.48,\n            \"end\": 8.0,\n            \"word\": \" 재현하기\"\n          },\n          {\n            \"start\": 8.0,\n            \"end\": 8.28,\n            \"word\": \" 위해\"\n          },\n          {\n            \"start\": 8.28,\n            \"end\": 8.96,\n            \"word\": \" 치열한\"\n          },\n          {\n            \"start\": 8.96,\n            \"end\": 9.44,\n            \"word\": \" 경쟁을\"\n          },\n          {\n            \"start\": 9.44,\n            \"end\": 9.76,\n            \"word\": \" 벌입니다.\"\n          }\n        ]\n      }\n    ]\n  },\n  {\n    \"file\": \"voice_06.wav\",\n    \"segments\": [\n      {\n        \"start\": 0.0,\n        \"end\": 6.48,\n        \"text\": \" 닭은 더 이상 달걀을 생산하는 가축이 아닙니다. 고기 생산을 중심으로 양계산업 전체가 재편됩니다.\",\n        \"words\": [\n          {\n            \"start\": 0.0,\n            \"end\": 0.64,\n            \"word\": \" 닭은\"\n          },\n          {\n            \"start\": 0.64,\n            \"end\": 0.84,\n            \"word\": \" 더\"\n          },\n          {\n            \"start\": 0.84,\n            \"end\": 1.1,\n            \"word\": \" 이상\"\n          },\n          {\n            \"start\": 1.1,\n            \"end\": 1.68,\n            \"word\": \" 달걀을\"\n          },\n          {\n            \"start\": 1.68,\n            \"end\": 2.14,\n            \"word\": \" 생산하는\"\n          },\n          {\n            \"start\": 2.14,\n            \"end\": 2.6,\n            \"word\": \" 가축이\"\n          },\n          {\n            \"start\": 2.6,\n            \"end\": 3.02,\n            \"word\": \" 아닙니다.\"\n          },\n          {\n            \"start\": 3.5,\n            \"end\": 3.74,\n            \"word\": \" 고기\"\n          },\n          {\n            \"start\": 3.74,\n            \"end\": 4.14,\n            \"word\": \" 생산을\"\n          },\n          {\n            \"start\": 4.14,\n            \"end\": 4.64,\n            \"word\": \" 중심으로\"\n          },\n          {\n            \"start\": 4.64,\n            \"end\": 5.42,\n            \"word\": \" 양계산업\"\n          },\n          {\n            \"start\": 5.42,\n            \"end\": 5.84,\n            \"word\": \" 전체가\"\n          },\n          {\n            \"start\": 5.84,\n            \"end\": 6.48,\n            \"word\": \" 재편됩니다.\"\n          }\n        ]\n      }\n    ]\n  },\n  {\n    \"file\": \"voice_07.wav\",\n    \"segments\": [\n      {\n        \"start\": 0.0,\n        \"end\": 3.72,\n        \"text\": \" 아이들은 닭이 달걀을 낳았다는 이야기를 신기합니다.\",\n        \"words\": [\n          {\n            \"start\": 0.0,\n            \"end\": 0.7,\n            \"word\": \" 아이들은\"\n          },\n          {\n            \"start\": 0.7,\n            \"end\": 1.44,\n            \"word\": \" 닭이\"\n          },\n          {\n            \"start\": 1.44,\n            \"end\": 2.02,\n            \"word\": \" 달걀을\"\n          },\n          {\n            \"start\": 2.02,\n            \"end\": 2.5,\n            \"word\": \" 낳았다는\"\n          },\n          {\n            \"start\": 2.5,\n            \"end\": 2.86,\n            \"word\": \" 이야기를\"\n          },\n          {\n            \"start\": 2.86,\n            \"end\": 3.72,\n            \"word\": \" 신기합니다.\"\n          }\n        ]\n      },\n      {\n        \"start\": 4.5,\n        \"end\": 8.68,\n        \"text\": \" 닭의 번식방식 하나가 인류의 식탁을 송두리째 바꿨습니다.\",\n        \"words\": [\n          {\n            \"start\": 4.5,\n            \"end\": 4.9,\n            \"word\": \" 닭의\"\n          },\n          {\n            \"start\": 4.9,\n            \"end\": 5.66,\n            \"word\": \" 번식방식\"\n          },\n          {\n            \"start\": 5.66,\n            \"end\": 6.36,\n            \"word\": \" 하나가\"\n          },\n          {\n            \"start\": 6.36,\n            \"end\": 6.94,\n            \"word\": \" 인류의\"\n          },\n          {\n            \"start\": 6.94,\n            \"end\": 7.44,\n            \"word\": \" 식탁을\"\n          },\n          {\n            \"start\": 7.44,\n            \"end\": 8.04,\n            \"word\": \" 송두리째\"\n          },\n          {\n            \"start\": 8.04,\n            \"end\": 8.68,\n            \"word\": \" 바꿨습니다.\"\n          }\n        ]\n      },\n      {\n        \"start\": 9.52,\n        \"end\": 14.04,\n        \"text\": \" 여러분이라면 달걀 없는 세상에서 어떤 음식이 가장 그리울까요?\",\n        \"words\": [\n          {\n            \"start\": 9.52,\n            \"end\": 10.24,\n            \"word\": \" 여러분이라면\"\n          },\n          {\n            \"start\": 10.24,\n            \"end\": 11.08,\n            \"word\": \" 달걀\"\n          },\n          {\n            \"start\": 11.08,\n            \"end\": 11.22,\n            \"word\": \" 없는\"\n          },\n          {\n            \"start\": 11.22,\n            \"end\": 11.92,\n            \"word\": \" 세상에서\"\n          },\n          {\n            \"start\": 11.92,\n            \"end\": 12.48,\n            \"word\": \" 어떤\"\n          },\n          {\n            \"start\": 12.48,\n            \"end\": 13.08,\n            \"word\": \" 음식이\"\n          },\n          {\n            \"start\": 13.08,\n            \"end\": 13.38,\n            \"word\": \" 가장\"\n          },\n          {\n            \"start\": 13.38,\n            \"end\": 14.04,\n            \"word\": \" 그리울까요?\"\n          }\n        ]\n      }\n    ]\n  }\n]")
events='';audioall=[];narrall=[];fxall=[];offset=0
for i,d in enumerate(D):
 stage,metric,lines=S[i];raw=ROOT/'voice'/f'voice_{i:02d}.wav';vo,sr=wavread(raw);rawlen=len(vo)/sr
 cuts=fallback[i];cut=rawlen
 if audit:
  words=[w for ss in audit[i]['segments'] for w in ss['words']]
  heard=''.join(w['word'] for w in words);expected=''.join(lines)
  mapping,err=charmap(expected,heard)
  times=[]
  for w in words:
   k=len(normalize(w['word']))
   for j in range(k):times.append((w['start']+(w['end']-w['start'])*j/max(1,k),w['start']+(w['end']-w['start'])*(j+1)/max(1,k)))
  corrected=[];cursor=0
  for l in lines:
   nchar=len(normalize(l));ix=[mapping[k] for k in range(cursor,cursor+nchar) if k in mapping]
   if ix:corrected.append([max(0,times[min(ix)][0]-.035),min(rawlen,times[max(ix)][1]+.08)])
   else:corrected.append(fallback[i][len(corrected)])
   cursor+=nchar
  if err<.33:
   cuts=corrected;cut=min(rawlen,cuts[-1][1]+.12)
  print('audit',i,round(float(err),3),heard,'trim',round(cut,2),flush=True)
 dst=ROOT/f'voice_fast_{i:02d}.wav'
 subprocess.run(['ffmpeg','-v','error','-y','-i',str(raw),'-af',f'atrim=end={cut},atempo=1.25,highpass=f=75,lowpass=f=11000,afade=t=out:st={max(0,cut/1.25-.055)}:d=0.055','-ar',str(SR),'-ac','1',str(dst)],check=True)
 voice,sr=wavread(dst);n=int(d*SR);a=np.zeros(n,np.float32);start=.45 if i==0 else .38
 gain=min(2.7,.75/(max(.001,np.max(np.abs(voice)))));voice*=gain
 ncopy=min(len(voice),n-int(start*SR));a[int(start*SR):int(start*SR)+ncopy]=voice[:ncopy]
 base=fx(n,i,d);narrall.append(a);fxall.append(base);audioall.append(np.stack([a+base*.92,a+base*1.08],axis=1))
 # The UI-safe timeline uses a dark panel rather than heavy outline. No fabricated economic numbers.
 events+=ev(offset,offset+d,'Panel',r'{\pos(48,248)\an7\p1\c&H24180F&\alpha&H22&}m 0 0 l 646 0 646 244 0 244 0 0{\p0}',0)
 events+=ev(offset,offset+d,'Panel',r'{\pos(48,248)\an7\p1\c&H46E5FF&\alpha&H00&}m 0 0 l 6 0 6 244 0 244 0 0{\p0}',1)
 events+=ev(offset,offset+d,'Tag',r'{\pos(74,263)}WHAT IF  ·  가상 시나리오',2)
 events+=ev(offset,offset+d,'Time',r'{\pos(74,308)}'+stage,2)
 events+=ev(offset,offset+d,'Metric',r'{\pos(78,391)}'+metric,2)
 if i==0:
  for k in range(21):
   aa=offset+.15+k*.06;bb=aa+.06
   events+=ev(aa,bb,'Small',r'{\pos(79,449)}가상 닭 달걀 생산량  '+str(100-k*5)+'%',3)
  events+=ev(offset+1.41,offset+d,'Small',r'{\pos(79,449)}가상 닭 달걀 생산량  0%',3)
 else:
  events+=ev(offset,offset+d,'Small',r'{\pos(79,449)}'+['','공급 부족 가능성','식생활 변화','번식 방식 변화','대체 수요 증가','기술 개발 경쟁','사육 구조 변화','가상 사회 변화'][i],3)
 # exact text; restrained off-white highlight
 for j,(line,(st,en)) in enumerate(zip(lines,cuts)):
  st=offset+start+st/1.25;en=min(offset+d,offset+start+en/1.25)
  if j+1<len(cuts):en=min(en,offset+start+cuts[j+1][0]/1.25)
  # Make the caption stay through natural pause. Final caps retain 0.3 sec extra.
  if j+1==len(cuts):en=min(offset+d,en+.35)
  txt=split_caption(line)
  events+=ev(st,en,'Cap',r'{\pos(520,1060)}'+txt,4)
 offset+=d
save(ROOT/'narration.wav',np.concatenate(narrall));save(ROOT/'foley.wav',np.concatenate(fxall));save(ROOT/'mix.wav',np.concatenate(audioall))
(ROOT/'chicken.ass').write_text(HEAD+events,encoding='utf-8')
print('AUDIO AND CAPTIONS DONE',sum(D),flush=True)
