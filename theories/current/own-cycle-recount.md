# T-1132 · A separate recount of the 2018 own-cycle shortage (T-516) and two rival checks

**Status: open, exploratory. T-516 reproduces exactly from the raw worksheets with a separate
reader and implementation. The shortage is time-locked to other codas' ends (a bout-preserving
3–10 s shift removes it, p 0.006). Whether those "other" codas are partly the wearer's own is
still unresolved: the IPI-free caller check was too small to read.** @prokopchukalexan · PR
[#1132](https://github.com/DenisSergeevitch/whales2human/pull/1132) · [plan, committed before scoring](../../experiments/own-cycle-recount-plan.md) ·
[scorer](../../experiments/own_cycle_recount.py) · [worksheet reader](../../experiments/s04_biff.py) ·
[replay](../../experiments/README.md#t-1132-own-cycle-recount) · parents:
[T-516](may-own-cycle.md) ([#516](https://github.com/DenisSergeevitch/whales2human/pull/516)),
[T-465](own-cycle.md) ([#465](https://github.com/DenisSergeevitch/whales2human/pull/465)),
T-124 ([#124](https://github.com/DenisSergeevitch/whales2human/pull/124)) · related:
[T-1059](../failed/audio-caller-check.md)
([#1059](https://github.com/DenisSergeevitch/whales2human/pull/1059)),
[T-738](own-cycle-2018.md), [T-888](own-cycle-2018-robust.md), [T-929](catch-up.md)

This is a reproduction and sensitivity analysis on recordings that have already been used
many times. It is exploratory. It cannot confirm the effect and moves no progress-bar check.

## The question in plain words

A tagged sperm whale (the *wearer*) makes codas, short patterns of clicks. Its tag also records
other whales' codas. T-516 found that on three May 2018 tags (sw140a and sw140b on 20 May,
sw143a on 23 May; [S04](../../SOURCES.md#s04-may-recordings), Gubnitsky et al. 2025) the wearer
starts its next coda less often in the 2 s after another whale's coda ends than its own calling
rhythm predicts: hazard ratio (HR) 0.676. T-1059 then showed that a caller check based on
pulse intervals measured from the audio moves the HR to 0.937, but that removing as many
random codas reaches 0.937 in 12 of 100 draws (31 of 100 when drawn only from the codas with
an audio pulse interval). In this recount, 20 of 200 random draws reach it.

Here I asked three things:

1. Does T-516's number come out of the raw worksheets if the rule is rebuilt from its frozen
   plan alone, with a different spreadsheet reader?
2. **Caller rival:** are the "other whale" codas that carry the shortage really the wearer's
   own codas with a wrong label? A whale pauses after its own coda, so mislabelled own codas
   would create a shortage by themselves.
3. **Structure rival:** is the shortage only a by-product of bouts (the wearer is quieter while
   others are calling) and of where follow-up stops, rather than something tied to the end of
   a coda?

## What was done

- **Reader.** All earlier S04 implementations of this result (#516's scorer and checker,
  #738, #888, #1059) read the worksheets with `xlrd`. This check uses a separate
  standard-library reader of the Excel 97–2003 format, written for it.
- **Rule.** Rebuilt from T-516's [frozen plan](../../experiments/may-own-cycle-plan.md) and its
  review corrections 1 and 4, without reading T-516's scorer or checker. Same cases (wearer
  silences from the end of one wearer coda to the start of the next, censored at 60 s, at the
  end of the annotated activity cluster or at a duplicate-flagged row), same cue (a non-wearer
  coda whose last click fell in the last 2 s), same model (Cox model on time since the wearer's
  own last coda ended, one baseline per tag, adjusted for recent other and own calling).
- **Rivals.** Chosen and fixed in the plan before any count was computed:
  - caller: drop the two sheets with uncertain caller assignment (A1); split the cue into
    codas that overlap a wearer coda in time, so they cannot be the wearer's, and the rest
    (A2, uses no pulse interval); the same split adding codas whose worksheet pulse interval
    is more than 0.30 ms from the wearer's (A3); remove 37 / 61 / 27 random other codas per
    tag, the counts T-1059's audio check removed (A4);
  - structure: shift each cluster's other codas by a random 3–10 s, which keeps the bouts but
    moves the ends (B1); start the wearer's clock at its own last *start* and shorten the
    60 s follow-up (B2); other cue windows (B3); drop one tag of the 20 May pair (B4).
- **Unit of uncertainty.** Only the two recording dates are independent. sw140a and sw140b
  share 20 May. Every reading also needs HR < 1 on each date alone. Clip-level results are
  descriptive only.

## Result 1: the reproduction is exact

| | T-516 (published) | This recount |
| --- | --- | --- |
| Candidates: focal unknown / duplicate flag / own overlap / no follow-up / retained | 243 / 17 / 1 / 12 / 244 | 243 / 17 / 1 / 12 / 244 |
| Cases / wearer starts | 244 / 234 | 244 / 234 |
| 20 May / 23 May starts | 129 / 105 | 129 / 105 |
| Starts within 2 s of another end (O) vs expected at equal own time (E_own) | 31 vs 39.77 | 31 vs 39.77 |
| HR (profile 95%, model-based) | 0.676 (0.451–0.985) | 0.676 (0.451–0.985) |
| HR on 20 May alone / 23 May alone | 0.648 / 0.745 | 0.648 / 0.745 |
| Held-out gain, leave one date out (nats per start) | +0.0072 (+0.0111, +0.0024) | +0.0072 (+0.0111, +0.0024) |
| Rotation null: E_rot, p_lower / p_upper | 58.21, 0.006 / 0.996 | 58.21, 0.006 / 0.996 |
| Without sw140b/27 and sw143a/8 | 191 starts, 25 vs 30.17, 0.702 (0.446–1.069) | identical |
| Cue window (0.25, 2] s | O 26, E_own 35.65, 0.632 | identical |
| Without sw140b | 124 starts, O 10, E_own 15.66, 0.591 | identical |
| Without w | 0.690 | 0.690 |

By tag, the plan's O vs E_own: sw140a 0 vs 3.13, sw140b 21 vs 24.11, sw143a 10 vs 12.52.

Every count, coefficient and rotation statistic I compared agrees at the printed precision.
The case tables themselves were not compared row by row, because T-516's is not committed. The plan's "reproduces exactly" criterion is met. No discrepancy needed a row-level
explanation.

The two published worksheet-IPI caller checks also reproduce (post hoc comparison, not in the
plan):

| Caller check | Removed | O vs E_own | HR (20 May / 23 May) | Published |
| --- | ---: | --- | --- | --- |
| T-516: within 0.10 ms of the median of the wearer's latest five codas in the sheet; removed from the background count too | 89 (29/33/27) | 20 vs 28.63 | 0.551 (0.482 / 0.772) | 89, 20 vs 28.63, 0.551 (0.482 / 0.772) |
| T-738 / #1059 worksheet variant: within 0.10 ms of the median from the tag's other clips; kept in the background count | 99 (31/40/28) | 20 vs 27.50 | 0.644 (0.599 / 0.778) | 99, 20 vs 27.50, 0.644 |

T-1059's audio-IPI variant (125 removed, O 23 vs 22.48, HR 0.937) is not recomputed. It needs
the 60 kHz FLAC audio and a FLAC decoder outside the Python standard library, and no per-coda
list of its audio IPIs is committed. My first, uncommitted draft of the T-516 variant left the
89 codas in the background count and gave 0.608 (0.551 / 0.766). T-516's text says they leave
the background count. With that reading the numbers match. For contrast, T-516's own page
reports that its 89 IPI-near codas alone as cues give O 12 vs E_own 11.37, HR 1.032
(0.557–1.761): no shortage, but a post hoc row with E_own under its rule's minimum of 20. I
did not recompute that row.

## Result 2: the shortage is tied to coda ends, not to bouts

| Null (499 draws each) | Mean O under the null | O / mean | Median null HR | p for HR ≤ 0.676 |
| --- | ---: | ---: | ---: | ---: |
| Rotation within the cluster (T-516's null) | 58.21 | 0.533 | 1.082 | 0.006 |
| **Shift by ±3–10 s within the cluster (B1, keeps bouts)** | 58.95 | 0.526 | 1.057 (2.5–97.5%: 0.752–1.413) | **0.006** |

Moving the other whales' codas by only a few seconds keeps which stretches of each wearer
silence have other whales calling. It removes the shortage as completely as a full rotation.
By the plan's rule (p ≤ 0.05), **the bout-structure rival does not explain the shortage.**
One deviation: the scorer wraps a shifted coda back into its cluster as many times as needed,
while the plan wraps once by the cluster length. This touches only the 3 of 233 shifted codas
in clusters shorter than 10 s and does not change the B1 result.

The definitions barely matter (B2, B4):

| Variant | Starts | O vs E_own | HR | 20 May / 23 May |
| --- | ---: | --- | ---: | --- |
| Clock from the wearer's own last start | 234 | 31 vs 39.87 | 0.693 | 0.670 / 0.738 |
| Follow-up capped at 30 s | 233 | 31 vs 39.77 | 0.676 | 0.648 / 0.745 |
| Follow-up capped at 20 s | 229 | 31 vs 39.77 | 0.676 | 0.647 / 0.745 |
| Without sw140a (no second view of 20 May) | 215 | 31 vs 36.63 | 0.743 | 0.742 / 0.745 |
| Without sw140b | 124 | 10 vs 15.66 | 0.591 | 0.300 / 0.745 |
| Leave one clip out (19 fits, descriptive) | | | 0.578–0.758 | |

The cue windows (B3, reported, no gate) show where the shortage sits:
(The plan says the other-whale count `a` "uses the window's lower edge"; the scorer reads this
as the window's earlier time edge, so `a` counts ends from 60 s back up to the far edge of each
window, as in the primary fit. A separate implementation from the plan gave the same numbers.)

| Time after the other coda's end | O vs E_own | HR | Profile 95% (post hoc, not in the plan) | 20 May / 23 May |
| --- | --- | ---: | --- | --- |
| 0–1 s | 19 vs 18.10 | 0.989 | 0.599–1.552 | 0.878 / 1.157 |
| 1–2 s | 13 vs 23.16 | 0.513 | 0.288–0.851 | 0.573 / 0.434 |
| 2–4 s | 72 vs 59.29 | 1.286 | 0.951–1.725 | 1.823 / 0.659 |
| 0.25–2 s | 26 vs 35.65 | 0.632 | 0.410–0.943 | 0.650 / 0.616 |

The point estimates put the shortage in the second second after the end (13 vs 23.16, HR
0.513), not in the first (19 vs 18.10, HR 0.989). This is a direction, not a finding. The
split was planned, but with no reading attached, and the counts are small. The interval for
0–1 s (0.599–1.552) still includes the overall HR of 0.676. I computed the window intervals
after a review asked for them, with the same profile method as P0. On 20 May the 2–4 s window
has an excess, as [T-929](catch-up.md) reported. On 23 May it does not.

## Result 3: the caller rival is not resolved

| Check | Cue codas | O vs E_own | HR (profile 95%) | 20 May | 23 May |
| --- | ---: | --- | --- | --- | --- |
| **A2 primary: overlaps a wearer coda in time** | 93 of 241 | 5 vs 7.59 | 0.632 (0.257–1.357) | 5 vs 6.33, 0.748 | 0 vs 1.26 |
| A2, the other 148 codas | 148 | 26 vs 32.64 | 0.695 (0.450–1.036) | 16 vs 21.34, 0.630 | 10 vs 11.30, 0.831 |
| A3 secondary: overlap, or worksheet IPI > 0.30 ms from the wearer's | 151 of 241 | 19 vs 23.94 | 0.682 (0.412–1.078) | 15 vs 18.22, 0.678 | 4 vs 5.72, 0.677 |
| A3, the other 90 codas | 90 | 14 vs 17.21 | 0.775 (0.440–1.272) | 8 vs 10.41, 0.766 | 6 vs 6.80, 0.847 |

- **A1.** Without the two sheets with uncertain caller assignment: 191 starts, 25 vs 30.17,
  HR 0.702 (0.446–1.069); 0.649 on 20 May and 0.816 on 23 May.
- **A2**, the caller check that uses no pulse interval, points the same way (0.632), but its
  expected count is 7.59, under the plan's minimum of 8. By the plan this is **unresolved**.
- **A3** clears the plan's reading for "the caller rival does not explain it": HR 0.682,
  below 0.90 on both dates. It rests on the worksheet IPI column, which T-1056 and T-1059
  found noisy for other codas. On the wearer's own rows the column is fairly tight: 14 of 274
  wearer rows lie more than 0.30 ms from their sheet's median. So a mislabelled wearer coda
  would seldom pass as "certified". The plan made A3 secondary, and it stays secondary.
- **A4.** Removing 37 / 61 / 27 random other codas per tag (200 draws) gives a median HR of
  0.742 (2.5–97.5%: 0.513–1.058). 20 of 200 draws reach T-1059's 0.937, and 27 of 200 reach
  0.90. That matches T-1059's own finding (12 of 100 from the same pool). Its "erased" reading
  is not specific to pulse-interval nearness in this implementation either.

## Verdict

- **Reproduction:** exact (plan criterion met).
- **Structure rival:** does not explain the shortage (B1 p 0.006).
- **Caller rival:** unresolved under the primary check (A2: E_own 7.59 < 8). The secondary
  check (A3) and the imprecise first-second result do not support it, but they do not exclude
  it.
- **Overall, by the plan's literal rule:** "reproduces and survives the tested rivals
  (exploratory)". HR is below 1 on each date in P0 (0.648 / 0.745), A1 (0.649 / 0.816) and
  B4 (without sw140a 0.742 / 0.745, without sw140b 0.300 / 0.745). The rule counts
  "unresolved" as "not explaining". In the plan I should have
  made the overall reading "rivals inconclusive" when a primary check is unreadable. The
  accurate summary is: **reproduces, survives the bout-structure null, and the caller rival
  remains open.**

## What this does and does not show

- **It shows** that T-516's numbers are an exact function of the public worksheets and the
  frozen rule. A reader bug shared by the earlier `xlrd`-based scripts is unlikely to explain
  them.
- **It shows** that the shortage is locked to the end of the other coda within a few seconds
  (3–10 s shifts remove it), not to bouts of other-whale calling. Changing the own-cycle clock
  or the
  follow-up cap, or dropping one tag of the 20 May pair, keeps the HR between 0.59 and 0.74.
- **It does not show** who made the cue codas. Only 93 of 241 can be shown not to be the
  wearer without pulse intervals, and they give 5 starts against 7.6 expected.
- **It does not show** that the wearer heard anything or held back. A shortage in 1–2 s
  followed by an excess at 2–4 s (20 May) fits a wearer that times its start from the other
  coda's end. It also fits the other whale timing its end to the wearer's next start
  ([T-901](../failed/who-adjusts.md)). Timing alone cannot separate them.
- **It is not independent evidence.** Same 19 clips, two dates, three tags. sw140b supplies
  110 of 234 starts and 21 of 31 cue events. Without it the 20 May estimate rests on 19
  sw140a starts with no cue event.
- A point against pure mislabelling, which I noticed only after scoring: in the scored data,
  8 of 234 wearer starts come within 1 s of the wearer's *own* previous coda end. If most cue
  codas were the wearer's own, starts 0–1 s after them should be rare. Instead the observed
  count equals the expected one (19 vs 18.10). This is post hoc and not a test, and it rests
  on the same imprecise 0–1 s estimate (HR 0.989, profile 0.599–1.552).

## Individual cases

The 31 starts that fell inside a cue window (sheet/clip/wearer row, seconds since the wearer's
own end, seconds since the latest other end) are printed by the scorer. 21 come from sw140b
(clips 12, 13, 25 and 27), 10 from sw143a, none from sw140a. Five are "certified" by overlap
(sw140b/25 rows 11, 12, 61; sw140b/27 rows 32, 67). Three of those five follow the wearer's
own end by less than 1 s.

## Next decisive test

The caller question needs callers identified without pulse intervals. On new paired tags,
take the partner's codas from the partner's own tag (as T-1059 proposed), freeze A2's split
and the 1–2 s window, and require E_own ≥ 8 for the identified-partner cue on each date before
scoring.

## Reproduce

See [the replay](../../experiments/README.md#t-1132-own-cycle-recount). Already seen before the
plan: T-516's, T-738's, T-888's and T-1059's reported numbers, as listed in the plan. T-929's
page was read after scoring, only to compare the 2–4 s window.
