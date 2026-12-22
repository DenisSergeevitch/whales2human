# Does the other voice bring back an earlier opening?

Exploratory work by @ildarshidullin-png with OpenAI Codex.
Prior results [#257](https://github.com/DenisSergeevitch/whales2human/pull/257),
[#277](https://github.com/DenisSergeevitch/whales2human/pull/277),
[#302](https://github.com/DenisSergeevitch/whales2human/pull/302),
[#308](https://github.com/DenisSergeevitch/whales2human/pull/308) and
[#317](https://github.com/DenisSergeevitch/whales2human/pull/317) and
our earlier tests (including [#326](https://github.com/DenisSergeevitch/whales2human/pull/326)) were known. All these
recordings have been seen. At the time of this local plan the new contrast
had not been scored. This public copy was made **after** analysis.
The [extension](extension.md) followed the first sample, before scoring
the birth. The [rotation](specificity.md) followed both samples.
These are records of the sequence of decisions, with links edited
for publication. This commit cannot establish their original timing.

## The distinction

An annotated wearer B has made two different openings, older P and
latest C. At click three of another marked voice A, select whichever
opening has the closer **shape**, the fraction of the first-to-third
span taken by the first gap. Predict that B's next opening will be
closer in **tempo** (absolute first-to-third duration difference) to
the selected one. Thus A can sound like P in shape and like C in tempo.
If B brings back P's tempo here, direct tempo copying predicts wrong.
Compare the same choice by A's tempo and by simply repeating C. Also
report always choosing P, copying A's actual span, and the P/C midpoint.

## Clock and safeguards

Use [S19A](../../SOURCES.md#s19a-retagged-deployment), one primary tag per
development date, 106a, 114b, 119b, 061b, 078a, 085a, 090b. Separate
replay on all later S19A dates, alphabetically first tag per date.
All remaining tags check competing credits only. Never pool development
and replay. Deal in recorded roles, without assuming receipt by B.

In each REC sort all marked wearer starts. Require consecutive P and
C fully observed, ≥3 clicks, C starts within 10 s after P finishes.
Require span separation ≥20 ms and shape separation ≥0.015. These are
fixed measurement contrasts. Choose the earliest third click of any
nonwearer series starting after C ends, with third click within 10 s of
C's end. No other onset from A's first through third. B must not have
restarted by this decision. Take its immediate next marked call N
within 10 s, requiring ≥3 clicks. Never skip a failed return. Use
only the A prefix for prediction. Unknown coverage never means silence.

Require valid positive complete intervals on B, consistent focal
and role flags on all four, and whole B series before the 30 s
pre-release cutoffs from [listener.py](../listener.py) where defined.
Reject disputed B credit (another tag, same date and count, all gaps
within 2 ms), A prefix matching a B prefix within 2 ms on both gaps,
or another row's pulse within 2 ms of any of the twelve opening clicks
on this tag. These are retrospective quality checks. Exclude exact
ties in either A choice or the target. Count every rejection.
Check ≥250 ms lead, disjoint rows, and A with complete gaps matching
a focal series on another tag (same rule). This last proxy cannot
verify identity, direct paths or hearing.

## Scoring and attempts at refutation

Primary metric is the fraction correctly choosing the closer of P and
C for N, averaged equally by date. Report the **disagreements** between
shape and tempo separately and split by which choice is older.
Also score absolute error in milliseconds. Use a cyclic one-place
replacement of A's shape within REC preserving B history and A tempo.
Report movable cases. Compare a local habit control, choosing the
tempo nearest the median of B's previous up to five complete opening
spans through C in REC. No fitted parameters. Report date omissions,
all row locators and a separate calculation from the source.

Given ≥30 scored cases across ≥4 dates with ≥12 disagreements across
≥3 dates and both disagreement directions represented, retire the
shape choice if it fails to beat either C or A tempo on primary
accuracy. A candidate needs ≥5 percentage points over both, higher
accuracy than the habit and rotated controls, every date omission
positive over both, agreement of the absolute errors and improvement
on the later replay. Otherwise inconclusive. No claim about addressed
signals without independent source assignments and new encounters.
