#!/usr/bin/env python3
import os, re, subprocess, json, wave
from pathlib import Path
from google import genai
from google.genai import types
out=Path("cat_fish_kore_output");out.mkdir(exist_ok=True)
lines=["어느 재래시장에 매일 생선을 훔쳐 가는 고양이 한 마리가 있었습니다.","이상한 건 녀석이 생선을 그 자리에서 먹지 않고 어디론가 물고 간다는 것이었습니다.","참다못한 생선가게 주인은 어느 날 고양이의 뒤를 따라갔습니다.","고양이가 도착한 곳은 시장 뒤편의 낡은 주택이었습니다.","그 집에는 홀로 사는 할머니가 계셨습니다.","고양이는 대문 앞에 생선을 내려놓고 울기 시작했습니다.","아이고, 나비야. 오늘은 또 뭘 가져왔니?","할머니는 웃으며 고양이의 머리를 쓰다듬었습니다.","알고 보니 몇 년 전, 나비는 어미를 잃고 시장을 떠돌던 작은 길고양이였습니다.","할머니는 그런 나비를 위해 매일 대문 앞에 밥과 물을 놓아주었습니다.","비가 오는 날에는 작은 집을 만들어 주었고, 추운 겨울에는 낡은 이불도 깔아주었습니다.","그렇게 자란 나비는 어느 날부터 할머니에게 선물을 가져오기 시작했습니다.","어떤 날은 작은 쥐를, 어떤 날은 새를, 또 어떤 날은 시장에서 훔친 생선을 가져왔습니다.","이 녀석아, 할미는 이런 거 안 먹어. 너나 많이 먹어.","할머니는 그렇게 말하면서도 나비가 찾아올 때마다 반갑게 맞아주었습니다.","그 모습을 지켜본 생선가게 주인은 아무 말 없이 시장으로 돌아갔습니다.","그리고 다음 날부터 가게 한쪽에 작은 그릇을 놓고 생선을 담아두었습니다.","나비야, 오늘부터는 훔쳐 가지 말고 가져가라.","할머니가 어린 고양이에게 베풀었던 작은 친절은 그렇게 또 다른 사람의 친절로 이어졌습니다.","고양이는 말을 할 줄 몰랐지만, 자신이 받은 사랑을 돌려주는 방법은 알고 있었나 봅니다.","이 이야기가 마음에 남으셨다면 구독과 좋아요 부탁드립니다."]
(out/"script.json").write_text(json.dumps({"lines":lines,"voice":"Kore","speed":1.25,"title":"매일 생선을 훔쳐 가는 고양이"},ensure_ascii=False,indent=2),encoding="utf8")
prompt="다음 한국어 창작 애니메이션 사연을 여성 성우 한 명이 차분하게 들려주는 이야기로 읽어주세요. 전 구간에 Gemini Kore 하나의 목소리만 유지합니다. 아주 자연스러운 한국어 표준 발음, 부드럽고 따뜻한 목소리, 담담한 회상 톤, 영화 같은 절제된 감정선, 여운 있는 짧은 쉼. 억지로 울먹이거나 과장된 나레이션, 인물별 연기, 다른 목소리, 음악과 효과음은 절대 금지합니다. 다음 원고만 정확하게 읽고 원고 밖의 말을 덧붙이지 마세요.\n\n"+"\n".join(lines)
client=genai.Client(api_key=os.environ["GEMINI_API_KEY"])
r=client.models.generate_content(model="gemini-2.5-flash-preview-tts",contents=prompt,
 config=types.GenerateContentConfig(response_modalities=["AUDIO"],
 speech_config=types.SpeechConfig(voice_config=types.VoiceConfig(prebuilt_voice_config=types.PrebuiltVoiceConfig(voice_name="Kore")))))
packet=next((p.inline_data for p in r.candidates[0].content.parts if getattr(p,"inline_data",None) and p.inline_data.data),None)
if packet is None: raise RuntimeError("NO_AUDIO_DATA")
wav=out/"cat_kore_original.wav"
if packet.data.startswith(b"RIFF"):wav.write_bytes(packet.data)
else:
 m=re.search(r"rate=(\d+)",packet.mime_type or "")
 with wave.open(str(wav),"wb") as f:
  f.setnchannels(1);f.setsampwidth(2);f.setframerate(int(m.group(1)) if m else 24000);f.writeframes(packet.data)
fast=out/"cat_kore_125.wav"
subprocess.run(["ffmpeg","-y","-v","error","-i",str(wav),"-af","atempo=1.25,loudnorm=I=-17:TP=-2:LRA=11","-ar","24000","-ac","1",str(fast)],check=True)
subprocess.run(["ffmpeg","-y","-v","error","-i",str(fast),"-b:a","160k",str(out/"cat_kore_125.mp3")],check=True)
with wave.open(str(fast),"rb") as f:seconds=f.getnframes()/f.getframerate()
print("CAT_KORE_VOICE_READY",json.dumps({"seconds":round(seconds,2),"sentences":len(lines)}),flush=True)
if seconds<30:raise RuntimeError("SPEECH_TOO_SHORT_CHECK_TRUNCATION")
