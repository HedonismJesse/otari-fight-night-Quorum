# Hardening loop state (2026-12-01 ~01:00 UTC)

## Confirmed mechanism chain
1. Oracle is at information-theoretic ceiling on every seed (tools/policy_oracle.py) — deterministic policy COMPLETE.
2. Mega-pass execution gap is dominated by STRUCTURAL failure, not logic:
   qwen7b batch-10 seed999: 39.8% -> 56.6% after unifying drop-row shape.
   Residual: model emits `{"id": "drop": true}` malformation when a dup/junk row
   is present in its batch — kills whole-array JSON parse -> salvage loses rows.
3. When rows DO merge, repair logic is strong: dates 95%, case/space vendor
   normalization works, swaps work.
4. DECISION: separate concerns — drops micro-stage FIRST (proven 100% mechanism
   from incumbent: whole-file batch-100 qwen7b + llama recheck), then mega-pass
   repair runs on junk/dup-free file so the drop attractor never fires.
   Referee hardwires the drop suffix onto map stages but it is vacuous when
   nothing is drop-worthy.

## Next steps (in order)
1. Harness: pre-clean messy via oracle dedupe/junk-strip before mega-pass
   measurement (replicates production flow). Re-measure qwen7b/llama8b.
2. Remaining logic misses to harden after structure is clean:
   - lowercase/swapcase vendors passed through unchanged (sunrise diner, taco lane, cORNER gROCER)
   - T0025/T0043 Oak Street Property -> Maple Court Apartments (rent-vendor confusion, broke CLEAN cells)
   - amount formats passthrough (USD 4.70, 2060.390)
   - category synonyms passthrough (Food & Dining, eating out)
   - T0016 'February 18, 2026' passthrough (long month name format)
3. Consider 2-pass split by column family if monolith still collapses.
4. llama8b mega-pass parse-collapse (40/60 unparsed) unexplored — diagnose after qwen.
5. team-fast.yml: drops -> drops-recheck -> repair(batch-10) -> verify(batch-10,retry=1)
   est ~10 requests/50 rows vs incumbent 686.

## Operational (Discord 2026-11-30)
- FINAL: git add -f fight-card.json fight-card.md at repo root from final run (in SUBMISSION.md notes)
- Template repos fine; 16GB rerun constraint confirmed.

## Measurements
- oracle: 15/50 seeds perfect ceiling, mean 98.8% — all sub-ceiling = blanked notes (class-B hidden, not destroyed)
- seed inversion PoC: 950305 recovered in 462s — entropy is computational, not real
- matrix seed999 batch-10: qwen7b 39.8->56.6 (post-fix), llama8b -4.8, qwen3b 27.7


## 2026-11-30 evening — split architecture era

### Monolith arc (closed): attention is zero-sum
mega-pass oscillated 56.6 -> 92.7 -> 75.6 -> 95.1 -> 87.8 across prompt edits.
Every strengthened rule starved another. Diagnosis: monolithic multi-rule
execution at batch-10 is attention-saturated; patching shuffles errors rather
than removing them. Best monolith: v3 (nothing-to-drop + no-code + exact-match-first)
= 95.1% qwen7b seed999 preclean. Structural fixes that DID work permanently:
- preclean (dedupe/junk strip before mega-pass) kills the drop-attractor target
- 'nothing to drop, never write a drop key' neutralizes the referee-suffix phantom drops
- 'never write code' fixed llama structural collapse 28% -> 81.7% in one shot

### Split architecture: pass-a (date+amount+swap) -> pass-b (vendor+category) -> pass-c (note)
chain mode added to policy_harness.py (--chain a,b,c). First split measurement (split1):
qwen7b seed999 preclean batch-10: net 85.4% [15 req, 139s, 1 unparsed]
- category 100%, note 100% — attention isolation WORKS for closed small lookups
- NEW failure class: cross-row contamination — clean amounts rewritten with OTHER ROWS' digits
  (67.93 -> 79.30, 127.35 -> 85.60); pass-a lacked amount exact-match-first
