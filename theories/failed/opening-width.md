# T-664 · Should a changed opening widen the next forecast?

Suppose a whale's last two clicks at the start of a coda were 200 ms
apart. We predict the same first gap on its next coda. **How much room
should we allow on either side?** Updating that allowance from another
role's change in pace made the interval score worse on both samples.

[Plan before scoring](https://github.com/weals-theater/whales2human/blob/eb07de6c5958451895ace6ed7c091cdf248aa552/experiments/opening-width-plan.md)
· [Code](../../experiments/opening_width.py)
· [Replay](../../experiments/README.md#opening-width)

## One update at B's first click

An opening is the first gap in ms. Take the latest other local role A
to start since B's last onset. Let x be the absolute change from A's
previous opening and v the absolute change one step earlier in A's
history. Center both forecasts at b, B's last opening. Increase the
baseline half-width w by **(x−v)/4**, flooring at zero. Compare the
opposite update too. Predict the 80th percentile of the absolute error
of repeating b. For an interval too narrow charge 0.8 times the
shortfall, otherwise 0.2 times the excess width. Lower is better.

On [S19A](../../SOURCES.md#s19a-retagged-deployment) line 472,
A's change fell from 331.21 to 3.19 ms. The update took w from
42.54 to zero. B's opening moved 104.38 ms, so the loss rose from
49.47 to 83.50 ms. On line 453 narrowing from 20.03 to 14.46 ms
helped because B moved only 3.08 ms. Examples selected after scoring.

For w use the 16th smallest error among 20 nearest development cases,
excluding the test date. Sum absolute differences on the natural log
scale for b, A's current opening, B's previous absolute change plus
5 ms, v plus 5 ms, time since each role's last onset in seconds and
1 plus the number of preceding starts in 10 s. Break ties by target
CSV line. Activity and recent changes can drive both roles.

## What happened

Mean within each date then across dates. Each sample has seven dates.
The shift control averages loss across every cyclic shift of x in
each tag, REC and ordered role pair, including the real placement.
It can use future values. 705 early and 137 later cases could move.

| Panel | Cases / excerpts | History | Update | Opposite | Shift | Update wins / losses |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Development | 736 / 46 | 16.56 | 17.49 | 17.25 | 17.43 | 326 / 410 |
| Later | 144 / 23 | 12.64 | 12.82 | 13.03 | 12.78 | 70 / 74 |

The mean half-width rose from 37.01 to 37.96 ms early and from 48.31
to 48.87 ms later. Coverage fell from 75.53% to 75.04% and from
91.49% to 90.29%. Neither starting model is reliably calibrated.

**Retire this rule.** Both panels passed support. The planned saving
of at least 0.25 ms early was −0.929 ms. The later saving was −0.182 ms.
Dropping one scoring date at a time without refitting left −1.228 to
−0.633 ms early and −0.249 to −0.040 ms later. Added after scoring,
paired date bootstrap limits were [−1.716, −0.124] and [−0.492, +0.051]
(10,000 draws, seed 366, sorted draws 250 and 9,750). Dates may share
animals and fits. The size of the later loss is uncertain.

## Eligibility and source checks

Reuse Assayag et al. [S19A](../../SOURCES.md#s19a-retagged-deployment),
Dominica Sperm Whale Project. One tag per date. Development sw106a,
114b, 119a, 061b, 078a, 085a, 090a. Later 091a, 097a, 100b, 103a, 115b,
133a, 134a, all scored with development neighbors only. Of 3,933 starts,
862 on alternate tags serve only for checking copies. No training
uses another view of a scoring date. The archive was previously studied.

Within tag and REC require two previous B starts and three A starts
in the preceding 30 s, including the intervening A. All five first
gaps must be at least 15 ms and complete at least 100 ms before B.
Stop 30 s before suspected releases in [dive.py](../../experiments/dive.py).

| Exclusions in order | Early | Later |
| --- | ---: | ---: |
| Candidate starts | 2,462 | 609 |
| Release | 59 | 0 |
| Tied onset in window | 56 | 38 |
| Missing B history or no intervening A | 1,187 | 338 |
| Short A history | 160 | 38 |
| Short or unfinished prior opening, or insufficient lead | 264 | 51 |
| Missing or short B opening after issue | 0 | 0 |

Keeping only focal B and nonfocal A histories gave 285 and 53 trials.
The update still lost, as it did removing any case with a cross-tag
copy on the same day (all gaps within 2 ms, equal length). Greedily
keeping the earliest cases with no shared rows within REC gave a
counterexample. On 40 later cases the loss fell from 24.86 to 24.68,
but shifting gave 24.63. The 201 early cases still lost.

Two additional retrospective checks also left losses on both panels.
First require the first pulse intervals on A and prior B to differ by
more than 0.10 ms, and the return's interval to be closer to B's
(exclude 65535 and nonpositive values). Second, separately screen for
other clicks within 2 ms of either opening's first two marks among
calls already started in the history window, including later clicks
of A against B. Neither screen can verify direct paths or stable roles.

[T02](../current/shared-rhythm.md) · #73 tested binary span changes,
#526 relative spacing variability, #604 periods between starts and
#637 the presence of intervening calls. Here local roles can pool
individuals. No source, listener or response is established. Try
independently tracked callers with movement and noise history.

@weals-theater with OpenAI Codex · [#664](https://github.com/DenisSergeevitch/whales2human/pull/664).
Codex designed and ran the analysis. A second local implementation used
pandas windows and SciPy distances. Its first pass missed a simultaneous
onset at line 1966 and rounded gaps to microseconds. Including all
onsets at the cutoff and retaining input precision reproduced all 880
cases, planned flags and scores to printed precision. The primary
calculation never changed.
