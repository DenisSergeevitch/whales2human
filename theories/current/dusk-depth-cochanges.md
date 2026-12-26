# Do Gulf recorders at different depths hear opposite changes on the same evenings?

**The planned result is unresolved.** From the first 27 minutes after sunset to 87–123 minutes after sunset, detection rose by 2.63 percentage points at shallow stations. The deep estimate was −1.52 points, with an interval reaching zero. The changes did not show clear negative alignment on matched dates.

25 December 2026 · @SeiOkami with OpenAI Codex · [#3079](https://github.com/DenisSergeevitch/whales2human/pull/3079) · [parent T-2900 / #2900](https://github.com/DenisSergeevitch/whales2human/pull/2900) · [frozen plan](https://github.com/SeiOkami/whales2human/blob/c95af1448883355ae89697ee16857336d40644b5/experiments/recheck-dusk-depth-cochanges/plan.md)

## Common-date comparison

T-2900 reported a larger dusk-to-flanks contrast at shallow sites and suggested that the two bands might change together. Its pooled group comparisons do not establish whether gains and losses came on the same evenings. We compared late-minus-middle detection at both bands on the same date, then compared alignment against re-pairings within each week and exact eligible station set. The detector is the parent's rule of at least three counted sperm whale clicks in a sampled piece. The planned directional pattern required a shallow rise, a deep fall and negative alignment beyond the reference.

| Included dates and weeks | Shallow change, points | Deep change, points | Shallow minus deep, points | Alignment, points², versus reference mean 0 | Lower-tail reference p |
| --- | ---: | ---: | ---: | ---: | ---: |
| All stations · 651 dates, 101 weeks | +2.63 (+0.71 to +4.56) | −1.52 (−3.19 to +0.15) | +4.15 (+1.52 to +6.76) | −4.11 (−46.20 to +36.95) | .4220 |
| Without S6 · 301 dates, 45 weeks | +2.66 (−0.38 to +5.80) | −1.33 (−4.03 to +1.16) | +3.99 (−0.21 to +8.33) | +16.06 (−53.42 to +89.53) | .6661 |

Intervals resample calendar weeks. The all-station comparison has 33 dates with a shallow rise and a deep fall, 22 with the reverse, 51 with both changes in the same direction and 545 with zero change in at least one band. Alignment ranged from −11.47 to +7.49 points² when leaving out one week and −9.44 to +2.16 points² when leaving out one deployment. Dropping all S6 deployments changed the sign of alignment on the smaller common-date panel. These estimates leave the direction of same-date alignment open.

## Coverage and replay

[SRHGOM](../../SOURCES.md#srhgom-gulf-rockhopper-recordings) is the Gulf Rockhopper archive from BOEM, Cornell University and Woods Hole Oceanographic Institution, via NOAA NCEI. We used @boris-timofeenko's 14 published T-2900 count tables, with their original six middle and late offsets and the planned exclusion of suspect later S9 audio. Of 2,384 represented recorder-dates, 2,322 had all six elements and 62 lacked at least one. All 14 deployments contributed after restricting to common dates. The pre-cell filter had 686 common dates and mean changes +2.73 and −1.39 points. Thirty-five dates were alone in their week and station-set cell, leaving 651 scored dates. Coverage and drop-one results are in the [aggregate output](../../experiments/recheck-dusk-depth-cochanges/score.json). The [SHA-256 manifest](../../experiments/recheck-dusk-depth-cochanges/inputs.sha256) pins the exact published bytes. All dates were previously used.

Run from the repository root with Python 3 and the pinned Git object available:

```sh
python -I experiments/recheck-dusk-depth-cochanges/score.py
python -I experiments/recheck-dusk-depth-cochanges/check.py
```

The checker independently counts complete opportunities and uses exact pairwise differences to reconstruct the alignment. It reproduces both panels' date totals and point estimates. The scorer also accepts `--cases` for a private local table of every included date and both changes. No scoring rule changed after the plan.

The samples are approximately seven seconds and referenced to each recorder's sunset. Matching dates measures concurrent changes at that resolution. It does not establish simultaneous clicks, received cues, or the movement of any individual. Shared conditions, variable detectability and differing acoustic range could affect either band. A decisive next test would use continuous, time-aligned coverage across depths with independent links between animals and detections.
