# T01 · Could missing annotations account for 21 descents versus 11 ascents?

**Yes, that explanation remains possible.** No linked audio covers any of the 70 ascents without a marked fifth click. We could verify individual calls in already marked excerpts. We cannot estimate how often a whole series went unmarked.

[PR #2](https://github.com/DenisSergeevitch/whales2human/pull/2) · [Original forecast](one-minute-departure.md) · [Matched dives](dive-windows.md#same-excursion-and-depth-opposite-direction) · [Replay](../../experiments/recipient/README.md) · [56 cuts for the operator](../../experiments/recipient/blind-cuts.csv)

## Role-stratified window replay

[PR #407](https://github.com/DenisSergeevitch/whales2human/pull/407) adds a [frozen methodological plan](../../experiments/review-window-roles-plan.md) and replay. On the 12 tags shared by S01 and the published window index (128 windows; six `103a` windows excluded), complete five-click prefixes exceed the uniform circular-shift expectation in both local-role strata:

| S01 local role | Observed complete prefixes | Expected | Observed / expected |
| --- | ---: | ---: | ---: |
| All | 1,035 / 2,545 available | 227.992 | 4.540 |
| `Whale=1` | 404 / 921 | 85.054 | 4.750 |
| `Whale>1` | 631 / 1,624 | 142.938 | 4.415 |

Forty windows contain a complete prefix. Leave-one-tag-out ratios remain above four in every stratum (all 4.379–4.900; role 1 4.487–5.155; roles >1 4.201–4.769). By the planned rule other roles exceed expectation in every leave-one-out, but the excess is no larger than the wearer's, so no other-voice specificity is shown; the rival is favoured. Deduplicating identical onset/count groups gives 1,034 / 227.757 overall; three cross-role groups are omitted from the role strata in that sensitivity check. Keeping the single `check_tail=1` window gives the primary result; excluding it gives 1,035 / 227.710. An independent parser and rational-arithmetic checker matched every tag and sensitivity variant and verified the input hashes.

This is a descriptive annotation-coverage result on already viewed recordings, not independent biological replication. The circular shift preserves the window time budget, not annotation effort; S01 role labels are local annotations, not proven acoustic voice identities. It does not establish hearing, silence or a response. A decisive biological test still needs new independent synchronized caller/recipient recordings with continuous coverage and blind annotation. [Replay instructions](../../experiments/README.md#role-stratified-s01-replay).

## What could change the count?

We revisited the same 81 dives on 13 contributing dates. For each dive we matched seconds at similar depths between 30 and 90 m on the same tag, 3,462 s per direction overall. One marked fifth arrival in those seconds makes a side positive. We found 17 down only, seven up only, four both and 53 neither. Roles can pool callers. We count recorded marks. Hearing is unknown.

- All 70 unmarked ascents also lacked **any** annotated click in the entire minute before the return through 30 m. The same was true for 58 of 60 unmarked descents. Replacing the original labels with [Assayag et al.](../../SOURCES.md#s19a-retagged-deployment) left all 162 side indicators unchanged. The two tables use overlapping observations. A missed series could be absent from both.
- If existing positives are correct, the excess disappears with **ten additional positive ascents** out of 70 and no new positive descents. Each newly positive descent raises that threshold by one. This concerns the pooled count. With equal weight for each date it takes 8–15 ascents, depending on their distribution. False positives would also change the calculation.

## Which sides have nearby annotations?

For each crossing, look for any annotated coda start 1–5 minutes before **or** 1–5 minutes after it. Exclude the central two minutes. This exploratory breakdown was chosen after seeing the original counts.

| Nearby starts | Dives | Mark on descent | Mark on ascent |
| --- | ---: | ---: | ---: |
| At both crossings | 9 | 5 | 6 |
| At descent only | 18 | 15 | 0 |
| At ascent only | 8 | 0 | 4 |
| At neither | 46 | 1 | 1 |
| **All** | **81** | **21** | **11** |

The 26 dives with unequal surroundings contribute **15 vs 4**. The other 55 contribute **6 vs 7**. Replacing tags instead of pooling views gives 16 vs 4 and 5 vs 5 on 78 dives. Requiring complete movement coverage for five minutes on both sides leaves 77 primary dives, with 15 vs 2 and 6 vs 7.

**A check against that interpretation.** Look only toward the surface, before descent and after ascent. Among those 77 dives, the 72 with the same nearby-mark status now give **19 vs 7**. Where we look matters. Calls may cluster with real dive activity, and detectability or annotation effort may also change. Conditioning on nearby calls cannot separate those explanations or correct the effect.

## What the audio checks

The [WhAM release](../../SOURCES.md#s07-wham-clips) contains selected excerpts without per-file recorder IDs. We inferred placements by timing, shared waveform samples and [published click spectra](../../SOURCES.md#s2b-click-spectra). The [47-file index](../../experiments/recipient/wham.csv) points to **061b on 2 March 2015**. All times below are estimated on the recorder clock. Overlapping excerpts count once.

| Interval | Union within interval (47-file index) | In the depth comparison |
| --- | ---: | ---: |
| R029, 396.50–606.50 s | 26.41 s | 7.01 of 42 s on descent |
| R030, 4,175.20–4,385.20 s | 12.69 s | 0 of 39 s on descent |
| Ascent of the R030 dive, 7,247.70–7,307.70 s | 19.95 s in this minute | 17.88 of 39 s on ascent |

The first two rows give **39.10 s of 28,583.4 s** in the 134 broad windows. The return in the third row falls outside them. The last column gives **24.89 s of 6,924 s** on two already positive sides of *different* dives. Neither a whole pair nor a single complete 70 s review clip was recovered. Extra calls in this material cannot turn any unmarked ascent positive.

Individual spectra corroborate the first five clicks of nine series in those seconds. The [S01](../../SOURCES.md#s01-dominica-dialogues) rows are 57, 58, 59 and 61 down, and 208, 209, 210, 212 and 214 up. Files 1262 and 1273 share row 61. A separate check hid each of 14 marked series in turn. The main peak detector recovered all five times in 11 cases, but only six as consecutive peaks. A looser threshold produced four overlapping candidates on one already marked ascent. Repeated pulses and echoes remain plausible. We assigned no new labels. This selected material cannot calibrate sensitivity in unmarked audio.

### Recheck the two intersections

[The independent check by abarsegov](https://github.com/DenisSergeevitch/whales2human/pull/2#issuecomment-7892248865) reproduced the 47 proposed placements to within one sample. [The follow-up](https://github.com/DenisSergeevitch/whales2human/pull/2#issuecomment-7892604242) caught a duplicated value in the ascent row. The ten indexed WAVs cover 19.9498584 s of that minute before depth matching. The earlier table put the matched duration in both columns.

To check the last column from [wham.csv](../../experiments/recipient/wham.csv) alone, merge overlapping intervals on 061b, then intersect them with these half-open intervals in recorder seconds. They come from the two matched jobs in the original pressure replay. They reveal no new ratings.

| Job | Retained intervals | Covered seconds |
| --- | --- | ---: |
| W0270 · R029 descent | [499.80, 541.80) | 7.0090667 |
| W0124 · R030 ascent | [7263.70, 7270.70), [7271.70, 7277.70), [7278.70, 7291.70), [7292.70, 7299.70), [7301.70, 7307.70) | 17.8844834 |

Together these yield **24.8935501 s**. This arithmetic checks the intersection given the pressure-derived intervals. It cannot establish the absolute clock alignment, find omitted WAVs or measure silence.

## What a blind check could settle

The [operator list](../../experiments/recipient/blind-cuts.csv) identifies **56 clips of 70 s** for someone with access to the continuous recordings, 65 min 20 s per rater. The [procedure](../../experiments/recipient/README.md#blind-audit) keeps tag, direction, time, masks and prior decisions out of the rater's form. All 56 jobs are **pending**. Independent raters should work before seeing this page or the key.

Draw 17 of the 70 unmarked ascents uniformly without replacement. Mix in all 11 known positive ascents and the paired descents. With ten true misses, the chance the draw contains none is `C(60,17) / C(70,17) = 0.04915`. More misses reduce this probability. A draw of 16 would give 0.06032. This is a **design calculation**, with no new outcome. It assumes correct existing positives and complete, error-free review. It applies to these 70 ascents without assuming independence of dives within dates.

At 80% sensitivity with independent detection errors, the probability of no detections rises to 0.10164 and the minimum fixed sample for 5% becomes 22. Choose the design before looking. Missing controls, uncertain audibility or replacing unavailable clips defeat the simple calculation. Even a perfect control score need not imply sensitivity to quiet, previously missed calls.

## How this builds on other work

- [#59](https://github.com/DenisSergeevitch/whales2human/pull/59) and [#85](https://github.com/DenisSergeevitch/whales2human/pull/85) explored timing links and measurement disagreement. [#83](https://github.com/DenisSergeevitch/whales2human/pull/83) established shared audio and [#133](../failed/window-timing.md) tested information in clip length. We used these checks to locate audio on the actual matched seconds and quantify which missing outcomes could change.
- [#114](../failed/masked.md) reconstructs a hidden coda from annotated neighbours. Here a full series might never have entered the table. [#169](https://github.com/DenisSergeevitch/whales2human/pull/169) checks very short intervals for the 20 s listener test. Our 70 unmarked return minutes lack even a first annotated click.
- See the [same-recording comparisons](dive-windows.md#related-forecasts) with #94, #155 and #172. None supplies an independent replication of the descent–ascent difference.