- VENDOR COLLAPSE MECHANISM FOUND: every collapsed canonical vendor becomes the FIRST ENTRY
  of its category group (Sunrise Diner->Blue Fork Bistro, Oak Street->Maple Court x2).
  Hypothesis: grouped-list presentation is the attractor — while mapping category synonym,
  attention sits in the group line and pattern-completes to its first vendor.
- phantom 'drop' as a date VALUE once (suffix attractor residue)

### split v2 patches (measuring in split2.log at session end):
- pass-b: vendor list flattened alphabetical one-per-line (no groups); grouped presentation
  moved to a separate mapping table used ONLY for empty-category derivation
- pass-a: amount exact-match-first added

### next iteration queue
1. read split2.log — did vendor collapse die? did amount contamination stop?
2. if collapse persists: test row-order contamination (T0016 batchmates) or batch-5 descent
3. if split converges: multi-seed sweep (999,31345,42,7,888) then team-fast.yml assembly:
   drops(batch100) -> pass-a -> pass-b -> pass-c chained as 3 map stages, or single mega verify
4. incumbent quorum stays the fallback; submission packaging items in SUBMISSION.md


## 2026-11-30 late — batch-5 breakthrough + v5 flat-list sweep

### KEY RESULTS (all qwen2.5:7b, preclean, harness)
monolith batch-5 seed999: NET 100.0% — 82/82 fixed, 0 broken, 10 req, 59s
  (vs incumbent quorum: 686 req, 1238 req-seconds, 12.92GB)
monolith batch-5 sweep v4 (pre-flat): 999=100, 42=99.0, 31337=89.7, 7=~92, 12345=92.6
monolith batch-5 sweep v5 (flat vendor list ported): 31337=96.6, 12345=96.3, 7=93.5
  vendor 100% everywhere — COLLAPSE DEAD. amount 100% everywhere.

### REMAINING FAILURE CLASSES (v5)
1. DATE DIGIT INVENTION — the last break-clean class. Mostly ALREADY-CANONICAL
   dates rewritten with invented/batchmate months (2026-10-03 -> 2026-05-03).
   Exact-match-first date rule exists but is overridden, probably by cross-row
   attention. Also 8-digit month invention (20260515 -> 2026-07-15) and
   month/day inversion on ambiguous-ish slashes (9/8/26 -> 2026-08-09).
2. 'drop' as a date VALUE still appears rarely (phantom suffix attractor residue).
3. office supplies passthrough + work -> 'office supplies' (synonym-to-synonym).
4. note inner-space half-strip: '  shared with roommate' -> leading space survives.

### NEXT ITERATION QUEUE
- strengthen date exact-match: maybe move date copy-check earlier/emphasize 'NEVER
  rewrite a date that already reads 2026-MM-DD — not even the month or day'
- consider splitting dates into own pass (pass-a evidence: attention isolation works)
- or verify stage as safety net for breaks
- then team-fast.yml REAL FIGHT: flip TEAM=team-fast.yml in .env, SEED=<fresh>, make fight
  team file is written: team-fast.yml = drops(100) + drops-recheck(100) + repair(batch5)
- compare vs incumbent quorum: fast ~95-96% at 21req/2min/4.7GB vs quorum 100% at 686/1238s/12.9GB
  net-per-GB: fast ~20 vs quorum 7.7 vs stock 22.5(at 43%!)


## 2026-12-01 — batch scaling law solved + small-model floor + REAL FIGHT launched

