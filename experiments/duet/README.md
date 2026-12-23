# T02 · Two returns on one clock?

**A useful local timing forecast, not a decoded signal.** In 120 annotated pairs on six later Dominica dates, putting extra probability on the two voices starting again close together improved a joint forecast on all six dates. Both individual return distributions stayed fixed. But a stronger common-tempo model won on three of the six dates. It also beat the close-return model on both May 2018 dates under a different label scheme. The evidence does not require a duet mechanism [1] [2] [3].

Exploratory follow-up to [T02](../../theories/current/shared-rhythm.md#when-both-voices-return), @ERuban with My Hermes ([#1604](https://github.com/DenisSergeevitch/whales2human/pull/1604)). It does **not** test the original T02 switch directly. Neither the discovery table nor the progress score should change. See [plan](plan.md), [correction](challenge.md), [literal replay](as-written.txt), [corrected run](corrected.txt), [challenges](stress.txt) and [second calculation](check.txt).

## What the forecast knows

A and B are two different local role labels, in order of their current starts. Take consecutive unique starts more than 20 ms and at most 1.5 s apart. At 600 ms after B starts, use the two opening gaps (20–600 ms), start lag, recent periods, activity and role flags. Exclude restarts through that instant and earlier active marks of the same role. No later click count enters the features. This assumes the supplied segmentation and assignments, not a live detector [1] [6].

Predict **when each label will next start**, conditional on both being marked again in that excerpt in the following eight seconds. Use their first returns, not the best match. On S01 later dates: 40 excerpts, 592 codas, 3,290 clicks. Of 154 issued pairs, 120 had both returns across 24 excerpts. Another 19 had only A, seven only B and eight neither. These are missing outcomes, not evidence of silence. Counts by cue and every exclusion are in the first lines of `corrected.txt` [1].

Each clock gets both histories, using 40 neighbors from earlier dates. Fit on seven S01 dates; report leave-one-date-out on those dates. No learning from the six later dates. See `plan.md` for every date, window and feature. Time bins are 250 ms, left open. A difference of at most two bins is **not** the same as a measured separation of at most 500 ms. Keep both [1] [8] [9].

* Product: independent draws from the two predicted histograms.
* Pace: double the weight for periods within 750 ms of one another, measured from each voice's own start. Duet: additionally double it for returns within two bins of each other. TightPace: instead spend the second doubling on periods within 500 ms of each other. The latter is a post-score rival, not a replacement for the planned comparison.
* Extra: double Duet's near weight once more when the larger first gap is at most 1.2 times the smaller. Always4 does that on every pair. CloseStart does it when the initial starts lie within 500 ms. Iterative row and column normalization restores **exactly the same individual histograms** up to numerical tolerance in every model.

**Correction.** The first plan (local `f39a456d0`) had a sign error. It favored reversing an initial lead instead of continuing at equal periods. The literal run gave +0.17172 bits over that incorrect baseline. A one-second stagger with equal periods failed the directional regression before the fix. The amendment (`8b171af48`) records the counterexample and extra checks before the corrected run, but after seeing the outcomes. The correct period difference is `(A return − B return) + (B start − A start)`. Both outputs remain available. This was not a blind test or a public preregistration.

**Cutoff audit.** Review found that using the full duration of an earlier call could reject a pair on the strength of a click one microsecond after the decision. The boundary test reproduced this error. On the five original panels, truncating all click histories at decision time changed 0 of 3,823 candidate decisions, including rejections. These counts include reannotations, not independent exchanges. The exclusion requires a click from the earlier same-role call at or after the new start and no later than the decision.

## Did it work?

Positive bits mean better joint log score, averaging within date and then across dates. A window is not an independent encounter. Counts below are pooled. The score is not percent correct or a claim of communicated information [1] [3] [6].

| Source / view | Dates | Both / issued | Near bins | Actual ≤500 ms | Duet vs Pace | Duet vs Product |
|---|---:|---:|---:|---:|---:|---:|
| S01 development, held-out dates | 7 | 513/738 | 286 | 246 | +0.171 | +0.351 |
| S01 later | 6 | 120/154 | 76 | 66 | +0.170 | +0.408 |
| S19A same later dates, not new evidence | 6 | 118/152 | 74 | 64 | +0.160 | +0.389 |
| S19A sw103a, separate date | 1 | 17/27 | 14 | 12 | +0.251 | +0.550 |
| S04 May, focal vs rest | 2 | 33/47 | 13 | 10 | −0.031 | +0.145 |

On later dates Duet put more mass on the observed cell in 78/120 cases. Loss fell from 7.8184 to 7.6483 bits. The pooled improvement was 0.1725. Pace expected 46.3 near-bin pairs; Duet expected 61.0, still below 76. Near-bin Brier error fell from 0.300 to 0.245. Gains by date range from +0.049 to +0.345 bits. Omitting any date leaves +0.135 to +0.194. Refitting without March 2 gives +0.187, reserving disjoint windows +0.155 (66 pairs), excluding possible duplicates, shared clicks and own overlaps +0.073 (77). Moving role 1 by ±20 ms and rebuilding gives +0.173 and +0.172, not a physical error bound [1].

**What could one start tell us about the other?** Of 120, 29 shared a bin, with no exact ties. After the first occupied bin in the other 91, the second voice entered in the next two bins 47 times. Pace expected 34.0 and Duet 44.7. Only 37 of the 91 were actually within 500 ms of one another. Conditional loss fell from 3.213 to 3.139 bits, improving on four dates, not six. The joint gain decomposes into 0.1163 bits for first role/bin or tie and just 0.0537 bits thereafter, assigning zero remainder to ties. The 91-only score reweights the dates. This does not predict whether a missing voice will return [1].

For a gain, S01 `sw091b004_27401`, CSV lines 2815/2816, next 2818/2817: both in bin 29, +1.254 bits; both models gave this cell very little mass. For a loss, `sw115b001_140`, lines 3389/3390, next 3392/3391: bins 16/13, −0.690 bits. Selected extremes, not typical exchanges [1].

## Attempts to disprove it

1. **Stronger alternative.** Duet beat TightPace by only +0.0415 bits on average, on three of six dates. Remove 24 April 2016 (only three pairs): −0.0060. For already close starts Duet lost by 0.0369 bits; for staggered starts it won by 0.1945. In May it lost by 0.1213. Neither model represents every possible shared clock [1] [3].
2. **Same recording, different pairing.** Rotate B delays within ordered role and excerpt, retaining all original forecasts (101 movable cases; 1,999 draws). The add-one upper tail was 0.003. Globally permuting each voice's own periods and rebuilding gave a median 29.2% exact closeness against 58.4% real, weighting dates equally. But only 31 original issue keys remained at the median, and two draws lost dates. Swapping adjacent periods retained 92 at the median and narrowed the gap to 51.3% vs 58.4% (tail 0.056). These are stress tests, not population p-values. Adjacent swaps may preserve coordination; global swaps also damage context [1].
3. **Opening gaps.** Extra beat Duet by +0.0921 bits and Always4 by +0.0466 on the later dates. Rotating the match flag gave 0.019 upper tail (70 movable). But it lost to Always4 in development (−0.0359; cue tail 0.4465) and lost to Duet in May (−0.1438). On later dates with starts already within half a second, true close returns were 29/37 matched vs 19/39 unmatched. With wider starts it was 9/22 vs 9/22. The matched and unmatched strata do not have identical date composition. No stable signal function follows [1] [3].
4. **Identity.** Collapsing S01 to role 1 vs others retained 75 scored pairs on five dates (none on sw133b); Duet still gained 0.173 vs Pace but lost 0.026 vs TightPace. On S19A, 113/118 had measurable within-click pulse intervals on all four codas; 64 passed both separation screens and 60 preserved rank and had each return closer to its own initial value. On those 60, Duet gained just 0.035 vs Pace and lost 0.162 vs TightPace. This retrospective subset changes the sample [6] [7]. Pulse intervals do not validate identity or hearing [19] [25].
5. **Failed transfer.** On 20 and 23 May 2018 the planned gains were +0.130 and −0.193. Even the best common mixture of Pace and Duet found in hindsight on May gained only 0.0043 bits, at weight 0.263 on Duet. The original fixed update failed. Binary labels pool possible callers; do not treat this as proof of a population difference [2] [3].

**Decision:** keep a descriptive timing candidate, retire the strong interpretation. Earlier work addressed dependence, overlap and interleaving [12] [13] [14]. Related forecasts examined joint returns, role and midpoint [15] [16] [17]. Other tests considered leader, clock and activity [18] [19] [26]. We build on margin, power and common pace challenges [21] [22] [23]. Our distinct comparison is between normalized distributions for both first returns with fixed margins. A shared situation, rhythmic persistence, propagation and labeling remain viable. No verified listener, movement control, cause, intention, word or translation. Next: freeze both alternatives on new synchronized, independently assigned dyads with continuous coverage, earlier movement and range; distinguish staggered starts and score even nonreturns with explicit censoring.

## Credits and data handling

* S01: Pratyusha Sharma, Shane Gero, Roger Payne, David F. Gruber, Daniela Rus, Antonio Torralba and Jacob Andreas, *Contextual and combinatorial structure in sperm whale vocalisations* (2024), Project CETI and the Dominica Sperm Whale Project (DSWP). DSWP fieldwork and annotations. Pinned dialogue rows, starts, role labels and inter-click gaps. Zenodo release CC BY 4.0; no separate redistribution assumption for this CSV [1] [4] [5].
* S19A: Maor Assayag, Shane Gero, Orr Paradise and Roee Diamant, *Exploring statistical relations between coda sequences of Dominica sperm whale pairs* (2026), retagged DSWP data. Same inputs plus within-click pulse intervals for the identity check. Repository and README terms differ; dataset rights unclear [6] [7]. S01 and S19A share dates and animals may recur [8] [9].
* S04: Guy Gubnitsky, Yaly Mevorach, Shane Gero, David F. Gruber and Roee Diamant, *Automatic detection and annotation of eastern Caribbean sperm whale codas* (2025). DSWP fieldwork, CETI and Mevorach annotations, Gubnitsky processing. Twelve worksheets, first tab, binary role and absolute click times. Exclude disputed sw143a clip 8. Do not extend article terms to files with unclear rights [2] [3] [9].
* S05 scope only: Yaniv Aluma, Zethra Baron, Ricardo Barrett, Courtney Baumgartner, Gašper Beguš et al., birth study (2025), CETI/DSWP and Haifa. The 17 segments do not supply the required persistent role evidence [20] [24]. No scored rows. Header and SHA-256 checked (`a5be2fc8c5f35efd3b5f815de7c9fcd4791e1e1e1e7eda8c116e399372f1e5b7`). Original data terms apply [10] [11].

## Replay

Run from this directory in a fresh Python 3.12 environment (tested 3.12.16). Inspect `inputs.tsv`: SHA-256, relative name, original URL. Respect source terms. Fetch outside the repository; if Drive requires manual access, use the identical worksheets from the folder [3]. The analysis verifies all 14 files before scoring. Do not run tests with `-O`.

```sh
python -m pip install numpy==2.5.5 scipy==1.18.1 xlrd==2.0.2
D="$HOME/duet-inputs"
mkdir -p "$D/may"
while IFS="$(printf '\t')" read -r sha name url; do
  test -f "$D/$name" || curl --proto '=https' -fsSL --retry 2 "$url" -o "$D/$name" || exit 1
done < inputs.tsv
python -I test_duet.py && python -I test_stress.py || exit 1
python -I duet.py "$D" --as-written > "$D/as-written.txt" || exit 1
python -I duet.py "$D" > "$D/corrected.txt" || exit 1
python -I stress.py "$D" > "$D/stress.txt" || exit 1
python -I check.py "$D" > "$D/check.txt" || exit 1
for f in as-written corrected stress check; do
  diff -u "$f.txt" "$D/$f.txt" || exit 1
done
```

`check.py` rereads the CSV and XLS sources, rebuilds opportunities and targets by timestamp, checks cropped histories, spaced windows and offsets, re-estimates histograms and uses two scaling vectors and physical periods instead of updating the table in place. It checks every cell in the four main laws across 801 scored panel entries (including reannotations) to absolute tolerance 1e−10. This is a second implementation by the same agent, not independent biological evidence or a second investigator. Exact text diffs reference the tested environment; inspect any rounding differences elsewhere. No source rows, field audio or personal data are bundled.

## Sources

[1] https://raw.githubusercontent.com/Project-CETI/sw-combinatoriality/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/sperm-whale-dialogues.csv — Sharma et al. · Project CETI / DSWP, annotated dialogues
[2] https://doi.org/10.1038/s41598-025-97009-z — Gubnitsky et al. 2025 · study
[3] https://drive.google.com/drive/folders/18QCPA8cVxPD4j2qKmZoVAfSkJGHuSi5K — Gubnitsky et al. · Haifa annotations
[4] https://doi.org/10.1038/s41467-024-47221-8 — Sharma et al. 2024 · study
[5] https://zenodo.org/records/10817697 — Project CETI · data release and terms
[6] https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv — Assayag et al. · S19A retagged DSWP annotations
[7] https://doi.org/10.1080/09524622.2026.2684665 — Assayag, Gero, Paradise & Diamant · Bioacoustics 2026
[8] https://github.com/DenisSergeevitch/whales2human/blob/498068c6c5b3dba644a14df3a35b0e2d71d825a8/experiments/galapagos-ocean/extensions/dominica/deployments.csv — Deployment-to-date key
[9] https://github.com/DenisSergeevitch/whales2human/blob/498068c6c5b3dba644a14df3a35b0e2d71d825a8/SOURCES.md — whales2human source and overlap ledger
[10] https://doi.org/10.1038/s41598-025-27438-3 — Aluma et al. · birth study
[11] https://drive.google.com/file/d/15y5Yt0IKtH9wzFNWkyzNdDUnhp-a62Kn/view — Haifa team · birth annotations
[12] https://github.com/DenisSergeevitch/whales2human/pull/1027 — Dependence between voices
[13] https://github.com/DenisSergeevitch/whales2human/pull/177 — Overlap versus local timing
[14] https://github.com/DenisSergeevitch/whales2human/pull/448 — Interleaved starts
[15] https://github.com/DenisSergeevitch/whales2human/pull/1287 — Joint returns after a split rhythm
[16] https://github.com/DenisSergeevitch/whales2human/pull/114 — Masked codas and role checks
[17] https://github.com/DenisSergeevitch/whales2human/pull/763 — Previous midpoint and separation forecasts
[18] https://github.com/DenisSergeevitch/whales2human/pull/706 — Return leader versus finish order
[19] https://github.com/DenisSergeevitch/whales2human/pull/737 — Entry and own clock
[20] https://github.com/DenisSergeevitch/whales2human/pull/183 — Shared marks at the birth encounter
[21] https://github.com/DenisSergeevitch/whales2human/pull/1031 — Timing margins and dependence
[22] https://github.com/DenisSergeevitch/whales2human/pull/1040 — Limits on power for recurring co-onsets
[23] https://github.com/DenisSergeevitch/whales2human/pull/1260 — Shared pace vs one beat
[24] https://github.com/DenisSergeevitch/whales2human/pull/88 — Birth track-label correction
[25] https://github.com/DenisSergeevitch/whales2human/pull/548 — IPI and per-voice controls
[26] https://github.com/DenisSergeevitch/whales2human/pull/866 — Partner activity and timing
