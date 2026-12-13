"""Alinha texto original ao áudio Azure via reconhecimento local com Whisper.
Requer faster-whisper apenas no ambiente de autoria. Não envia áudio para a rede.
Tempos automáticos precisam de revisão humana antes de publicação.
"""
import argparse,json,hashlib,re,unicodedata,difflib,html,wave
import numpy as np
from pathlib import Path
from faster_whisper import WhisperModel
P=Path(__file__).resolve().parents[1]/'video-hyperframes'
a=argparse.ArgumentParser();a.add_argument('--model',default='base');args=a.parse_args()
meta=json.loads((P/'storyboard.json').read_text());scenes=meta['scenes']
if not all(s['audio'] for s in scenes):raise SystemExit('Gere os oito WAV e execute build_hyperframes.py antes de criar as legendas.')
def norm(s):return re.sub(r'[^a-z0-9]','',unicodedata.normalize('NFKD',s.lower()).encode('ascii','ignore').decode())
def stamp(t):
 ms=round(t*1000);return f'{ms//3600000:02}:{ms//60000%60:02}:{ms//1000%60:02}.{ms%1000:03}'
cache=P/'.hyperframes/alignment';cache.mkdir(parents=True,exist_ok=True)
model=None;cues=[];reports=[]
for scene in scenes:
 audio=P/'assets'/f'{scene["id"]}.wav';digest=hashlib.sha256(audio.read_bytes()).hexdigest();stored=cache/(digest+'.json')
 if stored.exists():words=json.loads(stored.read_text())
 else:
  if model is None:model=WhisperModel(args.model,device='cpu',compute_type='int8',cpu_threads=4)
  with wave.open(str(audio),'rb') as wav:
   if wav.getsampwidth()!=2 or wav.getnchannels()!=1:raise SystemExit('WAV mono PCM16 necessário.')
   rate=wav.getframerate();samples=np.frombuffer(wav.readframes(wav.getnframes()),dtype='<i2').astype(np.float32)/32768
  if rate!=16000:samples=np.interp(np.arange(round(len(samples)*16000/rate))*rate/16000,np.arange(len(samples)),samples).astype(np.float32)
  segments,info=model.transcribe(samples,language='pt',word_timestamps=True,initial_prompt=scene['narration'],beam_size=5)
  words=[{'word':w.word,'start':w.start,'end':w.end} for s in segments for w in s.words or []]
  stored.write_text(json.dumps(words,ensure_ascii=False))
 words=[w for w in words if w['end']-w['start']>.015]
 original=scene['narration'].split();expected=[norm(w) for w in original];observed=[norm(w['word']) for w in words]
 matcher=difflib.SequenceMatcher(None,expected,observed,autojunk=False);ratio=matcher.ratio()
 if ratio<.7:raise SystemExit(f'Alinhamento insuficiente em {scene["id"]}: {ratio:.1%}. Rever manualmente.')
 points={}
 for block in matcher.get_matching_blocks():
  for n in range(block.size):points[block.a+n]=(words[block.b+n]['start'],words[block.b+n]['end'])
 for i in range(len(original)):
  if i in points:continue
  left=max((k for k in points if k<i),default=-1);right=min((k for k in points if k>i),default=len(original))
  low=points[left][1] if left>=0 else 0;high=points[right][0] if right<len(original) else scene['duration']-.8
  step=max(0,high-low)/(right-left-1);points[i]=(low+(i-left-1)*step,low+(i-left)*step)
 groups=[];group=[]
 for i,word in enumerate(original):
  group.append(i)
  if len(' '.join(original[k] for k in group))>=68 or len(group)>=12 or re.search(r'[.!?;]$',word):groups.append(group);group=[]
 if group:groups.append(group)
 for group in groups:
  start=scene['start']+points[group[0]][0];end=scene['start']+points[group[-1]][1]
  if end<=start:raise SystemExit('Intervalo de legenda vazio; rever '+scene['id'])
  cues.append(dict(start=round(start,3),end=round(end,3),text=' '.join(original[k] for k in group)))
 reports.append({'scene':scene['id'],'match_ratio':round(ratio,4),'audio_sha256':digest})
 print(scene['id'],f'{ratio:.1%}',flush=True)
# Evitar legendas de poucas palavras que desaparecem depressa.
i=1
while i<len(cues):
 prev,current=cues[i-1],cues[i]
 if current['end']-current['start']<1.2 and current['start']-prev['end']<.7 and len(prev['text']+' '+current['text'])<=115:
  prev['end']=current['end'];prev['text']+=' '+current['text'];cues.pop(i)
 else:i+=1
(P/'captions.json').write_text(json.dumps({'method':'local-whisper-word-alignment-original-script','human_review':'pending','scenes':reports,'cues':cues},ensure_ascii=False,indent=2))
(P/'legendas.vtt').write_text('WEBVTT\n\n'+''.join(f'{i+1}\n{stamp(c["start"])} --> {stamp(c["end"])}\n{c["text"]}\n\n' for i,c in enumerate(cues)))
print(len(cues),'legendas geradas com o texto original; executar build_hyperframes.py para as incorporar.')

def ass_stamp(t):
 cs=round(t*100);return f'{cs//360000:01}:{cs//6000%60:02}:{cs//100%60:02}.{cs%100:02}'
header='[Script Info]\nScriptType: v4.00+\nPlayResX: 1920\nPlayResY: 1080\nWrapStyle: 0\n\n[V4+ Styles]\nFormat: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding\nStyle: Default,Arial,46,&H00FFFFFF,&H00FFFFFF,&H100D140F,&H100D140F,0,0,0,0,100,100,0,0,3,10,0,2,180,180,105,1\n\n[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n'
(P/'legendas.ass').write_text(header+''.join(f'Dialogue: 0,{ass_stamp(c["start"])},{ass_stamp(c["end"])},Default,,0,0,0,,{c["text"]}\n' for c in cues))

(P/'legendas.vtt').write_text((P/'legendas.vtt').read_text().rstrip()+'\n')
