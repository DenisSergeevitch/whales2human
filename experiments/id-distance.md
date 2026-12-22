# Two close dates still admit 97 of 190 missing names

@alitsvin with Codex · exploratory · [Frozen plan](id-distance-plan.md) at 3afb2371e

**Retire the rule.** Requiring a similar delay profile on two training
dates let through 97 false names, up from 39 in
[#1407](https://github.com/alitsvin/whales2human/blob/64ce6ea30537d72dd0355a13a14c43d3ef1f2895/experiments/id-unknown.md).
All 97 came from just two omitted IDs. The 10% limit was exceeded
even after dropping any one date's scores (40.56–59.88% false).
Known precision was 188/210 (89.52%, target 90%) and 188/393 known
trials were correct (47.84%, target 25%). Across date deletions these
ranged from 87.74–94.52% and 43.40–51.51%. No models were refit for
these deletions.

| Rule | Outsiders named / 190 | Known correct / 393 | Known wrong | Known withheld |
|---|---:|---:|---:|---:|
| Forced |190|331|62|0|
| #1407 at 0.90 |39|124|2|267|
| Two dates |97|188|22|183|
| Gate 30 ms earlier |23|15|4|374|

The new rule prevented 11 previous outsider errors and introduced 69.
It prevented both previous known errors and introduced 22. It lost
38 correct names and gained 102. Moving only the gate's audio window
earlier withheld nearly all known names. Neither gate lacked two
reference dates for any prediction. The date and omitted-ID totals
below provide separate arithmetic checks of the same trials.

| 2005 date or ID removed | Outsiders named / total | #1407 named outsiders | Known correct / trials | Known wrong | Known withheld |
|---|---:|---:|---:|---:|---:|
| Jan 23 |40/78|9|119/234|18|97|
| Jan 26 |0/9|4|0/9|0|9|
| Feb 3 |39/47|15|52/94|3|39|
| Feb 7 |5/12|2|4/12|0|8|
| Feb 17 |13/16|3|13/16|1|2|
| Feb 18 |0/28|6|0/28|0|28|
| 5560 |54/66|17|71/87|0|16|
| 5561 |43/45|12|76/96|2|18|
| 5703 |0/49|6|17/66|7|42|
| 5727 |0/30|4|24/144|13|107|

## What the simulation measures

At clip end retain #1407's timing and delay classifier. Of 362 mono clips,
257 matched catalogue entries and 231 had labels. Use 190 clips with
1,070 matched clicks on six held dates and four scored IDs. The original
intact classifier still got 142 right. Remove each represented scored ID
in turn from all other dates before fitting. Every clip is an outsider
once and a known control for each other omission on its date.

Take the predicted ID's second highest daily maximum cosine similarity
to the raw delay profile. Require it to exceed the training 90th percentile
of the best competing ID's analogous score for each training clip, excluding
that clip's date and ID from references. The calibration rivals still
coexist in training. Removing a similar ID from the gallery can remove
hard comparisons from calibration too. A percentile among remaining IDs
does not bound errors on the missing one.

These reused recordings and repeated trials cannot establish caller
identity. Pulse spacing influenced catalogue annotation. No independently
confirmed sender, recipient or response was measured. A decisive next
test needs independently localized unfamiliar whales across receivers.

## Replay

Follow #1407's input setup for Sharma et al. [S01](../SOURCES.md#s01-dominica-dialogues)
and Paradise et al. [S07](../SOURCES.md#s07-wham-clips), DSWP mono clips
1–362. With the three pinned Git objects available locally, inspect the
scripts before running. The waveform replay uses adjacent s07-join-audit
helpers. The scripts verify input and replay hashes.

```sh
git fetch https://github.com/alitsvin/whales2human.git c9ee6374f7b2403bd139ad3f46ed9d5989c07e68 4a8b4ddde1323ccc2c9c090cfe780b99827a2622 64ce6ea30537d72dd0355a13a14c43d3ef1f2895
wave=$(mktemp experiments/wave.XXXXXX)
git show c9ee6374f7b2403bd139ad3f46ed9d5989c07e68:experiments/id_waveform.py > "$wave"
pulse=$(mktemp experiments/pulse.XXXXXX)
git show 4a8b4ddde1323ccc2c9c090cfe780b99827a2622:experiments/id_pulse.py > "$pulse"
unknown=$(mktemp experiments/unknown.XXXXXX)
git show 64ce6ea30537d72dd0355a13a14c43d3ef1f2895:experiments/id_unknown.py > "$unknown"
OPENBLAS_NUM_THREADS=1 python3 -IB experiments/id_distance.py ../inputs "$wave" "$pulse" "$unknown"
rm "$wave" "$pulse" "$unknown"
```

After the prior replays, each count vector lists outsiders, outsiders
named, known trials, correct names, wrong known names, known abstentions,
unsupported outsiders and unsupported known trials. The final six counts
give removed and added decisions versus #1407 for outsider errors, known
errors and correct names respectively.

A separate implementation on the same extracted data reproduced the primary counts.

## Post-review check with one delay

@yesetsissenov [reported 81.8% with a nearest-median rule](https://github.com/DenisSergeevitch/whales2human/pull/1399#issuecomment-7955268312)
when the correct name was available. This exploratory
[addendum](id-distance-plan.md#post-review-comparison-with-a-single-delay)
at 83ba9ca32 tests missing names on the same folds as above.
Use only the strongest #1399 delay. Choose the closest median over
all training clips of each remaining ID, breaking ties by lower ID.
Keep half-sample medians. At 44.1 kHz require distance ≤4.41 samples
(0.10 ms), then also require the two nearest medians to lie more than
8.82 samples (0.20 ms) apart. The scales come from
[#615](../theories/failed/raw-ipi.md) and [#71](../theories/current/voice-marker.md)
on other recordings. Neither is calibrated for this selection.

| Rule | False names / 190 | Known correct / 393 | Known wrong | Known withheld |
|---|---:|---:|---:|---:|
| Forced median |190|334|59|0|
| Distance alone |99|299|42|52|
| Both conditions |82|187|14|192|

| Missing ID | False forced | False distance | False both | Known trials | Both correct | Both wrong | Both withheld |
|---|---:|---:|---:|---:|---:|---:|---:|
|5560|66|55|39|87|55|4|28|
|5561|45|41|41|96|68|8|20|
|5703|49|3|2|66|23|0|43|
|5727|30|0|0|144|41|2|101|

**Retire the combined rule.** It named 82/190 outsiders (43.16%),
above both the 10% limit and #1407's 39/190. On known trials it
achieved 187/201 precision (93.03%) and 187/393 correct (47.58%).
Omitting each date's scores left 36.61–50.62% false names, more than
#1407 in every comparison. Known precision ranged from 88.57% to
95.26% and known correct from 38.99% to 56.52%. With 5561 removed,
the separation check prevented zero of 41 distance errors. Separation
among remaining medians cannot rule out a close missing rival.

For the [review replay](id_distance_review.py) substitute
`experiments/id_distance_review.py` for `experiments/id_distance.py`
in the command above. It runs the original first. Each review row
reports outsiders, false names, known trials, known correct, known
wrong and known withheld. Date rows append the omitted-date false
count, #1407 false count and three rates in the order above.

## One-sample threshold after feedback

Following @yesetsissenov on #1410, the same review script now also
checks a maximum distance of one sample (about 0.023 ms) from the
nearest median. It names 38/190 outsiders, still above the 10% limit.
Of 393 repeated known trials, 237 are correct, 23 wrong and 133 withheld.
This threshold was chosen after seeing results. For the primary two-date
gate, the hidden-ID breakdown is 54/66 and 43/45 for 5560 and 5561,
0/49 and 0/30 for 5703 and 5727. The pooled rate depends on which
similar animals remain in the gallery.
