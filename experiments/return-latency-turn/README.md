# T-4059 · Replay the return timing forecast

[Result](../../theories/failed/return-latency-turn.md) · [Plan](plan.md)
· [First score](results.txt) · [Later challenge](challenge.md)
· [Independent check](audit.txt) · [#4059](https://github.com/DenisSergeevitch/whales2human/pull/4059)

## Two local inputs

Put both files in a directory outside the repository. Neither reader
loads R objects, runs the supplement or needs an account. No raw tracks
or detection lists are included.

1. [S2648R](../../SOURCES.md#s2648r-norwegian-sound-intervals).
   Alec Burslem, Patrick Miller and Saana Isojunno, 2025,
   [OSF g698z](https://doi.org/10.17605/osf.io/g698z), digital supplement
   to *Body condition predicts foraging strategy and response to sonar
   exposure in a deep-diving top predator*. Download
   [Pipeline/experiment_clean.RData v1](https://osf.io/download/6ac6e69e73f202a07cf7ce6f/?version=1)
   released 8 October 2026, 320,502,077 bytes, CC BY 4.0.
   SHA-256 `22da2fa0fb7addd25370766265a278a475922f5265cd5bf8181d16ace4602bd9`.
   Use only the minute and sound event frames. The minute keys use
   Deploy, **not** the pooled minute ind. See
   [T-3375](../../theories/current/buzz-key.md) for missing starts in
   another release. No S160W buzz flags, model states or stroke column.
2. [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales).
   Tiago A. Marques and the cue rate team, 25 October 2024,
   [supplement at f35af43](https://github.com/TiagoAMarques/SpermWhaleCueRates/blob/f35af43d1978877a95bf832dc5c2b2725512b377/SpermWhaleCueRatesSuppPub1.Rmd).
   Follow the authors' link under “Related Files” for `clall.txt`,
   417,146,705 bytes, SHA-256
   `266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2`.
   Use tag and elapsed sss only. No separate licence identified.
   Analyse locally. Preserve the downloaded bytes.

Credit the original field crews, tag processing teams and acoustic
auditors separately from the archive authors. The wearer and clock
context follows [Teloni et al.](../../SOURCES.md#s95t-norway-deployment-clocks),
[Lam et al.](../../SOURCES.md#s101t-paired-tag-times) and
[Kvadsheim et al.](../../SOURCES.md#s164f-double-deployments).
[All seven groups](plan.md#recordings-and-clocks) are reused, including
the other deployments, overnight dates, earlier views and annotations
of these records. There is no independent biological replication.

## Commands

From the repository root with Python 3.11+ and NumPy. Tested on Python
3.13.7 and NumPy 2.4.1. Set D to the directory containing the inputs.
File selection is the only manual step. Commands print to stdout.

~~~sh
python -I -B experiments/return-latency-turn/test_edges.py
python -I -B experiments/return-latency-turn/score.py "$D/experiment_clean.RData" "$D/clall.txt"
python -I -B experiments/return-latency-turn/audit.py "$D/experiment_clean.RData" "$D/clall.txt"
~~~

* Six constructed tests cover eligibility edges, fragments, copies,
  lost follow-up, circular heading, a planted 10° contrast and clipping.
  The planted case is a software check. It cannot measure biological power.
* Expect **117 early and 146 later**. Primary group-balanced MSE
  2054.488696 shared, 2122.321315 with timing. 722/999 rotations at
  least as good. The score prints every sender's first exclusions,
  issues and scored counts, then group and sensitivity results.
  G counts groups. Win, tie and miss compare individual squared errors
  against shared. The four examples are the biggest loss and gain in
  each arm. UTC is B's issue time. Minor floating-point differences
  are possible.
* [The audit](audit.py) locates XDR columns by vector lengths and names
  and reconstructs the sample from each buzz end. [The scorer](cases.py)
  starts at B boundaries using [fixed offsets](read_inputs.py).
  The audit integrates interval unions by sweeping endpoints, computes
  angles with trigonometry and solves augmented least squares by SVD.
  It compares keys, flags, features and forecasts including the 999
  rotations, deletion fits, alternative buffer, annotation-only fit
  and close pair. Expected agreement within 1e−8. Truncating later
  observations and clipping open intervals leaves **292/292** issues
  unchanged. Whole-list availability for the copy diagnostic is
  retrospective and excluded from that prefix assertion.
* The [size check](bound.py) comes after the primary result. Two
  calculations give a maximum possible overall saving of 0.000000%.
  An early implementation warned on group-specific flat intervals
  after all weighted rows had clipped. Skipping those intervals leaves
  the printed output byte-identical.

## Coverage and assignment

Of 12,227 B boundaries across the six main groups, 4,757 lack qualifying
history, 6,111 fail depth or pitch, 688 fail baseline or sonar, and 314
lack an index buzz. Another 42 have a new buzz in the observation
window, three have a matched B buzz, nine lack sustained RC and 40
lack the listed triplet. All 263 issued forecasts retained follow-up.
The separate 241b → 241a check starts with 1,257 boundaries and retains
29. See [the full counts](results.txt) for each sender.

This uses positive evidence of regular clicking. A list can be truncated,
include another whale or miss a buzz. The [known faults](../../tools/known-faults.csv)
include short lists in 199, 186a, 241b, 245a and 259b. BUZZ comes from
the sound audit, never from close gaps in S429C. The timing check
requires a triplet **on A**. No 244a list means 244a → 245a contributes
zero, while the reverse contributes 18 and cannot pass the copy check.
Removing the 32 S429C deployments flagged for sonar would leave no
complete pair here. Instead the plan screens recorded exposure minutes
and the preceding hour in S2648R. This leaves residual exposure risk.

See [the shared-click audit](../../theories/current/click-maker.md),
[interval agreement](../click-imprint/intervals.md) and
[2005 clock check](../../theories/current/trio-click-clock.md).
Matching three clicks can happen by chance. No match cannot certify
a source or exclude a longer delay. The distinct recipient outcome
comes from its own motion sensor. The closest pair lacks enough
later returns, and absolute proximity on the six main groups remains
unresolved at the time of each cue.
