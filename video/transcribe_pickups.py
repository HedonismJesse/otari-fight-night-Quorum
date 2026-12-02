# provenance: author=devin; created=2026-12-01; source=session-work; purpose=transcribe pickup voice takes into the word-list schema used by the hybrid renderer; intent=production-serving
"""Transcribe source-pickups.wav to transcript_pickups.json (bare word list)."""
import json
import sys
from faster_whisper import WhisperModel

src = sys.argv[1] if len(sys.argv) > 1 else "video/source-pickups.wav"
out = sys.argv[2] if len(sys.argv) > 2 else "video/transcript_pickups.json"
model = WhisperModel("medium", device="cuda", compute_type="float16")
segments, info = model.transcribe(src, word_timestamps=True, beam_size=5, vad_filter=False)
words = []
texts = []
for seg in segments:
    texts.append(seg.text)
    for w in (seg.words or []):
        words.append({"w": w.word, "s": float(w.start), "e": float(w.end)})
json.dump(words, open(out, "w", encoding="utf-8"), indent=2)
json.dump({"text": " ".join(texts), "duration": info.duration}, open(out.replace(".json", ".text.json"), "w"), indent=2)
print(out, len(words), info.duration)
print(" ".join(texts)[:2000])
