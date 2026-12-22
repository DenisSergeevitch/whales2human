# Plan: does the size of a coda predict when another voice starts next?

Owner @sergey-nechaev. Written by Claude Code before any outcome of this
question was computed. Track `[NEW]` until the draft has a number.

## Where the idea comes from

In pulsar timing, the size of a glitch in PSR J0537−6910 predicts the wait
until the next glitch and says almost nothing about the wait since the
previous one ([Melatos et al. 2018](https://arxiv.org/abs/1809.03064),
[Fuentes et al. 2019](https://arxiv.org/abs/1907.09887)). A relation that
runs forward in time and not backward separates "the event sets what happens
next" from "the event and its surroundings share a state". We borrow that
comparison, not the physics.

## The claim

- **Acoustic distinction.** A coda that is longer or shorter than the same
  local role's usual coda in that recording.
- **Caller.** The role A that makes the coda p. A role is the `Whale` label
  inside one `REC`. It is an annotation label, not an identified animal.
- **Recipient.** Any other role in the same recording. No claim is made
  about a tag wearer or about who heard what.
- **Prediction time.** The end of p.
- **Behaviour and horizon.** The silence until another role starts a coda,
  G+ = (first other-role start at or after the end of p) − (end of p),
  within H = 10 s.
- **Comparison.** The same measure in reversed time: G− = (start of p) −
  (last other-role end at or before the start of p), within H.
- **Unit.** The recording date.
- **Expected direction.** Another role starts sooner after a long coda, and
  the silence before p does not depend on its size. This follows the one
  earlier hint, a description printed in
  [#1055](https://github.com/DenisSergeevitch/whales2human/pull/1055): a coda
  longer than the caller's last one predicts was followed by another role
  slightly more often. The pulsar relation has the opposite sign (larger,
  then a longer wait). The test is two-sided.
- **Strongest competing explanation.** The caller chooses the size from
  where it stands in the exchange. Size then follows the silence before p,
  and the silence after p follows from the other role's own rhythm. Close
  behind: both roles share a state that makes codas long and exchanges dense
  on both sides.

## Data

[S01](../SOURCES.md#s01-dominica-dialogues) dialogue table, SHA-256
`1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2`. Columns
used: `REC`, `TsTo`, `Duration`, `nClicks`, `Whale`.

| Split | Dates | Tags |
| --- | --- | --- |
| Development | 2014-04-16, 2014-04-24, 2014-04-29, 2015-03-02, 2015-03-19, 2015-03-26, 2015-03-31 | sw106a/b, sw114a/b, sw119a/b, sw061b, sw078a/b/c, sw085a, sw090a/b |
| Later, already scored by F04 | 2015-04-01, 2015-04-07, 2015-04-10, 2016-04-24, 2016-05-12, 2016-05-13 | sw091a/b, sw097a, sw100a/b, sw115b, sw133a/b, sw134a |
| Outside S01, descriptive only | 2016-04-12 | sw103a from [S19A](../SOURCES.md#s19a-retagged-deployment), SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`, same five columns |

**All thirteen S01 dates are reused, so the S01 result is exploratory.** The
hint above was printed from both splits. No date is held out, and nothing
here can confirm a pattern. The reversed-time comparison and every number
below are new. Other S19A tags repeat S01 recordings and are not read. The
sw103a deployment has been used for other questions in this repository and
never for this one. One date cannot give a date-level test, so sw103a is
reported as a description with no reading attached.
[S04](../SOURCES.md#s04-may-recordings) (20 and 23 May 2018) is the
independent set that could test this rule. It is not scored here.

Second tags repeat the same exchange. Before anything is counted, each
recording that repeats a larger one from another tag on the same date is
dropped: at least four shared onsets and at least 80% of the smaller
recording at one common offset within 30 ms. All views of a date stay in
that date. Dates are whole in S01, so no partial date arises.

The table is a partial annotation. A silence is counted only between two
annotated codas of the same recording, and only when another role's coda is
found within H on both sides of p. Nothing is inferred from an empty stretch.
A coda missing from the annotation between p and its neighbour would lengthen
a measured silence. The test assumes this happens equally after long and
short codas.

## Who qualifies

A coda p with `Duration` > 0, made by a role with at least six such codas in
the recording, where

1. no coda of another role overlaps p (the intervals do not intersect),
2. another role's coda ends within H before p starts, and
3. another role's coda starts within H after p ends.

p is **long** if ln `Duration` is above the median over all codas of its
role in that recording, **short** if below. Codas at the median are dropped.

Overlapped codas are left out because the other role had already started.
They are counted and reported.

## Score

For a set of codas, Δ is the weighted mean over strata of (mean silence
after long codas − mean silence after short codas). A stratum needs both
classes. Its weight is n_long · n_short / (n_long + n_short).

- **Forward, Δ+.** Value G+. Strata: recording, role, and whether G− ≤ 2 s.
  This asks what size adds to what the past already says.
- **Backward, Δ−.** Value G−. Strata: recording, role, and whether G+ ≤ 2 s.
- **Asymmetry, D = Δ+ − Δ−.**
- **Anchor bound, m.** The same forward strata with `Duration` as the value.
  If the other role timed its start from the start of p and ignored its
  size, the silence after a long coda would be shorter by about m. An
  asymmetry no larger than m says nothing about size.

Each is computed per date. The test for Δ+, Δ− and D is the exact sign-flip
test over dates on the weighted mean of the date values, two-sided. A date's
weight is the sum of its stratum weights (for D, the mean of the forward and
backward sums). A within-stratum label shuffle (10,000 shuffles, seed
`20261223`) is printed beside it. It treats codas as independent, so it is
not used for the reading.

## Reading, fixed now

A date qualifies with at least ten long and ten short codas in forward
strata that hold both classes.

| Reading | Condition |
| --- | --- |
| Abstain | Fewer than 200 codas in forward strata that hold both classes, or fewer than five qualifying dates. |
| Size predicts the next start and not the previous one | p(Δ+) < 0.05 and p(D) < 0.05; \|Δ+\| > \|Δ−\|; Δ+ measured from the start of p has the same sign with p < 0.05; Δ+ has one sign on at least five qualifying dates (on all of them if fewer than six qualify); and Δ+ keeps its sign without the date holding the most codas. |
| Size follows the other voice, it does not lead it | p(Δ−) < 0.05 and p(D) < 0.05 with \|Δ−\| > \|Δ+\|. |
| A relation the test cannot attribute | p(Δ+) < 0.05 or p(Δ−) < 0.05, and neither row above holds. |
| No relation detected | Otherwise. |

This table is [revision 2](#revision-2-before-any-recording-was-scored). The
first commit of this file holds the table as first written.

**The prediction fails** on any reading but the second. Only the second
reading would justify a held-out test, and it would still be exploratory.

## Checks, fixed now

Reported beside the primary, none of them can change the reading:
H = 5 s and H = 20 s; only neighbours with no coda of p's own role inside
either silence; click count in place of duration (more or fewer clicks than
the role's median); development and later dates separately; role 1 only;
without the date holding the most codas; the share of the largest recording.

The scorer first runs on synthetic worlds with a known answer: no relation,
a shared state, a caller that chooses size from the silence before, an other
role that times its start from the start of p, and an other role that
starts 0.5 s, 1 s or 2 s sooner or 0.5 s or 1 s later after long codas. The share of each reading in
each world is reported, so the smallest effect the rule finds is stated as
a detection rate and not as a significance threshold.

## Already seen

The S01 table has been read for
[#1002](https://github.com/DenisSergeevitch/whales2human/pull/1002),
[#1027](https://github.com/DenisSergeevitch/whales2human/pull/1027),
[#1034](https://github.com/DenisSergeevitch/whales2human/pull/1034) and
[#1055](https://github.com/DenisSergeevitch/whales2human/pull/1055), all
unmerged. From #1055 I know the hint above (2.0% on development dates,
p = 0.043 uncorrected; 3.4% on later dates, p = 0.13). For sw103a I counted
rows per role and how many successive same-role codas exist. No silence
after or before a coda was computed for either source before this plan.

## Revision 2, before any recording was scored

The scorer ran on synthetic worlds first, 200 of each kind, seven dates,
long codas 0.42 s longer than short ones. No real recording had been scored.
The table as first written failed two of them.

| World | "Size predicts the next start" under the first table | Under revision 2 |
| --- | ---: | ---: |
| No relation | 0 of 200 | 0 of 200 |
| Shared state | 1 | 1 |
| Caller chooses size from the silence before | 6 | 0 |
| Other role times its start from the start of p | **32** | 0 |
| Starts 0.5 s sooner after long codas | 34 | 0 |
| Starts 1 s sooner | 149 | 65 |
| Starts 2 s sooner | 199 | 197 |
| Starts 0.5 s later | 36 | 65 |
| Starts 1 s later | 169 | 179 |

Three changes follow.

1. **The anchor guard.** The first table asked for \|D\| > m. When the other
   role timed its start from the start of p and ignored its size, D came out
   close to −m and passed in 32 of 200 worlds. Revision 2 asks instead that
   Δ+ keep its sign and stay below 0.05 when the silence is measured from
   the start of p. m is still printed.
2. **Forward must be the larger side.** When the caller chose size from the
   silence before, 6 of 200 worlds read "size predicts the next start" on a
   chance forward result. Revision 2 adds \|Δ+\| > \|Δ−\|, the mirror of the
   condition in the next row.
3. **A name.** "Size goes with the surroundings on both sides" becomes "a
   relation the test cannot attribute". The row also catches a start timed
   from the start of p and effects too small to pass the guard.

**What the revised rule can and cannot find.** A start that comes sooner
after a long coda by less than the coda's extra length cannot be told from a
start timed from the beginning of the coda. With a 0.42 s difference in
length, the rule finds a 2 s advance in 197 of 200 worlds, a 1 s advance in
65 and a 0.5 s advance in none. It finds a 1 s delay in 179 and a 0.5 s
delay in 65. These rates come from worlds of 2,240 codas on seven dates with
exchanges denser than the annotation may be. They are a guide, not the power
on S01.

`python3 -I experiments/size_wait.py --calibrate 200 --guard bound` prints
the first column, `--calibrate 200` the second.
