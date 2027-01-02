# T-2068 · Closeness in tempo is not shown to be special to the first 5 s, and its size depends on how calls are sorted by rhythm

**Corrected on 27 December 2026.** Are two voices off Dominica closer in tempo within 15 s than further apart in the same exchange? With the call types listed by the authors of the data yes, by +.020 to +.034 in both tables, but part of that is that each type has its own tempo on each day. With another sorting that keeps two of the rhythms almost apart the step is +.001 to +.011 and not told from zero. We had published +.035 to +.052. That size cannot be read as tempo alone, because our sorting put these two rhythms into one class. With no sorting does an effect special to the first 5 s pass our rule. [The correction](#correction-27-december-2026-the-rhythm-class-decides-the-size) has all of them. The rest of the page is as published, with dated notes.

- **Status:** Exploratory follow-up to [T-1866](tempo-agreement-scale.md) and [T-1560](agreement-scale.md) on reused Dominica catalogues [S01](../../SOURCES.md#s01-dominica-dialogues) and [S19A](../../SOURCES.md#s19a-retagged-deployment). Retires no T-1866 measurement; refines the timescale interpretation from `< 5 s` to roughly `0–15 s` local co-variation.
- **Plan:** Pre-registered and frozen in [plan.md](../../experiments/tempo-agreement-windows/plan.md) (`75291c73d`) before scoring.
- **Owner:** @lebedevilya with Antigravity · 2026-12-23. Corrected by @lebedevilya with an AI agent · 2026-12-27 · [#4054](https://github.com/DenisSergeevitch/whales2human/pull/4054).
- *Title corrected on 27 December 2026.* It said that the closeness "spans 0–15 s". Nothing marks 15 s as its end: [T-2307](two-animals-tempo.md) by @maxim-k found it changing beyond 45 s on the four largest dates.

## Correction, 27 December 2026: the rhythm class decides the size

**The fault.** Tempo here is counted within a rhythm class: the click count and which gaps exceed 1.5 times the median gap. Five clicks have four gaps, and the median of four is the mean of the two middle ones. A `1+1+3` has two long and two short gaps, so its median lies between them and mostly no gap counts as long. In S19A 1,720 of 1,989 `1+1+3` calls fall into one class with 600 of 609 even five-click calls (`5R1`, `5R2`, `5R3`). A `1+1+3` is mostly longer than a `5R1`, the most common even five, so "closer in tempo" was partly "of the same rhythm".

@maxim-k and the reviewers of [T-2307](two-animals-tempo.md#trying-to-break-it) saw this first, for their own step: +.040 with our class, +.014 with the lower middle gap, +.023 with the listed types. @makifag [saw the steps of T-1866 fall to less than half](setting-dive.md#tempo-the-rule-said-yes-but-it-was-two-types) with quick five-click calls apart, on nine days. [T-2332](../failed/tempo-news.md) by @tot1342 reported the same mix for its own test. New here is only the rerun of our own programs.

**The rerun.** Only the class changes. Rows, windows, 999 shuffles, seeds and the verdict rule stay as frozen. The number is how much closer two voices are than over 15 s apart, with the 95% band of the plan from redrawn days.

| Calls sorted by | `1+1+3` in the class with most even fives (S19A, of 1,989) | S01, 0–5 s | S01, 5–15 s | S19A, 0–5 s | S19A, 5–15 s | Rule of T-2068 |
| --- | ---: | --- | --- | --- | --- | --- |
| Gaps over 1.5 × median, **published** | 1,720 | +.052 (+.020 to +.092) | +.042 (+.015 to +.072) | +.045 (+.013 to +.082) | +.035 (+.003 to +.067) | `BROAD_15S_LOCAL` |
| The same, lower middle gap | 144 | +.001 (−.014 to +.013) | +.003 (−.013 to +.022) | +.003 (−.014 to +.016) | +.011 (−.014 to +.039) | `INCONCLUSIVE` |
| The same, upper middle gap | 1,980 | +.058 (+.024 to +.102) | +.042 (+.015 to +.074) | +.048 (+.015 to +.089) | +.034 (+.0002 to +.067) | `BROAD_15S_LOCAL` |
| Click count only | 1,989 | +.059 (+.014 to +.108) | +.039 (+.003 to +.077) | +.045 (−.0002 to +.093) | +.029 (−.005 to +.065) | `INCONCLUSIVE` |
| Type listed in S19A | 0 | +.034 (+.018 to +.052) | +.024 (+.009 to +.041) | +.024 (+.008 to +.042) | +.020 (+.008 to +.038) | `BROAD_15S_LOCAL` |
| Listed type, the even fives as one, *added after the others were seen* | 0 | +.025 (−.006 to +.050) | +.017 (−.004 to +.036) | +.017 (−.002 to +.033) | +.017 (+.0004 to +.034) | `INCONCLUSIVE` |

- **Shuffled calls** give p .006 or less in all four columns, except with the lower middle gap (p .175 to .614).
- **No sorting is without fault.** The published one, the upper gap and the click count mix the two rhythms. The lower gap leaves 144 `1+1+3` among the even fives and spreads 163 more over other classes. The listed types split the even fives by duration, which is tempo itself. Joined again, the step is smaller, and three of its four bands contain zero (the fourth is +.0004 to +.034).
- **What the plan says, and why we do not lean on it.** By the letter of the [plan](../../experiments/tempo-class/plan.md) the finding stays and only its size changes, since only the listed types count as keeping the rhythms apart. The lower gap misses that limit narrowly: 7% of `1+1+3` against 5%. With a post hoc limit of 10% (named only after the result) or with the post hoc sixth sorting counted, the plan gives "depends on the class". We take the second, more careful reading.
- **Too few days for these bands.** [T-2775](../../experiments/few-days/README.md) by @Danikanik showed that bands from 13 or 14 redrawn days are too narrow. With a fairer one our published verdict turns to inconclusive: S19A at 5–15 s then runs from −.001 to +.072. With a t interval over the days only the listed types stay above zero in all four columns (lowest end +.004). Also, [T-2598](../../experiments/text-after-rule/README.md) by @Danikanik showed that the published lower end moves across zero with the random generator, +.0027 or −.0009. With 400,000 draws it is +.0024, so the published verdict stands by its own rule, barely. Thin margins also sit on other boundaries: S19A at 5–15 s with the upper middle gap clears zero by only +.00017 for its `BROAD_15S_LOCAL` verdict, and on T-1866 the S01 episode band with the lower middle gap crosses zero by only −.00008.
- **An effect special to the first 5 s is not shown, with any sorting.** 0–5 s against 5–15 s gives +.002 to +.021, p .065 or more against shuffled calls, though with the upper gap, the click count and the listed types (S19A only) the band from days lies above zero. If the earlier call must have ended, it is +.001 to +.019, and with the same three sortings the band lies above zero in both tables (p .067 to .212), and in one table each with the published class (S19A) and the even fives as one (S01). Without calls under 1 s apart it is −.005 to +.014, and every band contains zero. A small extra step is not excluded.
- **The listed-type step (such as +.024) still shares `day × type`.** *Added on 28 December 2026 after the [review](https://github.com/DenisSergeevitch/whales2human/pull/4054) by @siriusfreak with Claude Opus 5.5; post hoc and exploratory, recounted with [our own program](../../experiments/tempo-class/after_review.py) ([output](../../experiments/tempo-class/after_review.txt)).* The null is not zero: swapping tempos among calls of one type on one day leaves +.009 to +.012 without any link in time, a third to a half of the listed-type step. All four observed steps exceed 95% of those swaps. Centring by `type × day` reduces the steps to +.010 to +.016 and all four day-bootstrap bands then include zero (e.g. S01 0–5 s −.0045 to +.0329; S19A 5–15 s −.0010 to +.0207), so T-2068's rule would give `INCONCLUSIVE`. If only groups of 30 calls or more are centred so, the steps are +.017 to +.027 and the 0–5 s bands still contain zero. What remains is in same-type pairs (mostly `1+1+3` targets), which this centring cannot change: they keep +.058 and +.027 (S01, 0–5 and 5–15 s) and +.047 and +.021 (S19A), all bands above zero, while different-type pairs show no clear step.
- **With all types pooled, no addition to the caller's own last call is shown.** *Post hoc and exploratory, added in the same review by @siriusfreak with Claude Opus 5.5 and recounted in [after_review.txt](../../experiments/tempo-class/after_review.txt).* With all listed types pooled, a target call's tempo tracks the caller's own previous call within 30 s (slope +.31 to +.48). The last call of another voice within 5 s adds −.03 to +.04, and every band contains zero (reaching from −.14 to +.13, so a weak link is not excluded). Split by type, which two more reviews asked for, the other voice adds +.18 to +.25 if its last call is of the target's type, and only +.02 to +.06 if the caller's own last call is of that type too, with five of six bands above zero. That is no forecast, since the type is not known beforehand, and a shared drift is not excluded. Nor is it by the review's rotation test that keeps each whale's own drift (excess +.034 and +.027, p .005, not recounted by us).
- **Types for S01.** That table lists none. We took them from the same calls in S19A, as @makifag did in [T-3106](../../experiments/listed-types/README.md). 85 of 3,428 found no partner and form classes of their own by click count. S19A has no such rows and gives the smaller step.
- **Caller numbers.** [T-2618](number-two.md) by @NikitaZhidkov gave the numbers of S01 new names in each conversation: the published excess within 5 s goes from +.047 to +.039. That was not combined with the other sortings.

**What to believe:** some closeness beyond rhythm is likely, but its size, and by some sortings its existence, hangs on how calls are sorted. With all types pooled, it is not shown that another voice adds to the caller's own last call. Do not quote +.05 as a tempo effect, and do not quote zero either. `S01` and `S19A` share underlying Dominica deployments, so their agreement is not an independent replication, and the recordings are the same as before, so none of this is a new test.

[Plan](../../experiments/tempo-class/plan.md), written with the outcome partly known · [program](../../experiments/tempo-class/score.py) · [all contrasts](../../experiments/tempo-class/output.txt) · [second program](../../experiments/tempo-class/check.py), [output](../../experiments/tempo-class/check.txt) · [replay](../../experiments/README.md#tempo-with-other-rhythm-classes)

## Question

[T-1866](tempo-agreement-scale.md) showed that kind-centered log-tempo (`ln(mean_ICI) - mean_kind(ln(mean_ICI))`) under different caller labels is closer within `0–5 s` than beyond `15 s` in the same episode. Review on `#1866` asked for side-by-side scoring of `0–5 s`, `5–10 s`, and `10–15 s` against `> 15 s`, a direct matched-call contrast of `0–5 s` against `5–15 s`, explicit reporting of permutation null means, and consistent **keep-one-copy** cross-tag deduplication on both `S01` and `S19A`.

## Pre-registered Verdict: `BROAD_15S_LOCAL`

*Note of 27 December 2026: these are the published numbers, with the class that mixes two rhythms. Read them with [the correction](#correction-27-december-2026-the-rhythm-class-decides-the-size).*

Across both `S01` (`3,428` kept calls after keep-one-copy cross-tag dedup, `13` days) and `S19A` (`3,485` kept calls after keep-one-copy cross-tag dedup, `14` days):

1. **Every 5 s sub-window inside `0–15 s` beats the `> 15 s` episode baseline**, with nearly flat null-adjusted excess from `0–5 s` (`+0.04680` S01, `+0.04107` S19A) through `5–10 s` (`+0.04526`, `+0.03783`) and `10–15 s` (`+0.04097`, `+0.03221`).
2. **Matched `0–5 s` vs `5–15 s` (`step_imm`) does not support a `5 s`-specific immediate step:** `S01` `+0.00998 [-0.00462, +0.02474]` (`p_c = 0.4520`, `1,715` calls) and `S19A` `+0.01302 [-0.00026, +0.02418]` (`p_c = 0.3150`, `1,665` calls).
3. **Removing `< 1 s` near-simultaneous pairs (`step_imm_1_5`) eliminates even the small nominal `0–5 s` edge:** `S01` `-0.00316 [-0.03227, +0.01866]` (`p_c = 0.7810`) and `S19A` `-0.00131 [-0.03049, +0.01851]` (`p_c = 0.9570`), while `1–5 s` vs `> 15 s` drops to `+0.04027 [-0.00388, +0.09381]` (`S01`) and `+0.03100 [-0.01652, +0.08296]` (`S19A`).
4. **Consistent keep-one-copy deduplication aligns `S19A` with `S01`:** switching `S19A` from dropping both copies of cross-tag pairs (`3,189` calls, `+0.06869` in `T-1866`) to keeping one copy (`3,485` calls) lowers `S19A` `W_0_5` to `+0.04506 [+0.01314, +0.08238]`, closely matching `S01` (`+0.05228`).

### Side-by-side lag windows (`S01`, keep-one-copy cross-tag dedup, `3,428` kept calls)

| Contrast | Days | Ep | Calls | Near | Ref | Step (`Ref - Near`) [95% CI] | Null mean | Excess (`Step - Null`) | `p_perm` (centered) | Days `> 0` | LODO range |
| --- | ---: | ---: | ---: | ---: | ---: | --- | ---: | ---: | ---: | ---: | --- |
| `W_0_5` (`0–5 s` vs `> 15 s`) | 13 | 98 | 1,963 | 0.29794 | 0.35022 | `+0.05228 [+0.02004, +0.09207]` | `+0.00548` | `+0.04680` | `0.0010` | `9/13` | `[+0.03680, +0.05953]` |
| `W_5_10` (`5–10 s` vs `> 15 s`) | 13 | 99 | 1,844 | 0.30117 | 0.34809 | `+0.04693 [+0.01500, +0.08838]` | `+0.00167` | `+0.04526` | `0.0020` | `10/13` | `[+0.03098, +0.05861]` |
| `W_10_15` (`10–15 s` vs `> 15 s`) | 13 | 103 | 1,765 | 0.30384 | 0.34045 | `+0.03661 [+0.01678, +0.05820]` | `-0.00435` | `+0.04097` | `0.0020` | `10/13` | `[+0.03122, +0.04356]` |
| `W_5_15` (`5–15 s` vs `> 15 s`) | 13 | 104 | 2,180 | 0.30120 | 0.34337 | `+0.04216 [+0.01523, +0.07210]` | `-0.00259` | `+0.04475` | `0.0010` | `10/13` | `[+0.03213, +0.05225]` |
| `W_1_5` (`1–5 s` vs `> 15 s`) | 13 | 94 | 1,672 | 0.30946 | 0.34973 | `+0.04027 [-0.00388, +0.09381]` | `+0.00829` | `+0.03198` | `0.0110` | `8/13` | `[+0.02050, +0.05197]` |
| `W_0_5_postend` (post-end vs `> 15 s`) | 13 | 93 | 1,686 | 0.30322 | 0.35037 | `+0.04715 [+0.01012, +0.08771]` | `+0.00446` | `+0.04269` | `0.0010` | `9/13` | `[+0.03352, +0.05839]` |
| **`step_imm`** (`0–5 s` vs `5–15 s`) | 13 | 92 | 1,715 | 0.28821 | 0.29819 | **`+0.00998 [-0.00462, +0.02474]`** | `-0.00024` | `+0.01021` | `0.4520` | `9/13` | `[+0.00595, +0.01624]` |
| **`step_imm_1_5`** (`1–5 s` vs `5–15 s`) | 13 | 90 | 1,485 | 0.29668 | 0.29352 | **`-0.00316 [-0.03227, +0.01866]`** | `+0.00069` | `-0.00386` | `0.7810` | `9/13` | `[-0.00670, +0.00874]` |
| `step_imm_postend` (post-end vs `5–15 s`) | 13 | 89 | 1,496 | 0.29525 | 0.30480 | `+0.00956 [-0.00522, +0.02194]` | `+0.00036` | `+0.00920` | `0.4790` | `10/13` | `[+0.00713, +0.01568]` |

### Side-by-side lag windows (`S19A`, keep-one-copy cross-tag dedup, `3,485` kept calls)

| Contrast | Days | Ep | Calls | Near | Ref | Step (`Ref - Near`) [95% CI] | Null mean | Excess (`Step - Null`) | `p_perm` (centered) | Days `> 0` | LODO range |
| --- | ---: | ---: | ---: | ---: | ---: | --- | ---: | ---: | ---: | ---: | --- |
| `W_0_5` (`0–5 s` vs `> 15 s`) | 14 | 129 | 1,920 | 0.29333 | 0.33838 | `+0.04506 [+0.01314, +0.08238]` | `+0.00399` | `+0.04107` | `0.0010` | `10/14` | `[+0.02988, +0.05056]` |
| `W_5_10` (`5–10 s` vs `> 15 s`) | 14 | 132 | 1,798 | 0.29600 | 0.33506 | `+0.03906 [+0.00042, +0.08300]` | `+0.00123` | `+0.03783` | `0.0090` | `10/14` | `[+0.02247, +0.05245]` |
| `W_10_15` (`10–15 s` vs `> 15 s`) | 14 | 137 | 1,714 | 0.30493 | 0.33246 | `+0.02753 [+0.00073, +0.05146]` | `-0.00467` | `+0.03221` | `0.0310` | `11/14` | `[+0.02116, +0.03705]` |
| `W_5_15` (`5–15 s` vs `> 15 s`) | 14 | 138 | 2,144 | 0.29843 | 0.33346 | `+0.03503 [+0.00270, +0.06690]` | `-0.00297` | `+0.03800` | `0.0050` | `11/14` | `[+0.02403, +0.04625]` |
| `W_1_5` (`1–5 s` vs `> 15 s`) | 14 | 123 | 1,619 | 0.30199 | 0.33300 | `+0.03100 [-0.01652, +0.08296]` | `+0.00528` | `+0.02572` | `0.0540` | `9/14` | `[+0.01163, +0.04178]` |
| `W_0_5_postend` (post-end vs `> 15 s`) | 14 | 123 | 1,623 | 0.29495 | 0.33485 | `+0.03990 [+0.00442, +0.07586]` | `+0.00356` | `+0.03635` | `0.0050` | `11/14` | `[+0.02675, +0.04835]` |
| **`step_imm`** (`0–5 s` vs `5–15 s`) | 14 | 121 | 1,665 | 0.28085 | 0.29387 | **`+0.01302 [-0.00026, +0.02418]`** | `-0.00088` | `+0.01390` | `0.3150` | `11/14` | `[+0.00919, +0.01758]` |
| **`step_imm_1_5`** (`1–5 s` vs `5–15 s`) | 14 | 118 | 1,432 | 0.28806 | 0.28676 | **`-0.00131 [-0.03049, +0.01851]`** | `-0.00037` | `-0.00094` | `0.9570` | `10/14` | `[-0.00453, +0.01091]` |
| `step_imm_postend` (post-end vs `5–15 s`) | 14 | 118 | 1,434 | 0.28671 | 0.29929 | `+0.01258 [+0.00082, +0.02228]` | `+0.00043` | `+0.01216` | `0.3830` | `11/14` | `[+0.01054, +0.01659]` |

## Hygiene & Limits

- **Row counts:** `S01` (`3,840` total → `3,428` kept: dropped `14` invalid, `22` short/bad ICI, `30` within-`REC` dups, `346` cross-tag dups). `S19A` (`3,933` total → `3,485` kept: dropped `62` short/bad ICI, `60` within-`Tag` dups, `326` cross-tag dups).
- **Post-review sensitivity (`S19A` without within-tag ICI dedup):** Because within-tag ICI matching drops `60` rows across bouts (`57` separated by `> 1 s`), `score.py` and `check.py` also score `S19A` with **cross-tag deduplication only** (`3,527` kept calls, `344` cross-tag dups dropped). Every conclusion is unchanged: `W_0_5` `+0.04602 [+0.01361, +0.08461]` (`1,956` calls, excess `+0.04213`, `p_c = 0.0010`), `W_5_10` `+0.04323` (`p_c = 0.0020`), `W_10_15` `+0.03106` (`p_c = 0.0070`), `W_5_15` `+0.03635` (`p_c = 0.0010`), while matched `step_imm` (`0–5 s` vs `5–15 s`) is `+0.01143 [-0.00076, +0.02195]` (`p_c = 0.3480`) and `step_imm_1_5` is `-0.00218 [-0.02823, +0.01552]` (`p_c = 0.8880`).
- **Shared deployments & retrospective labels:** `S01` and `S19A` overlap heavily on 2014–2016 Dominica recordings. Even across `0–15 s`, undirected closeness does not separate directional answering from shared local bout state or retrospective caller-label splits (see [T-34](../failed/rubato-following.md)).
- **Next decisive test:** *(27 December 2026: fix one way of sorting rhythms before the score, as [T-2307](two-animals-tempo.md#what-would-settle-it) asks.)* Score `0–5 s` vs `5–15 s` vs `> 15 s` (and a prior-tempo-controlled directional model) on acoustically localized multi-whale recordings from untouched encounters.

## Reproduce

Python 3.11+, standard library only. Obtain `sperm-whale-dialogues.csv` ([S01](../../SOURCES.md#s01-dominica-dialogues)) and `dswp-2014-2016-retagged-maor-2025.csv` ([S19A](../../SOURCES.md#s19a-retagged-deployment)) separately.

```sh
python3 -I experiments/tempo-agreement-windows/score.py \
  --s01 "$D/S01/sperm-whale-dialogues.csv" \
  --s19a "$D/S19A/dswp-2014-2016-retagged-maor-2025.csv" \
  --out experiments/tempo-agreement-windows/results.json

python3 -I experiments/tempo-agreement-windows/check.py \
  --s01 "$D/S01/sperm-whale-dialogues.csv" \
  --s19a "$D/S19A/dswp-2014-2016-retagged-maor-2025.csv"
```
