# Voice v3 verification — 2026-12-01

## Outputs

- `voice-radio-v3.wav` — 178.90s, tempo 1.05, radio take, opener restored,
  optional “Judges rerun / card is just the receipt” flourish cut for time.
- `voice-public-v3.wav` — 174.03s, tempo 1.02, public take, opener restored,
  false-start duplicate “false positive drops cost nothing” removed.
- `voice-radio-v3.report.json` / `voice-public-v3.report.json` — exact spans,
  silence-gap cut points, join air measurements.
- `verify_medium_radio_v3.json` / `verify_medium_public_v3.json` — rendered-output
  faster-whisper medium verification transcripts.
- `voice-radio-v3.timing.json` / `voice-public-v3.timing.json` — block timelines
  for video conform.

## Method applied

- Text-anchored decisions resolved against the source whisper transcript.
- `ffmpeg silencedetect=noise=-35dB:d=0.15` measured real silence gaps.
- Blades stay inside measured silence. Midpoints are used for normal pauses;
  long retake gaps are capped asymmetrically (max 0.25s leading air, 0.10s
  trailing air) so the master does not accumulate seconds of dead tape.
- Every join uses a 20ms crossfade. Same-block join air target 0.30s;
  block-turn target 0.55s, topped up only when natural silence is short.

## Medium-model verification findings

### Radio

Structurally complete. No cough transcription survived. The “I think” opener is
present. The medium transcript still hears “Add.” immediately before “At batch
one” (output ≈139.5s). That may be a mouth noise or a join artifact; it needs
human ears. The continuous repair/batch-ten passage no longer uses the old
mid-sentence splice. “Across the rows” is the natural first-read wording kept to
avoid that splice. “Twenty-one minutes a fight” still transcribes ambiguously
(“in/of fight”), matching the known whisper weakness the user already checked.

### Public

Structurally complete after removing the false-positive duplicate. The two known
unfixable garbles remain and are confirmed by rendered-output medium whisper:

1. “the cost rows are the point” → “the appoint” (output ≈89.7–90.1s)
2. “the model copies cells across rows” → garbled/omitted around output
   ≈131–136s (medium collapses toward “the model reproduced that byte for byte”)

If public is selected, targeted pickup re-reads are still required. Minimum
pickup list:

- “And the cost rows are the point: fifty-some requests, about a minute and a
  half, four point seven gigabytes of model weights.”
- “At batch ten, the model copies cells across rows; I reproduced that byte for
  byte.”

## Scratch videos

`renders/scratch_radio_v3.mp4` and `renders/scratch_public_v3.mp4` are timing
scratch conforms over the prior measurement film. They are explicitly labeled
NOT SUBMISSION FOOTAGE and exist only to compare voice pacing/tone in context.

## Silence-bounded audition clips for user ears

1. `audition-1-radio-possible-add.mp3` — radio passage around “I reproduced that
   byte for byte / At batch one”; listen for the stray “Add.” whisper reports.
2. `audition-2-public-appoint.mp3` — public “cost rows are the point” passage;
   confirms or rejects the “appoint” garble.
3. `audition-3-public-copy-sells.mp3` — public batch-ten passage; confirms or
   rejects “copy sells across rows.”

Edges were snapped to real silence gaps in the rendered masters, then faded 30ms,
so clip boundaries should not sound like truncated words.

## Hybrid v2 update — 2026-12-01 user-feedback iteration

`voice-hybrid-v2.wav` supersedes the earlier public/radio choice candidates for
review. It is mostly public v4 with three short radio-donor patches. Medium
verification confirms the previously garbled facts. Isolated medium transcription
of the receipt join does include “card” (“66 on my submitted card. And the cost
rows are the point...”); the full-render transcript dropping it is a context
artifact, not proof the word is missing. User ears still decide tonal smoothness.