### batch scaling (qwen2.5:7b, v6/v7 prompt, preclean)
- batch-10: cross-row contamination rampant (batchmate cells copied across rows — T0009 amount+note into T0015, T0028 date into T0046)
- batch-5: seed999 100%, seed31337 96.6-98.9, seed7 93.5 — contamination reduced not eliminated
- batch-1: seed7 100.0% (77/77, 0 broken, 50req/157s), seed31337 97.7% (0 broken; 2 single-row slips: 2 Mar -> day '01', cable depot -> wrong vendor — EXECUTOR NOISE FLOOR, not contamination)
- v6 fixes that mattered: date STEP ZERO first (canonical dates never re-examined), amount exact-match-first, slash 2-digit-year always-month-first emphasis
- contamination is batch-attention GEOMETRY, not instruction failure — only batch-1 structurally eliminates it

### small-model cascade (batch-5, seed31337): the capability floor
- qwen2.5:3b 54.0% — structure perfect (0 unparsed) but HALF-EXECUTES: case-normalizes without completing lookups (Travel->travel not transport). Table-following capacity floor.
- qwen2.5:1.5b -13.8% — actively dangerous, 38 broken, INVENTS corruption (1318.500 -> $1,318.50)
- floor for full monolith is between 3b and 7b; narrow passes might lower it (untested)

### REAL FIGHT validation (fight_fast1.log, runs/20261201T042154227866Z)
team-fast.yml = drops(100) + drops-recheck(100) + repair(batch-1), single qwen2.5:7b
seed777 — directly comparable to incumbent quorum 100% card
launched ~2026-12-01T04:21Z — READ THE CARD NEXT SESSION
key harness-vs-referee unknowns this answers: referee drop-suffix attractor in production,
real drops-stage execution, otari gateway behavior, true request timing

### economics at batch-1 (if card confirms)
~52 requests, ~160s wall vs quorum 686/1238s — 8x faster, 2.75x lighter (4.7 vs 12.9GB)
vs stock: 43.7s — stock faster but 43% accuracy; per-GB parity-ish (21.3 vs 22.5) but double+ accuracy
optional refinement untested: batch-2/3 middle point, or small-model narrow passes


## 2026-12-01 late — REAL FIGHT multi-seed validation (quorum-fast, batch-1 repair)

- seed777: 100.0% (85/85, 0 broken, 52req, 61s) — ceiling 100 — AT CEILING
- seed999: 96.4% (0 broken; 2 date day-slips 26->08, 20->04 — batch-1 executor noise, SELF-SEALING: output is canonical form so no verify pass can ever catch it; only redundancy/ECC can)
- seed2026: 82.4% (84/102, 0 broken, 57req, 64s) — ceiling 97.1 — DUP KEPT 5 is the dominant failure

### NEW FRONTIER: the drops stage is now the weakest link
- drops is whole-file batch-100 — dup detection itself is attention-limited at wide batch
- drops-recheck is SAME model+prompt+temp0.1 = deterministic repetition, catches NOTHING the first pass missed (proven by seed2026)
- incumbent design wisdom: drops-recheck2 used llama3.1:8b — 'different eyes' decorrelate
- options: (a) add diverse-eyes drops pass (+4.9GB weight cost) (b) strengthen drops prompt (c) harness-measure drops reliability per seed first
- NOTE: dup detection NEEDS whole-file scope (dups share id, non-adjacent) — batch descent does not apply the same way

### film v2 edits this session (unverified visually — needs check+snapshot+render next session)
- card.html: fast-team money shot (52req/61s/4.68GB, +70.6) + endcard quorum-fast
- miss.html: failure-mechanisms scene (contamination forensics T0015/T0009, vendor collapse, oscillation)
- counter.html: subtitle -> 'one deterministic repair policy'
- pipeline.html: UNCHANGED deliberately — it is act 1 (the ensemble everyone builds)
- demo.html, index.html: not yet reviewed for stale ensemble copy — CHECK NEXT SESSION
- FILM_V2_SCRIPT.md has the full narrative + voiceover


## 2026-12-01 late2 — drops frontier: mechanism NAMED via controlled probes

