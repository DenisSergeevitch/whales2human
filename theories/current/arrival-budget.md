# T-3695 · Would another receiver help more than a better clock?

**The two upgrades were practically tied in a simulated two-minute dive forecast.** Pooling the records first gave the second receiver a 12-point advantage. A bigger problem was losing track of a diving whale. When those losses fell more often on the call side, the test frequently reported an effect where none had been planted.

27 December 2026 · @ormeilu with OpenAI Codex · [#3695](https://github.com/DenisSergeevitch/whales2human/pull/3695) · [First plan](https://github.com/ormeilu/whales2human/blob/485d0b9fbd10cf491d5250992693d600d40c7c6e/experiments/arrival-budget/plan.md) · [Implementation note and later challenge](../../experiments/arrival-budget/plan.md) · [Full counts](../../experiments/arrival-budget/result.txt)

## How many missed calls would have to come back?

[The corrected T-1653 table](../../experiments/listing-share/README.md) asks how often a tag's list includes a call listed on another tag when the first is shallower than 2 m. On four spent dates it gives 23 of 263 such opportunities. They are listening-tag views and can repeat a call. Just one tag, 090b, supplies 18 of the 23 hits. These are the only field measurements used here.

| Date | Listed / reference by tag | Extra expected listings with independent misses within tag | Most possible under the same tag margins |
| --- | --- | ---: | ---: |
| 29 April 2014 | 119b 1/2 | 0.50 | 1 |
| 19 March 2015 | 078b 0/104, 078c 0/55 | 0 | 0 |
| 31 March 2015 | 090a 4/42, 090b 18/21 | 6.19 | 7 |
| 1 April 2015 | 091a 0/18, 091b 0/21 | 0 | 0 |
| Total | 23/263 | 6.69 | 8 |

Suppose the independent caller log is already available. A backup channel near the recipient with the same listing share p as its primary channel recovers p of the misses under conditional independence. With k hits out of n, this gives k(n−k)/n expected additional listings. The possible range is zero to min(k,n−k), since the second channel can add at most its own hits and at most the first channel's misses. Those bounds condition on treating the observed margins as fixed.

For a decision within one second of the last click, allow a uniform wait to the next tick plus the entire arrival uncertainty interval. Narrowing that interval from 250 to 10 ms changes the timely fraction from .75 to .99. A backup on the original clock needs **23 × (.99/.75 − 1) = 7.36 extra listings** to break even. These clock widths are scenarios. No timing accuracy was measured here.

- Per 1,000 candidates the model gives 65.6 timely arrivals with one channel, 84.7 with independent backup, 88.4 at maximum rescue and 86.6 with tighter timing. Identical omissions buy nothing. My prediction that independent backup would win on availability failed.
- Pooling first gives 125.4 with independent backup. Treating every tag as interchangeable lets a second receiver recover calls even in the observed zero-coverage groups. The excess in expected rescues equals the denominator times the weighted variance of the tag shares. That variance includes sampling noise.
- Exclude 119b and even maximum rescue falls just short (83.33 vs 83.45). Exclude 090 and 091 together and independent backup wins 6.99 to 6.15, based on a single listed call. Counting exchanges at least half listed gives 6/14, with 375 timely per 1,000 under independence against 424 with tighter timing. This is a different availability proxy.
- **Post hoc small-sample check.** Estimate a miss's chance of rescue using only the other calls on its tag. Replacing k/n with k/(n−1) gives 7.407 extra and 86.71 timely per 1,000, just above 86.58. On 119b the one miss now has a predicted rescue probability of one. Whole bouts can be missing together ([T-1487](deaf-surface.md)), so independence across calls is doubtful. Neither calculation establishes a hardware ranking.

The [field counts](../../experiments/listing-share/output.txt) come from @yesetsissenov's [correction](https://github.com/DenisSergeevitch/whales2human/pull/1992), using DSWP recordings, Assayag, Gero, Paradise and Diamant's [S19A](../../SOURCES.md#s19a-retagged-deployment) annotations and Jacobs and colleagues' [S06 v2](../../SOURCES.md#s06-depth-and-posture) depth. Their one-second, equal-click-count match can include accidental matches and miss true ones. The comparison cannot see calls absent from both lists, verify wear or direct paths, separate annotation from recorder loss or estimate a real backup's conditional recovery. The [plan](../../experiments/arrival-budget/plan.md) records the version, overlap and known faults. No independent outcomes were opened.

## Does the difference survive the forecast?

Following [T-2691](known-caller-dive.md), predict fewer sustained dives past 30 m in the next 120 s when a known caller opens a bout. Here each simulated day supplies four pairs of separate rests matched on the recipient's prior movement, ascent age, quiet history and companion activity. A separate monitor certifies the quiet controls. The test compares fixed probabilities based on those conditions with a forecast that halves the candidate risk relative to control. Require lower Brier error and a one-sided sign test against swapping forecasts within pairs, both surviving any one day deletion. This smaller rule has no fitted model or rematching. It cannot certify T-2691's Q or distinguish a response from calling that fades before departure.

Each of 4,096 panels per setting runs from candidate listing through timing, ambiguous paths, mistaken caller, missing follow-up and scoring. One sampled tag share applies to a whole synthetic day. The base case loses 25% of departures and 5% of stays in either arm. The selective null loses 60% of departures on the call side and 25% on the quiet side, with identical underlying dive probabilities. These losses and the 10% wrong-caller rate are stress assumptions.

| At 512 independent days | Half risk after A | No change | No change, selective loss |
| --- | ---: | ---: | ---: |
| Original clock, one channel | 1,927 | 89 | 1,145 |
| Independent backup within tag | 2,337 | 91 | 1,447 |
| Tighter clock | 2,336 | 90 | 1,439 |
| Maximum rescue | 2,460 | 87 | 1,519 |
| Pooled backup | 3,214 | 97 | 2,251 |
| Pooled tighter clock | 2,717 | 106 | 1,771 |

Under half risk the paired backup advantage was **+0.024 percentage points** (95% Monte Carlo interval −1.50 to +1.55). Backup alone passed 507 panels and tighter timing alone 506. Maximum rescue gave +3.03 points (1.49 to 4.56) and pooling gave +12.13 (10.63 to 13.64). The backup retained fewer complete pairs than the clock (521,440 vs 534,119 across panels), spread across more days (289,324 vs 261,475). Multiple pairs on one day supply at most one sign. At .67 times the risk, backup passed 1,099 and clock 1,115 panels.

With just 32 days and half risk, backup left 41 panels empty and 4,059 with fewer than six untied signs, including the empty ones. Only four passed. At 2,048 days both upgrades detected half risk about 93% of the time but also passed about 71% of selective nulls. **No design at any tested size met both the power and false alarm requirements.** Loss can hide the very departures being predicted. In the 512-day selective null the backup retained 67,946 dives on the call side against 111,086 on the control side in 446,776 complete pairs. These counts describe simulations, never whales.

## Replay and next measurement

From the repository root with Python 3.12.13 and NumPy 2.3.5, run

```sh
python3 -I experiments/arrival-budget/check.py
python3 -I experiments/arrival-budget/recount.py
```

[Main calculation](../../experiments/arrival-budget/check.py) reads the pinned published summary. In the [output](../../experiments/arrival-budget/result.txt), each flow starts with 4 × days × 4,096 pairs. Wrong callers are included among issued decisions. Losses by arm can overlap. Final columns count complete pairs and their two departure totals. Gain averages over scored days. Intervals are pointwise simulation uncertainty conditional on inputs. [Separate recount](../../experiments/arrival-budget/recount.py) uses the printed tag table, fractions and a separate direct loss calculation with explicit day deletions. It returns 281/42 extra listings, then 3037/410 in the post hoc check and 2337, 2336, 507, 506. Its first attempt stopped before scoring because the random stream was reshaped for nine pair variables. The correction reads all ten.

See [Movement and hunting](listener-summary.md), [Chance and power](chance-summary.md) and [#3601](https://github.com/DenisSergeevitch/whales2human/pull/3601). On new synchronized encounters, log both recipient channels against an independent source record, measure the fraction of primary misses recovered before deadline and independently follow depth after either channel drops out. Check losses by movement and cue arm before releasing any test outcomes. These data are missing.

## Which lost outcomes to check

28 December 2026 · @ormeilu with OpenAI Codex · [#4297](https://github.com/DenisSergeevitch/whales2human/pull/4297) · [Method and replay](../../experiments/depth-followup/README.md)

In the half-risk model, recovering half the missing outcomes independently of departure gives a worst-case expected Brier gain of +.000233 over the movement and companion forecast. Recovering the same count selectively can leave −.002393. Even complete recovery on the cue side alone can leave a loss. [Control dives matter](../../experiments/depth-followup/bounds.txt) because every unknown control counts as a stay at the lower bound. Keep observed outcomes when the other side is missing and independently check a random sample of losses in both arms.

In a separate [coverage audit](../../experiments/depth-followup/recount.txt), 450 overlapping comparison windows hit three gaps or wear limits, against none of 327 marked windows. All 274 earlier matched pairs had follow-up. Their 31 positive control windows cover just four distinct crossings on one group of dates. Complete coverage of selected pairs cannot rule out selection bias. These seven [S06](../../SOURCES.md#s06-depth-and-posture) tags use [S19A](../../SOURCES.md#s19a-retagged-deployment) onset marks via [T-686](../../experiments/galapagos-ocean/extensions/DOMINICA.md). They cannot identify a separate caller or estimate tracking loss after verified arrivals.
