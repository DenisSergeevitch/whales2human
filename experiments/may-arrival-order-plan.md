# Does the choice of local pulse decide who started second?

T02, exploratory audit by @weals-theater with OpenAI Codex. Freeze before
calculating new timing contrasts or looking for rival pulses on these tags.
Known from the open PRs and discussions are the published counts, date
breakdowns, caveats and #919 examples. We checked filenames, hashes, audio
formats, the overlapping sheets' role columns and the code for selection.

## Scope and comparison

* [#737](https://github.com/DenisSergeevitch/whales2human/pull/737)
  (28335894) and [#865](https://github.com/DenisSergeevitch/whales2human/pull/865)
  (d42c70bf) both use the other voice's first mark relative to the wearer's.
  [#919](https://github.com/DenisSergeevitch/whales2human/pull/919)
  (bfb497ed) searched **B** 19 and 21. Neither B sheet supplies events in
  those analyses. Tabulate the intersection on **A** 15 and 16, including
  the A rows of its published parallel conflicts, without assigning B's
  offsets to A. [#914](https://github.com/DenisSergeevitch/whales2human/pull/914)
  (31b4fb8d) measures direction on sw061b, 2 March 2015, a different record.
* Use Gubnitsky et al. [S04](../SOURCES.md#s04-may-recordings), 27 original
  XLS/FLAC pairs per inputs.sha256 and may-audio.sha256. Read the extra
  three XLS in sensor-shape.sha256 **only** in the stricter #865 duplicate
  sensitivity. No pooling across views. Both dates already used in these PRs.
  Use all 20 May 2018 clips for calibration and description. Evaluate once
  on 23 May. No claim about other dates or biological replication.
* Reconstruct the #737 May intervals as published, retaining blocked spans,
  30 s clusters, 60 s cap, cross-tag flags, known roles and censoring.
  Require 258 intervals, 248 returns, 53 prior and 41 future flags and prior
  expectation rounding to 28.14. Require 244/234/51 with extra screens.
  Stop on mismatch. Fix the identities, last clicks, interval membership,
  eligibility and censor times. Only the two first arrival marks can move.
  This is a retrospective sensitivity check conditional on segmentation.
  It cannot decide who called, when sound was emitted, hearing or response.
* On the same receiver let d = wearer start minus other start, in seconds.
  A return counts once if **any** d is in [0,1), separately if any d is in
  [-1,0). Also report (0.2,1) and strict sign (zero is a tie). At the
  annotated times compare each return to all pauses on its own tag still
  followed at that elapsed time, including itself. Sum their fractions as E.
  Use O minus E, no refitted hazard or significance test. Describe the
  difference of prior and future excesses. A common clock offset cancels.

## Challenge on the recording

1. For every known-role row with three listed clicks, use the first three
   in time order, each rounded to the nearest 60 kHz sample (ties to even).
   Skip incomplete audio windows and rows if any of these marks is within
   20 ms inclusive of any other marked click in that file (including other
   clicks in the row). Require nonzero energy at all three. This deliberately
   leaves collisions unresolved.
2. At each common offset k from -585 through +585 samples, sum squared raw
   PCM in k ±15 (31 samples) around each mark. Normalize each by its own
   maximum over k. Score k by the **minimum** of the three ratios. Pick the
   highest score, ties earlier. The rival is the highest remaining score
   more than 120 samples from that winner, ties earlier. This tests sustained
   energy at a different pulse delay using later clicks, without optimizing
   order or picking across tags. It need not identify a reflection.
3. Repeat with the first window alone displaced by ±1800 samples, keeping
   the original normalizers, second and third windows. Use both decoys for
   every eligible row. Freeze the acceptance floor at the larger of 0.05
   and the nearest-rank 95th percentile of **best** decoy scores on May 20.
   Accept scores strictly above the floor. Report held-day decoy passes.
   If fewer than 40 development decoys, or held-day decoy pass rate is
   at least the real best pass rate, withhold acoustic conclusions.
4. For each of the original 53 returns fix its latest qualifying other row.
   Test all accepted best/rival combinations across the two rows. With no
   accepted choice on either side or no second choice on either row, report
   insufficient. Otherwise report changed if any combination changes the
   worksheet class, stable if all preserve it. Separate strict sign, prior
   second, delayed band and best vs rival disagreements. Show an example,
   preferring a sign change, then a boundary crossing, then the widest
   span, ties by file and target line. One counterexample defeats universal
   stability. Below five challenged pairs on May 23, no general acoustic
   conclusion even for that date. Report the counts regardless.

## Can even a more generous alternative erase the excess?

For **all** returns including unmeasurable pairs allow every other and
wearer first time to vary independently by up to 10 ms either way from
the exact worksheet time. This covers the energy picks including rounding.
Check positive pauses. For every window contract each end by 20 ms for a
sure hit and expand by 20 ms for a possible hit, preserving open edges.
Use every same-file other row. At the event and each comparison time the
elapsed time can move 10 ms too (already included in the 20 ms difference).
An interval is certainly in the risk set if its shortest duration reaches
the event's longest, possibly in if its longest reaches the shortest.
Always include self. Bound the fraction below by sure hits among certain
members divided by possible members, above by possible hits among possible
members divided by certain members (cap at one). Sum, subtract opposite
endpoints. Conservative outer bounds need not be jointly attainable.
Report per day, pooled, stricter screens and omission of each scoring file
(rebuild risk sets, keep flags). Count stable, lost/gained possibilities and
order-sensitive pairs separately from the observed audio alternatives.

Prediction for May 23 is positive prior O minus E even at the lower bound.
A nonpositive value for an actual coherent assignment refutes robustness.
An interval spanning zero alone leaves it unresolved. Keep the future and
delayed comparisons descriptive. No claim that a 10 ms radius covers a
missing first click or every possible echo. Check synthetic edges before
scoring and independently reconstruct key numbers from sources.