### the instrument works: drops probe (tools/policy_harness.py --drops) measures whole-file dedupe in ~10s/seed vs 4min/fight
baseline qwen7b drops-covered (dense per-row emission): dup kept 1-4 EVERY seed — even seeds that
scored 100% in real fights (later passes silently absorbed it). seed2026 worst: 4-5 + 13 unparsed.

### controlled distance probe (tools/dup_probe.py) — MECHANISM RESULT:
NO distance gradient (d=1: 3/3, d=5: 2/3, d=12: 3/3, d=25: 2/3). misses are ID-MISSING:
rows absent from output entirely (30 objs emitted of 31). scan is NOT the bottleneck in dense mode —
OUTPUT COMPLETENESS is. long repetitive generation loses row tracking.

### sparse inversion experiment FAILED but informatively (prompts/drops-sparse.md):
emit-only-drops output is short and clean but dup kept rose to 4-7 — scan-at-scale fails without
the positional scaffold of dense emission. dense output IS the scan trace.
SYNTHESIS hypothesis for next iteration: scan-then-emit — prompt asks model to first write repeated
ids as plain text analysis, THEN the JSON array (parse_rows takes the last array, prose is tolerated).
the scan becomes explicit computation before emission; dense scaffold preserved.

### REFEREE-MECHANICS EXPLOIT found (flag-everything): _apply_drops honors drops only where plain code
agrees (empty id / shared id), refuses the rest. a model flagging EVERY row would score perfect dedupe
with zero intelligence — junk gone, dup copies beyond last dropped, real rows refused-kept.
TASTE PROBLEM: refused_drops is a stat on the fight card; thousands of refusals reads terribly for
the architecture-story criterion and is arguably against spirit. NOT RECOMMENDED but decisive evidence
that the referee's drop verification is the true scanner — user decision whether any version of this
is legitimate (e.g. as a final safety pass with honest labeling).

### iteration queue
1. scan-then-emit dense prompt (synthesis above) — measure with drops probe across 6 seeds
2. if scan-at-scale still fails: two-pass diverse-eyes with llama3.1:8b costs +4.9GB — measure whether worth it
3. then re-run real fights 2026/999/777 — target: match oracle ceiling everywhere
4. film execution + submission packaging per FILM_V2_SCRIPT.md


## RESEARCH PROGRAM — sphere filling + open questions (session handoff)

### honestly-open questions (the understanding boundary)
1. scan-then-emit drops: hypothesis untested — FIRST measurement next session
2. batch-2/3 middle point for repair: speed/redundancy curve unmapped
3. narrow-pass capability floor: can 3b execute single-column passes at ceiling?
   split evidence suggests yes; if confirmed, pound-for-pound math changes again
4. cross-family transfer: taxonomy claims generality but only qwen family measured deeply
   (llama3.1:8b partial evidence: contract-collapse prone but fail-safe)
5. optimal ECC allocation: which columns need votes (self-sealing-prone: dates?)
   vs single execution — theory exists, allocation unmeasured

### sphere research targets (ai-hub — route-check BEFORE minting, adjacency beats label)
- instrument-space rows to read for adjacency: skeleton_key.jsonl (craft row:
  see-lock/key-vision -> cut-key/certificate-forge -> turn/certificate — the
  verification-boundary vocabulary may ALREADY COVER trust-boundary content),
  operand_slot_probe, measure_zero_defect_probe, ward_forge, penetration
- oracle_ceiling.jsonl exists (parent); execution-hardening childsphere designed
  (vocab: structural-contract/attention-geometry/zero-sum/capability-floor/self-sealing-noise;
  instruments: probe-sets, structure-gates, oracle-first, controlled-input toys)
  founding document: otari-fight-night/EXECUTOR_HARDENING.md — mint after adjacency check
- product:submission-artifacts ledger already has measurement rows for this arc
- the fancy-school film-as-testable-lecture concept: possibly a media/formats row?
