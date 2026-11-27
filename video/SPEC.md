# SPEC — "The One That Got Away" (enumerated-decision submission film)

GOAL:   a judge believes the number because the film shows it earned, then names
        the one cell it could not — the audit is the flex.
OUTPUT: HyperFrames, 1920x1080, 30 fps
TIME:   80.0 s = 2400 frames; music bed 120 BPM -> 15 frames/beat, 60/bar

LOOK:   the medium is the ledger itself. Everything lives in spreadsheet cells.
  ground   #0a0d12 flat, faint spreadsheet grid 4% row-lines (the world, not a void)
  ink      #e8ecf3 cells/text; dim #8a93a6 labels; faint #5a6274 grid
  accent   lime #c8f04a — ONLY the counter, repaired cells, the final delta
  amber    #f0a04a — ONLY the missed cell and its echoes (never red, never error UI)
  type     display "JetBrains Mono"/"Cascadia Code" fallback Consolas;
           counter 170 px weight 700; section titles 54 px; cell text 26-30 px;
           labels 20 px tracking +0.08em uppercase
  texture  none; no gradients, no glow; cells are 1px #232a38 bordered segments
  depth    flat; separation by ink weight and border only

OBJECTS:
  counter   giant mono percent, top-left anchor, digits roll per-beat
  row strip a CSV row as a horizontal strip of bordered cells, real values
  ledger    accumulating diff table: id | column | before -> after, lime afters
  ballot    three vote chips: model tag + emitted value, right=lime / wrong=amber
  stage rail 8 station chips wired left->right with model lists beneath
  terminal  mono fight-log lines streaming (REAL lines from fight-log.jsonl)
  card      the fight card as a document; stat rows type in

MOTION: cut on the beat; layout change every bar (60f).
  enter:   cells slide in from x+40 blur(6px)->0, 0.2s power3.out, stagger 60ms
  flip:    dirty cell dims + blurs 8px out 0.13s, clean value blurs in 0.13s,
           border flashes lime 2f then settles — on the beat
  counter: value tweens over 0.4s power2.out per class; digits land dead still
  reveal:  amber cell scales 1->1.15 over 0.6s power2.out, one pulse at reveal
  rail:    stations light left->right on beats, wire draws via stroke-dashoffset
  card:    stat rows type-in 0.3s stagger; delta lands 0.4s expo.out
  exits:   scenes hand off via blur-swap on one stage (ground never cuts)

SHOTS:
  0-3s      hook: row strip mangled cells, counter 0.0%; first cell flips on beat
            tick sfx; -> montage by counter push
  3-28s     montage: 6 repair classes, ~4s each: label chips in, messy cells show,
            flip clean on beat, counter jumps by class count
            classes: duplicate pair collapses / swap unswapped (T0017) / vendor
            de-cased+de-typo'd / symbols+mojibake stripped / empty cells filled /
            date grammar (23/9 -> month-day pinned)
            0 -> 97.6%; beat ticks; last class hands to landing
  28-32s    landing: counter rolls to 98.8% lime, holds dead still; beat drops out
            under it (one held pad)
  32-50s    the miss: ledger dims to 30%; one amber cell grows center-frame:
            T0022 `01/07/2026` -> `2026-07-01`; three ballot chips
            {7b: 2026-07-01 amber} {3b: 2026-01-07 lime-dim} {1.5b: 2026-07-01 amber}
            line: "both numbers under 12 — nothing on screen says which is the month"
            low held tone
  50-66s    pipeline: stage rail builds left->right (drops 7b -> vendors
            [1.5b,7b,3b] -> amounts [7b,7b,3b] -> categories [3b,1.5b,0.5b] ->
            notes [3b,1.5b,0.5b] -> dates [7b,3b,1.5b] -> clean 7b -> drops-recheck);
            terminal strip streams real fight-log lines beneath (`make fight` proof)
            beat returns, station ticks
  66-80s    card: document assembles — real stat rows type in:
            net repair 98.8% | +69.4 vs stock | 84/85 fixed | 0 clean broken |
            0 dup kept | 100% local | 8.0 GB
            end card: ed/ enumerated-decision + "team-enumerated.yml · four local
            models · every cell a ballot"  holds 3s

VOICE (user records; script in SCRIPT.md): sparse lines land on the labels,
never repeat title text verbatim.

BANNED: the defaults (dark void + floating small UI, glow/particles, purple-blue
  gradients, cream-paper-serif, everything fades+slides-up, three-card rows,
  corner HUD dressing, docked logo) — plus, film-specific:
  - the miss must never read as a bug: no red, no X icons, no shake, no glitch FX
  - the counter never ticks backward, never pulses after landing
  - no fake terminal: every console line is verbatim from fight-log.jsonl or
    team.yml; no lorem cells — every cell value is real data from the run
  - spreadsheet rows never tilt in 3D; the ledger stays flat and frontal

QA:   snapshot 1.5s (mid-flip), 30s (counter landed), 40s (amber cell + ballots
      readable at title-safe), 56s (rail legible), 74s (card stats correct)
