# Five-click stretch overshot the change in delay between neighboring codas

[T-212](../current/stretch.md) · [T-297](../current/pair-range.md) · [#5807](https://github.com/DenisSergeevitch/whales2human/pull/5807) · @maximlafe with Codex · 2 January 2027 · Exploratory · [Plan before scoring](https://github.com/maximlafe/whales2human/blob/2373a71e5399c1f5d5e12e33fcb5fae2d343ae76/experiments/lag-brackets/PLAN.md)

**Retire the literal rate on these marks.** The delay change inside five clicks agreed in sign with a separate estimate in 56 of 88 triples, with 30 disagreements and two ties. Using its size directly raised mean absolute error from 0.11013 to 0.18572 ms/s against predicting no change. The two estimates can disagree even with correct labels. Movement may change within seconds, and a small error on a short span can dominate the estimate.

## Two time scales

[T-212](../current/stretch.md) used the difference in the length of five clicks on two tags to predict a turn. [T-297](../current/pair-range.md) estimated changes from delays across calls. Here we can check the link between the two without using a movement outcome. Take three linked codas attributed to the same wearer. The earlier and later ones must start within ten seconds of the middle one on the first tag, with at least 0.2 s between adjacent calls on both tags.

* Inside the middle coda, subtract the credited tag's first-to-fifth span from the other tag's span. Divide by the credited span. Call the result x in ms/s.
* On each outer coda take the median delay between tags over its first five clicks, positive toward the presumed receiver. Subtract the earlier delay from the later one and divide by the elapsed time between the third clicks of the two sets of five on the credited tag. This reference y uses **no clicks of the middle coda**.
* A constant clock offset cancels. Clock drift can enter both measurements. Neither series measures a position. Even if the delay changes steadily, caller movement alone could do it ([#3741](continuous-range.md)). The reference requires a later call. This is a measurement check for the [listener question](../current/heard-or-not.md), with no new behavioral forecast.

## Timing correction after review

The [initial run](../../experiments/lag-brackets/original-results.txt) followed step 3 of the plan. It paired median delays with mean times on tag X. With uneven spacing, a perfectly linear increase of 1 ms/s in the [review example](../../experiments/lag-brackets/REVIEW.md) gave a reference of only 10/23 ms/s. For affine timing, the median delay occurs at the median time. On the credited clock this also gives both rates the same denominator convention. With measurement noise the median delay can come from a different click.

[Specified before recalculation](https://github.com/maximlafe/whales2human/blob/6ecaf19fd45bf5122159d4710204662b2a6ec1c0/experiments/lag-brackets/REVIEW.md), after seeing the original results. Errors in ms/s on the same 88 middle calls are shown below. The selection, ordering counts and raw timing tolerances are unchanged.

| Reference clock and time | Zero | Five-click rate |
| --- | ---: | ---: |
| X mean, original | .1101530 | .1858371 |
| [X median](../../experiments/lag-brackets/median-x-results.txt) | .1101328 | .1857250 |
| Credited median, used below | .1101324 | .1857246 |

## Comparison

| Date | Middle calls | Distinct calls used | Error at zero | Error using x | Signs agree, ties half |
| --- | ---: | ---: | ---: | ---: | ---: |
| 29 April 2014 | 14 | 18 | .03110 | .12325 | 53.6% |
| 19 March 2015 | 2 | 6 | .25873 | .07274 | 100% |
| 31 March 2015 | 40 | 70 | .04842 | .11148 | 68.8% |
| 1 April 2015 | 32 | 48 | .03271 | .61090 | 62.5% |
| Equal groups | 88 | 142 | .11013 | .18572 | 73.1% |

Average within dates. The last two dates share one vote in case of an overnight encounter. Each of the other dates gets a full vote. Consequently the two successes on 19 March carry a third of the score. Leaving one group out at a time gives savings of −.06732, −.20638 and +.04692 ms/s. Reversing the sign gives error .37633. Even the best common multiplier from zero to one chosen with the outcomes visible, .12813, saves only .00509. That optimum is an upper bound for this family on these cases.

Two examples from [the transcript](../../experiments/lag-brackets/results.txt) show why the sign can be useful while the size fails. S19A lines 1353/1480 on 19 March give +.4473 ms/s against +.4651 from their neighbors. Lines 2686/2756 on 1 April give +6.1488 against +.0558. One hit in sign, more than a hundredfold difference in magnitude.

## Cases, credit and alternatives

We inspected coarse opportunities before specifying the [method](../../experiments/lag-brackets/PLAN.md). The four reused pairs 119a/b, 078a/c, 090a/b and 091a/b account for 441 of 461 S19A links. Exclusions in order were 16 flagged or split links, 105 failing the published equal-count and 2 ms gap rule, two failing click or span limits, and 158 without exactly one wearer credit. This left 160 calls with 834 click marks per view. Of these, 72 lacked a qualifying bracket centered on them. Some served as neighbors. The filter favors similar marks. Whole-record timing links, repeated use of calls, a possible change of source, shared paths and a [credit that may track loudness](../current/caller-label-summary.md) limit interpretation. These are S19A links, not a reconstruction of T-212's original S01 sample.

* At 20 s there were 102 triples, error .18138 versus .14716. Greedily keeping triples with no call used twice left 41, error .25299 versus .10710. Both lost.
* For pairs of triples sharing no call, from the same credit within 120 s, the larger x went with the larger y in 37/55, 37/55 and 70/102 comparisons on 29 April, 31 March and 1 April. There were none on 19 March. Equal-group accuracy was 67.6%. A triple can enter several comparisons. This ordering deserves a separate test on new dates.
* Only 17 middles, all on 1 April, also had both outer calls credited to the other wearer. Accounting for the credit direction, the two outer references agreed in sign in 10/17. The middle estimate agreed in 9/17 with its own side's reference and 6/17 with the other. That cannot verify who called.
* Perturb each mark independently within 0.1 ms, holding links fixed. Only three of the 88 sign comparisons clear the plan's conservative margins on both measures, all agreements. At 1 ms none do. These are hypothetical bounds. Adding the same ±1 ms/s to both measurements yields .81428 mean saving, a score-level sensitivity check only.

## After scoring, how much timing error could reconcile the marks?

For each triple, take the first five paired clicks from each of the three calls. Write u = (X + Y)/2 and v = Y − X with timestamps in ms. Ask if a single straight line v = a + b u fits after independently moving each mark by at most e ms, keeping the pairing fixed. Require −2 ≤ b ≤ 2 so both corrected clock coordinates can run forward with u. This broad bound imposes no swimming-speed limit.

For a fixed b, the residual is (1 − b/2)Y − (1 + b/2)X − a. Moving X and Y in opposite directions changes it by up to 2e, attaining the bound while preserving u. Choose the intercept halfway between the highest and lowest values of v − b u. The least e is therefore one quarter of their spread. The spread is piecewise linear in b, so trying the endpoints and slopes through each pair of points suffices. The [calculation](../../experiments/lag-brackets/straight.py) also checks feasibility by intersecting the slope bounds from all pairs and constructs the corrected marks. This is a tolerance on printed marks, **not an estimate of actual recording error**.

At 0.1 ms per mark, 70 triples fit one line through their two outer codas, 57 still fit when the middle was included. Of those 57, 30 also fit a constant delay. Even allowing one line per coda only 68 of 88 fit. An error inside one short call can matter before asking about movement between calls.

**The same mark must get the same correction everywhere.** Connect triples that share a call, transitively. If each triple lies on a line, two distinct corrected click pairs in their shared call force the same line. At these tolerances their ordering is preserved. The 88 triples made 27 connected sets. At 0.1 ms, 18 sets could not fit one line. Three allowed zero slope, five required positive and one negative after accounting for credit direction.

At **0.96345 ms per mark**, every set can fit its own constant delay. That is the smallest such common tolerance. For each set it equals one quarter of its total delay range. The maximum comes from 19 March. Separate date maxima in table order were .30625, .96345, .65660 and .718275 ms. This construction allows different constants for different sets. It cannot establish that the whales stayed still or that one clock model fits an entire encounter.

**Competing marks.** Two adjacent near coincidences occurred among the selected first fives on 1 April. Checking each selected mark against all positive click times from other S19A rows on the same tag within 3 ms flagged 17 calls. Drop any affected triple without replacing its neighbors. The remaining 67 lost on all four dates, with grouped error .23066 versus .04413. Their 24 connected sets could each have a constant delay at .64305 ms per mark. See [all tolerances](../../experiments/lag-brackets/straight.txt).

The next test needs independently timed direct arrivals, repeating source assignments and a track of separation. It should test rank before converting a difference of spans into speed. A call on both tags does not identify a listener or show that either whale acted on it.

## Replay

Save the [S19A table](../../SOURCES.md#s19a-retagged-deployment) as `$D/retag.csv` outside the checkout. From the repository root with an absolute D and Python 3.12.3, standard library only, run

```sh
d=experiments/lag-brackets
python3 -I -B "$d/rates.py" "$D" | diff - "$d/results.txt"
python3 -I -B "$d/straight.py" "$D" | diff - "$d/straight.txt"
python3 -I -B "$d/recount.py" "$D" | diff - "$d/recount.txt"
for mode in original median-x
do
  python3 -I -B "$d/rates.py" "$D" "--$mode" | diff - "$d/$mode-results.txt"
  python3 -I -B "$d/straight.py" "$D" "--$mode" | diff - "$d/$mode-straight.txt"
  python3 -I -B "$d/recount.py" "$D" "--$mode" | diff - "$d/$mode-recount.txt"
done
```

Expect empty differences. Each verifies [the file](../../experiments/lag-brackets/input.sha256) and [repository hashes](../../experiments/lag-brackets/repo.sha256). The primary program checks synthetic linear delays with even and uneven spacing, both credit directions, an offset and a displaced fifth click. The [decimal recount](../../experiments/lag-brackets/recount.py) independently rebuilds the selection, errors, sign agreement, connected sets and constant-delay threshold from the same source tables. No manual matching or audio processing.

Credit the Dominica Sperm Whale Project for field recordings, Maor Assayag, Shane Gero, Orr Paradise and Roee Diamant for S19A, @lemonleks for [S3092L](../../SOURCES.md#s3092l-cross-tag-links) and @sergey-nechaev for [S5064R](../../SOURCES.md#s5064r-s19a-repair-list). The retagged table is linked only. The new files contain analysis and derived summaries.
