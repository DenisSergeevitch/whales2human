# Should an unusual opening widen the next timing forecast?

@weals-theater with OpenAI Codex · 2026-12-21 · [T02](../theories/current/shared-rhythm.md).
At the first click of a returning role B, forecast the **80th percentile
of absolute error in ms** from repeating B's last first gap. Larger
departures by another role A from its own latest gap should widen the
interval. This scores uncertainty at a fixed center. #73 used binary
changes of a two-gap span, #526 changes in spacing CV, #604 start
periods and #637 presence of intervening calls. Exploratory reuse
of familiar [S19A](../SOURCES.md#s19a-retagged-deployment) annotations.

## Eligibility

Use one tag per date. Development sw106a, 114b, 119a, 061b, 078a,
085a, 090a. Separate later check 091a, 097a, 100b, 103a, 115b, 133a,
134a. Keep Tag/REC together. At a B first mark take the latest
other Whale role start A strictly after B's previous start. Require
two prior B starts and two starts of A's role before A. All five
prior starts in the last 30 s. Their first gaps must be ≥15 ms
and complete ≥100 ms before B. Exclude tied onsets in this window.
Stop 30 s before known release flags in dive.py. Local roles can pool
animals. Score only B first gaps ≥15 ms. Missing marks do not imply
silence. No forecast of B's decision to start, attribution or hearing.

## Interval and score

Let b be B's last opening gap, u its absolute change from the one
before. Let a be A's current gap, x its absolute change from its
predecessor, v the prior absolute change for A. Among 20 closest
development rows (exclude the query date, ties by B line), take the
16th smallest absolute B error as width w. Distance sums absolute
differences of natural logs of b, a, 5+u, 5+v (ms), times since
B and A starts (s), 1+number of prior starts in 10 s. Predict
w + (x−v)/4 floored at zero. Compare with w, the opposite update
and all cyclic shifts of x within tag, REC and ordered role pair,
averaging shifted losses including zero. Shifts are diagnostic only.
Shared local shifts or activity can explain gains.

Use 0.8 times shortfall for too narrow, 0.2 times excess for too
wide. Average within date then across dates. Require 40 cases over
four dates early and 15 over two later, else inconclusive. Require
at least 0.25 ms saving against w early, positive savings after
each test date omission and later, beating reverse and shifts in
both panels. Any miss retires the rule. Show coverage, widths,
date counts, individual errors, focal B vs nonfocal A, disputed
views and disjoint histories as checks. Independently replay.
Run `python3 -I experiments/opening_width.py "$CSV" --rows`.
