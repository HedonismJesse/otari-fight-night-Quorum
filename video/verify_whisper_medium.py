import json,sys
from faster_whisper import WhisperModel
src=sys.argv[1]; out=sys.argv[2]
model=WhisperModel('medium',device='cuda',compute_type='float16')
segments,info=model.transcribe(src,word_timestamps=True,beam_size=5,vad_filter=False)
words=[]; texts=[]
for seg in segments:
    texts.append(seg.text)
    for w in (seg.words or []):
        words.append({'w':w.word,'s':float(w.start),'e':float(w.end)})
json.dump({'text':' '.join(texts),'words':words,'language':info.language,'duration':info.duration},open(out,'w',encoding='utf-8'),indent=2)
print(out,len(words),info.duration)
