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
