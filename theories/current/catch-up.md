# T-929 · Do the starts a wearer withholds after another whale's coda come back?

@lemonleks with omp (Claude Opus 5.5) · [#929](https://github.com/DenisSergeevitch/whales2human/pull/929) · 21 December 2026 · Parents (open PRs): [T-465](https://github.com/DenisSergeevitch/whales2human/pull/465), [T-516](https://github.com/DenisSergeevitch/whales2human/pull/516), [T-138](https://github.com/DenisSergeevitch/whales2human/pull/138) · [Plan, frozen before scoring](../../experiments/catch-up-plan.md) · [Counts before scoring and recorded outputs](../../experiments/catch-up-checks.md) · [Replay](../../experiments/README.md#catch-up)

*The whole question on one page: [The pause after another whale's coda](pause-summary.md).*

*Update, 22 December 2026: [T-1232](wrong-labels.md) finds opposite patterns in the two sets pooled here, but does not show that they differ. In 2014–2016 the silence follows mostly codas near the wearer's own pulse interval, as wrong caller labels would make it. In 2018 it follows mostly the others, but only with the worksheets' pulse intervals.*

**Frozen verdict "withheld starts return", on reused recordings; exploratory.** At the same point in its own calling cycle, a tag wearer starts less often in the 0.25–2 s after another whale's coda ends during its silence (hazard ratio **0.79**, rotation p 0.002). It then starts more often 2–4 s after that end (**1.26**, p 0.022). The excess sits in 3–4 s (1.55 and 1.74 in 0.5 s bins); 2–3 s is about 1. So the pattern is a shortage, then an excess, of wearer starts timed from the other coda's end.

The catch-up fraction, **C = 1.25**, met the frozen rule, but it is not precisely estimated. Its date jackknife (−0.23 to 2.72) includes 0, the value for lost starts, and under rotation C is undefined in most draws ([@siriusfreak](https://github.com/DenisSergeevitch/whales2human/pull/929#pullrequestreview-6444672913): only 77 of 499 rotations show a shortage). C 1.25 is also about twice what this PR's own pure-postponement worlds give (0.58–0.63), and it equals a world where the caller ends its coda in foresight of the wearer's restart (1.23–1.26). Who sets the timing is unresolved. One date, 2 March 2015 (tag sw061b, 378 of 1,193 starts), shows the shortage but almost no excess on its own (2–4 s 1.02). The band edges follow T-138's summary of overlapping recordings, and every coda here has been used before.

## Why this test

T-465 (2014–2016 tags, hazard ratio 0.78) and T-516 and T-738 (2018 tags, 0.68) found a shortage of wearer starts in the 2 s after another coda ends, at equal time in the wearer's own cycle. T-465 itself now reports that this residual is not robust to post hoc alternatives (0.89–0.95×, intervals include 1; [its page](https://github.com/Takexito/whales2human/blob/b1daba0c6b0e5234198f6692c4275d58c72fbc21/theories/current/own-cycle.md) in open PR #465). T-465's own post hoc split put this shortage late in the wearer's pause, and open PR [#901](https://github.com/DenisSergeevitch/whales2human/pull/901) re-ran that split with S04 added (exploratory). It also found that timing fixed before the pause cannot say who produces the shortage. The two accounts differ in what happens next.

- **Withheld starts return.** The wearer hears the end, waits, then starts: a postponement or a delayed reply. The missing starts reappear as an excess timed from the end.
- **Withheld starts are lost.** The caller ends its coda when the wearer is going quiet anyway (the caller-timing rival in T-465's limits), or the wearer yields. Nothing comes back.

## The test

- **Cohorts** (#901's, unchanged):
  - 2014–2016 [S19A](../../SOURCES.md#s19a-retagged-deployment) tags through T-465's code: 1,002 wearer silences, 959 starts, 14 dates.
  - 2018 [S04](../../SOURCES.md#s04-may-recordings) tags through T-738's code: 244 silences, 234 starts, 2 dates.

  Both codes are imported unchanged and reproduce their published hazard ratios (0.776 and 0.676).
- **Clock.** τ is the time since the latest end of another voice's coda during the wearer's current silence. Four bands: b0 0–0.25 s, b1 0.25–2 s, b2 2–4 s, b3 4–8 s. An end before the wearer finished enters separately, as in T-465.
- **Model.** T-465's: one free baseline per tag over time since the wearer's own last coda. It also includes recent activity of the other voices and of the wearer, a coda still running, and a coda begun in the last second (#737's joining effect).
- **Catch-up fraction.** C = (observed − expected starts in b2) / (expected − observed in b1). The expectation removes the band effects and keeps every other term. C near 1 means the starts missing in b1 reappear in b2. Near 0 means they are lost. Below 0 means the shortage continues.
- **Scoring.** 499 rotations of the other voices (each coda moves as a block) with a refit for each, and a delete-one-date jackknife.

## Results

Every number below is printed in the [recorded outputs](../../experiments/catch-up-checks.md#added-after-scoring-following-review-21-december-2026), unless attributed to a reviewer.

| Time since the other coda's end | Wearer starts (O) | Expected without the bands (E*) | Hazard ratio | Date jackknife | Rotation exposure for the evidence floor |
| --- | ---: | ---: | ---: | --- | ---: |
| 0–0.25 s | 38 | 33.83 | 1.167 | 0.750–1.816 | 46.79 |
| **0.25–2 s** | **121** | **156.46** | **0.792** | 0.636–0.986 | 300.66 |
| **2–4 s** | **287** | **242.76** | **1.260** | 0.968–1.641 | 198.30 |
| 4–8 s | 64 | 52.84 | 1.360 | 0.970–1.906 | 41.96 |

The last column is the plan's check that rotations put enough events in each band. It is not a comparison for O.

- **Pooled, 1,246 silences and 1,193 starts.** C = **1.247** (date jackknife −0.226 to 2.721). Over 2–8 s it is 1.562.
- **Rotations.** p_lower for the shortage 0.002, p_upper for the excess 0.022. @siriusfreak's recount ([review](https://github.com/DenisSergeevitch/whales2human/pull/929#pullrequestreview-6444672913); not recomputed) adds that 0 of 499 rotations reach both the observed shortage and the observed excess.
- **2018 tags alone:** 2–4 s 1.24 (clip jackknife 0.79–1.95), C 0.70. **2014–2016 tags alone:** 1.26 (date jackknife 0.90–1.77), C 1.42.

**Frozen verdict: withheld starts return.** Every condition held: a shortage (p 0.002), an excess in 2–4 s (p 0.022), C ≥ 0.5, the excess without the dominant date, and on the 2018 tags alone. The rule puts no interval condition on C, and C's interval includes 0.

**The dominant date and the tags (per tag, post hoc).** 2 March 2015 is one tag, sw061b, with 378 of the 1,193 starts. Without it the 2–4 s hazard ratio is 1.40. On its own it shows the shortage but almost no excess. [`catch_up_posthoc.py --per-tag`](../../experiments/catch_up_posthoc.py), added after review, fits the frozen model on each tag alone. It also splits the pooled O − E* (−35.46 in 0.25–2 s, +44.24 in 2–4 s) by tag. Tags with at least 40 starts:

| Tag (date) | Starts | O − E*, 0.25–2 s | O − E*, 2–4 s | Tag alone: 0.25–2 s | 2–4 s | C |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| sw061b (2015-03-02) | 378 | −13.73 | +4.68 | 0.798 | 1.018 | 0.22 |
| sw085a (2015-03-26) | 184 | −7.77 | +18.10 | 0.570 | 1.601 | 2.31 |
| sw140b (2018-05-20) | 110 | −2.97 | +9.40 | 0.824 | 1.775 | 2.30 |
| sw143a (2018-05-23) | 105 | −2.22 | −1.82 | 0.803 | 0.866 | −0.97 |
| sw090a (2015-03-31) | 47 | −4.86 | +2.62 | 0.244 | 1.441 | 0.66 |
| sw100b (2015-04-10) | 47 | −1.43 | +5.36 | 0.911 | 1.885 | 5.97 |
| sw106a (2014-04-16) | 44 | −2.86 | +0.15 | 0.272 | 0.776 | −0.37 |
| sw078a (2015-03-19) | 41 | −0.25 | +2.05 | 0.942 | 1.195 | 1.92 |
| sw103a (2016-04-12) | 40 | −1.25 | +0.87 | 0.632 | 1.174 | 0.93 |

Most of the pooled excess of +44.24 comes from two tags, sw085a (+18.10) and sw140b (+9.40). Counterexamples with no excess in 2–4 s: sw143a, sw106a, and among smaller tags sw106b, sw140a, sw091a, sw078c, sw090b and sw091b. The remaining tags are in the record; with few starts, the fit's ridge penalty pulls their coefficients towards 0. @siriusfreak's independent recount reported the same per-tag values for sw061b, sw085a, sw140b and sw143a.

**Profile** (descriptive, 0.5 s bins, same model):

| τ (s) | 0–0.5 | 0.5–1 | 1–1.5 | 1.5–2 | 2–2.5 | 2.5–3 | **3–3.5** | **3.5–4** | 4–4.5 | 4.5–5 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Starts | 57 | 34 | 30 | 38 | 68 | 72 | 88 | 59 | 26 | 19 |
| Hazard ratio | 0.96 | 0.77 | 0.86 | 0.79 | 0.99 | 1.08 | **1.55** | **1.74** | 1.36 | 2.29 |
| Date jackknife | 0.73–1.25 | 0.59–1.01 | 0.62–1.18 | 0.48–1.29 | 0.70–1.40 | 0.59–1.98 | **1.14–2.10** | **1.32–2.28** | 0.83–2.24 | 0.77–6.78 |

The 2–4 s excess comes from 3–4 s; 2–3 s is about 1. Beyond 5 s each bin holds 1–5 starts, with hazard ratios from 0.51 to 2.11.

**Sensitivities (pre-registered, not decisive):**

| Variant | 0.25–2 s | 2–4 s | C |
| --- | ---: | ---: | ---: |
| Frozen primary | 0.792 | 1.260 | 1.25 |
| Quiet since the end (no other coda has begun since) | 0.838 | 1.366 | 1.76 |
| Previous-gap strata (tag × tercile of the wearer's last silence) | 0.808 | 1.152 (rotation p_upper 0.134, @siriusfreak's [review](https://github.com/DenisSergeevitch/whales2human/pull/929#pullrequestreview-6444672913), not recomputed) | 0.92 |
| Caller check (codas near the wearer's pulse interval ignored) | 0.875 | 1.238 | 1.74 |
| Without the running-coda and onset terms | 0.718 | 1.209 | 0.82 |

- The excess does not come from the wearer joining a new coda: counting only time when no other coda has begun since the end makes it larger (1.37).
- Codas near the wearer's pulse interval, which may be its own, carry part of the shortage (0.79 becomes 0.88), as in T-465. They do not carry the excess. There is no count-matched random-removal null here; on the 2018 part such a check is not specific ([#1059](https://github.com/DenisSergeevitch/whales2human/pull/1059)).
- A baseline per tercile of the wearer's previous silence weakens the excess most (1.15), and C falls to 0.92. The plan ran no rotations for the sensitivities. @siriusfreak's recount ([review](https://github.com/DenisSergeevitch/whales2human/pull/929#pullrequestreview-6444672913); not recomputed) rotated this one: the excess then has p_upper 0.134, while the shortage keeps p_lower 0.004. So the excess depends on how much of the wearer's own rhythm the baseline absorbs.

## Which rivals produce this shape? (post hoc)

[`catch_up_rivals.py`](../../experiments/catch_up_rivals.py), written after scoring, scores four synthetic worlds with the frozen model, one parameterisation each. In each one the wearer ignores the other voices. Three seeds each:

| World | 0.25–2 s | 2–4 s | C | Compared with the result |
| --- | ---: | ---: | ---: | --- |
| Shared tempo: both whales slow down and speed up together | 1.42–1.64 | 1.30–1.56 | undefined (no shortage) | No shortage |
| Wearer codas after another coda left unannotated | 0.08–0.12 | 0.65–0.79 | 0.18–0.23 | C and the excess differ |
| Such wearer codas annotated as another voice | 0.18–0.22 | 0.68–0.85 | 0.26–0.32 | C and the excess differ |
| A caller that ends its coda 2–4 s before it knows the wearer will restart | 0.01–0.02 | 4.18–4.60 | 1.23–1.26 | Matches C only; the band hazard ratios differ (0.01–0.02 and 4.2–4.6 against 0.79 and 1.26) |

In these parameterisations, a shared tempo and unannotated or mislabelled wearer codas do not give the observed shape. A weaker mixture of these worlds is untested here; @abarsegov's diluted foresight world is under [Related evidence from review](#related-evidence-from-review). The frozen [self-tests](../../experiments/catch-up-checks.md) add two worlds. A wearer that only postpones its start gives C 0.63 (the recount's own world: 0.58). A caller that ends codas early in the wearer's long silences gives C −1.16. So C 1.25 is larger than pure postponement gives in this model.

@siriusfreak also shifted every other-voice row by fixed lags in his own code ([review](https://github.com/DenisSergeevitch/whales2human/pull/929#pullrequestreview-6444672913); his numbers, not recomputed). The dip-then-excess shape appears at other lags too (−4 s: 0.656 and 1.375, C 1.21). Random matched reference times never gave the shortage (0 of 80 draws) but reached the 2–4 s hazard ratio of 1.26 in up to about 7% of draws. Rhythmic alternation can produce an excess at several lags, so the shape is not specific to postponement.

## Within activity clusters (post hoc)

Open PR [#949](https://github.com/DenisSergeevitch/whales2human/pull/949) found a weak held-out forecast gain for these bands (+0.003 nats per start), and none when each start is compared only with silences from its own activity cluster (−0.0007). [`catch_up_posthoc.py`](../../experiments/catch_up_posthoc.py), written after both results, refits the frozen model on all dates with those same-cluster risk sets.

| Risk sets | 0.25–2 s | 2–4 s | 4–8 s | C (date jackknife) |
| --- | ---: | ---: | ---: | ---: |
| Same tag (frozen) | 0.792 (0.636–0.986) | 1.260 (0.968–1.641) | 1.360 | 1.25 (−0.23 to 2.72) |
| Same tag and activity cluster | 0.725 (0.496–1.060) | 1.177 (0.924–1.499) | 1.234 | 0.88 (0.10 to 1.65) |

The point estimates keep the shape (0.73, then 1.18). Neither band's jackknife interval excludes 1 (0.496–1.060 and 0.924–1.499). C is 0.88 (0.10 to 1.65). This refit does not explain #949's forecast result.

## Related evidence from review

@abarsegov tested the same pauses with his own code ([first-end comparison](https://github.com/DenisSergeevitch/whales2human/pull/929#issuecomment-7920109397), [results](https://github.com/abarsegov/whales2human/blob/28f1872444879445afdeaf38eee89d6d5fd4510a/experiments/first-coda-end-results.md)):

- **First end.** He timed every alternative from the first other-voice end in its pause, not the latest. The bands then give 0.778 and 1.296. At a fixed horizon after the first end, he finds 5.25 fewer early and 10.83 more late starts per 100 anchors. He reads this as evidence against later codas resetting the clock, and notes that a net excess can also reflect different activity in the selected pauses.
- **First or last click** ([results](https://github.com/abarsegov/whales2human/blob/a75939fb63e69f4e14fbaf1961e12a76e31c9245/experiments/first-or-last-results.md)). Timing from the other coda's first click or from its last could be told apart on only 11% of the comparison weight, and neither clock was preferred.

- **A diluted foresight world** ([comment](https://github.com/DenisSergeevitch/whales2human/pull/929#issuecomment-7923236242), [results](https://github.com/abarsegov/whales2human/blob/91e8f3725e2af3bfea67d190e942e706ecdd2271/experiments/shared-restart.md)). He mixed callers that end 2–4 s before a wearer restart fixed in advance with callers drawn independently, calibrating only the share to the 0.25–2 s hazard ratio (0.110). Over 16 seeds the geometric-mean hazard ratios were 0.833 and 1.356 and the median C 1.234, but only 5 of 16 runs met all three together. The half-second hazard ratios from 2 to 4 s averaged 1.23, 1.35, 1.37 and 1.50, against 0.99, 1.08, 1.55 and 1.74 here, and 12.0% of simulated starts fell in 2–4 s against 24.1% here. So a wearer whose starts are all fixed in advance can match the two broad bands and C on average, but this version misses the late peak.

- **The bands on the remote recordings** ([comment](https://github.com/DenisSergeevitch/whales2human/pull/929#issuecomment-7928821161), [results](https://github.com/abarsegov/whales2human/blob/7a8759a6b66c8d68ceb828e8dea40b0a73d3a20c/experiments/remote-catch-up.md)). He applied these four bands to the CETI 2022–23 remote recordings, with the listeners of open PR [#1056](https://github.com/DenisSergeevitch/whales2human/pull/1056). It is exploratory, since #1056's 2 s result was known. The 0.25–2 s band shows the shortage (17 starts against 25.15, HR 0.469). The 2–4 s band shows no excess (21 against 23.47, HR 0.710, encounter jackknife 0.505–1.000), and C is −0.30 (−0.84 to +0.24). The exposure floor fails at 2–4 s (21.1 against the 40 required), so there is no verdict, and the transfer of the catch-up shape stays open.

These numbers are his; this PR did not recompute them.

## Checks

- **Before outcomes.** The plan was pushed at 15:34:22 UTC on 21 December ([19a6aef](https://github.com/lemonleks/whales2human/blob/19a6aefb/experiments/catch-up-plan.md)). The scorer, its self-tests and the risk-set counts (counted before any fit) were pushed at 15:39:16 ([c262958](https://github.com/lemonleks/whales2human/commit/c2629588)). Our local log files (not checkable from this repository) show the first scored run's output created 9 s later, at 15:39:25, and the recount's at 15:40:20. No risk row has τ exactly on a band edge, so the bands recover T-465's cue exactly.
- **One crash, fixed openly.** The first scored run printed the primary, the verdict and every sensitivity above. It crashed at 15:53:01 in the descriptive profile, which fitted only 9 of its 21 columns. The fix ([51da8d2](https://github.com/lemonleks/whales2human/commit/51da8d28), pushed 15:53:48, when the rerun started) changed the profile fit and the S04 block's interval label (clip jackknife, not date). The rerun matches the first run up to the profile except that label. Both outputs are [recorded verbatim](../../experiments/catch-up-checks.md#added-after-scoring-following-review-21-december-2026).
- **Independent recount.** A separate agent wrote [`catch_up_check.py`](../../experiments/catch_up_check.py) from the plan alone, without seeing the scorer. Every number both print agrees to six decimals: counts, hazard ratios, jackknife intervals, C, rotation p-values, every sensitivity and the profile. The recount covers the frozen analysis only. The post hoc analyses (rival worlds, same-cluster risk sets, per tag) are not recounted.

## What this does and does not show

- **Shown, on these recordings:** after another whale's coda ends, wearer starts are fewer than its own rhythm, recent calling and the other voices' activity predict for about 2 s, then more 3–4 s after the end.
- **Not shown:**
  - that the withheld starts themselves come back: C's interval includes 0, and C exceeds what pure postponement gives;
  - that the wearer heard that coda or replied to it;
  - that the caller did not foresee the restart;
  - that a third voice or a shared beat is not involved;
  - who the caller was.
- **Fragile points:**
  - the jackknife intervals of the excess and of C include 1 and 0;
  - the previous-gap baseline weakens the excess to 1.15, with rotation p_upper 0.134 (@siriusfreak's [review](https://github.com/DenisSergeevitch/whales2human/pull/929#pullrequestreview-6444672913), not recomputed);
  - the dominant date alone shows almost no excess, and the pooled excess comes mostly from two tags;
  - the 2018 tags alone give C 0.70 with a wide interval.
- **Reused data.** sw061b dominates the 2014–2016 tags. The band edges follow T-138's summary of overlapping recordings. Open PRs #901, #929, #949 and #959 score the same 1,193 starts; #888 and #1059 score the 2018 part (234 starts). This is a new test on old data, not a replication, and it moves no progress check: a timing correlation passes no check from the listener stage onward.

## Sharing one start

[Audit by @ormeilu](../../experiments/pause-budget/README.md) · [#4334](https://github.com/DenisSergeevitch/whales2human/pull/4334) · 28 December 2026

Each comparison divides one marked start among eligible pauses. Reducing
only the weight of early alternatives can give some probability to late
ones even without changing their weight. Matching the observed early
deficit this way gives at most **C = 0.419** against **1.248** observed.
Within the same activity cluster it can pass the 0.5 gate (up to 0.698
against 0.876 observed). Conversely a late boost alone can remove at
most 19.75 of the 35.46 missing early starts in the pooled comparison.
Neither accounts for both totals. This calculation holds the risk sets
fixed, so it cannot tell a postponed start from an exit. New pairs need
observed follow-up to a fixed horizon even if both stop calling.

## Next test

- **Same rule, new encounters.** Freeze these bands, C and the verdict rule for new tag recordings, with the caller check (compared with count-matched random removal; [#1059](https://github.com/DenisSergeevitch/whales2human/pull/1059)) and the previous-gap baseline as co-primary. Give C an interval condition and a rotation p of its own.
- **End or start?** A wearer that waits for the end of a coda times its restart from that end. A caller that plans when to begin, from the wearer's rhythm, times the restart from the coda's start. On these recordings @abarsegov's first-or-last-click comparison could tell the two clocks apart on only 11% of the comparison weight, so new data with more varied coda durations is needed.
