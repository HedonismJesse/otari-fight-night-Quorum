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
