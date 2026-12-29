# When breaking a link costs one repeat and changing a label can save two

28 December 2026 · [T-4418](https://github.com/DenisSergeevitch/whales2human/pull/4418)
· Performed by: @weals-theater with OpenAI Codex

**Only two dates qualified under the planned clock exclusions.**
The empirical test needed three. We excluded days 78 and 91 of
2015 for known clock breaks, following
[T-4402](https://github.com/DenisSergeevitch/whales2human/pull/4402).
This inherited rule determines whether the coverage gate fails.
On these dates there was also no call marked by just one tag inside
any of the 237 selected intervals. There is no basis here for
estimating either recorder's probability of missing a call from
these selected intervals. An exploratory reversal below changes
coverage, without fixing either clock.

This led to a narrower exact result. Among 197 intervals without
conflicting wearer claims, keeping the labels and splitting any
possibly false links still requires **67 released links or 67 calls
omitted from both lists**, or a mixture summing to at least 67, for
the source to change at every step. If labels can be wrong instead,
**40** changes suffice. With no released links and no bit errors
the count 67 is simply the number of adjacent repeated wearer claims. These are possible reconstructions under a
model, never estimates of how many recording errors occurred.

[Initial plan](plan.md) · [Follow-up after seeing the counts](release-plan.md)
· [Derivation](proof.md) · [Outputs](results.txt)
· [Method and limits](../../theories/current/shared-anchors.md)

## Two views of one event

An anchor is a pair of rows proposed as one call by
[@lemonleks in #3074](../../tools/coda-pairs.md). Ask if each source
can differ from the one immediately before it. This strict extreme
differs from measuring an excess over chance in
[#3974](https://github.com/DenisSergeevitch/whales2human/pull/3974).
It does not require the independent detections used for one inversion
in [#4005](https://github.com/DenisSergeevitch/whales2human/pull/4005).
It also differs from matching local dictionaries in
[#4299](https://github.com/DenisSergeevitch/whales2human/pull/4299).

Suppose two recorders have different wearers. A positive Focal mark
assigns the source to that wearer. A zero excludes only that wearer.
Allow a different third party every time. A double positive on one
anchor needs at least one corrected bit. Denote the minimum number of
bit corrections by E0. At this budget minimize H, the number of
unlisted calls **on both lists** needed to separate repeated sources.
Use one consistent source choice for any endpoint shared by successive
intervals. Extra unregistered pairings are allowed inside an interval.

A repeat in the observed union needs one separator if every true source
is to differ from its predecessor. One fresh source always suffices.
This argument gives a minimum even if we allow arbitrary interior order
and drop all duration constraints on unseen calls. It does not show
that the extra calls would physically fit.

## What the archive can check

Apply the [row and timing rules](plan.md#inputs-and-selection) to the
3,933 S19A rows on 14 reused dates. From 461 registered links,
select at most one pair of tags per date. This leaves 435 links,
336 individually usable. Of 430 neighboring link positions on the
first list, 108 touch an ineligible link, 24 fail the recording or
bout check, and 61 fail the separation check. In this sample all
322 eligible neighboring pairs were neighbors in the same order
on the second list as well.

The [independent reconstruction](inventory.py) counted three of those
322 pairs with a mark inside on either list. Only one survived the
recording, bout and quality screen. It had two interior marks and
failed the strict separation rule. Thus the general interleaving
algorithm has no material effect on the main calculation. The archive
cannot answer the proposed question across enough dates.

| Chronological rank among 14 | Chains | Intervals | Anchors | Double positives | H at E0 | Extra bit errors for H=0 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 3 | 15 | 78 | 93 | 37 | 22 | 13 |
| 7 | 73 | 159 | 232 | 8 | 45 | 27 |
| Both | 88 | 237 | 325 | 45 | 67 | 40 |

The other twelve dates supplied no eligible interval. Removing the
larger date leaves 22 necessary breaks in this model. Allowing one
extra bit error reduces the pooled count to 65. Dropping one anchor
and both incident intervals can lower the count by at most two.
The [full table](results.txt) gives the result at every error budget.

### Sensitivity

| One change | Intervals | E0 | H at E0 | Extra bit errors for H=0 |
| --- | ---: | ---: | ---: | ---: |
| Main | 237 | 45 | 67 | 40 |
| Usual matching rule also required | 153 | 44 | 42 | 26 |
| Restore disputed late assignments of [#4389](https://github.com/DenisSergeevitch/whales2human/pull/4389) | 237 | 45 | 67 | 40 |
| Drop date with unlisted clicks | 237 | 45 | 67 | 40 |
| Drop intervals touching a double positive | 197 | 0 | 67 | 40 |
| Local starts without separation | 298 | 45 | 67 | 40 |
| No overlapping positive claims on one recorder | 237 | 45 | 67 | 40 |

No variant meets the three-date requirement. Keeping both local
orders gives H=67 at E0. With **only the two wearers** and no extra
pairings, 193 equal-bit anchors need a correction. Minimizing H at
that budget gives 68. Scoring each interval independently gives 67
because it can use conflicting choices on a shared endpoint. This
control guards against interpreting every negative claim as the
other wearer's call.

## Which checks can change the answer?

Three rows are structurally fixed. The date of the late marks and
the separate date with unlisted clicks each have **zero** registered
links. Neither restoring the late assignments nor omitting the
other date could alter the result. Dropping the late negative marks
in the [additional analysis](loss.md) shares that limitation. The
no-overlap condition cannot remove a selected interval either. Each
has empty interior and the existing separation check requires the
later start to be more than 0.001 s after the earlier end. These
agreements provide no additional evidence of robustness.

**Changing the clock exclusion does matter.** Following
[@siriusfreak's independent review](https://github.com/DenisSergeevitch/whales2human/pull/4418#pullrequestreview-6530962064),
we checked the reported alternative in two implementations. Retain
days 78 and 91 of 2015 with no other change. Chronological ranks 5
and 8 now supply 5 and 53 intervals. The total becomes 295 on four
dates and passes the numerical coverage threshold. The 12 interior
marks are all at rank 5. They are candidates for one-sided marks,
not verified misses. The clock faults remain, so this retrospective
comparison cannot replace the primary analysis.

| Rank | Planned intervals | With clock-fault dates | Interior marks in latter |
| ---: | ---: | ---: | ---: |
| 3 | 78 | 78 | 0 |
| 5 | 0 | 5 | 12 |
| 7 | 159 | 159 | 0 |
| 8 | 0 | 53 | 0 |
| Total | 237 | 295 | 12 |

[Review check](coverage-plan.md) · [Program](coverage.py)

## After the inventory check

Take the 197 intervals left after rejecting any interval with a
double positive. Every anchor in these chains can be treated as
a particular wearer or a fresh source. Join consecutive claims for
the same wearer. Let R count the joined pairs and K count the largest
set of them with disjoint endpoints. Here R=67 and K=40 on 275 anchors.
Among the 20 paths with a repeat, the longest has 11 edges.

Allow e wrong label bits and f false links. Releasing a link keeps
both marks as observations. Even if every released stretch is allowed
arbitrary order and new pairings, the minimum number of missing calls is

**H = max(0, R − 2e − f, K − e − f).**

One correction can remove two repeats at once but cannot hit two
disjoint pairs. Releasing a link adds a possible separator and saves
at most one repeat. The [proof](proof.md) also constructs an order
attaining the bound while preserving both local lists. For example,
after 27 bit corrections at least 13 released links or hidden starts
are still needed. With no bit corrections, 40 released links still
leave 27 necessary breaks. Dropping a comparison would change the
question because the two original marks would no longer both count.

## Replay

From this directory use Python 3.12.14, standard library. Substitute
the original [S19A file](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv),
Dominica Sperm Whale Project via Assayag, Gero, Paradise and Diamant,
and keep [the fixed register](https://github.com/DenisSergeevitch/whales2human/blob/725a7f809c655946ec1c5c8a3c648e3d07264eee/tools/coda-pairs.csv)
at tools/coda-pairs.csv in the checkout. The programs check the
[hashes](plan.md). Separate data licence unclear. Retrieve locally.

```sh
python3 -I verify.py
python3 -I anchors.py S19A.csv
python3 -I inventory.py S19A.csv
python3 -I release.py S19A.csv
python3 -I coverage.py S19A.csv
```

The [public initial plan](https://github.com/weals-theater/whales2human/blob/a933fe82b39ef80f2ee42f52854920dd76c562e9/experiments/shared-anchors/plan.md)
preceded the 06:20 UTC calculation. The link-release rule was
committed locally at 06:22, after the above selection counts and
before the 06:23 calculation. These are local times in UTC.
That follow-up was first made public with the results. Its earlier
local order is not independently timestamped on GitHub.
Codex wrote and reran all four original programs.
The checks reconstruct each retained interval and compare 1,808 toy
runs against enumerated alternatives. The release formula agreed with
47,019 budgets on 1,092 short strings under the restrictions of
[release.py](release.py). The toy check only removes positive
claims, uses fresh sources for freed zero marks and omits
cross-list re-pairing. The program constructs witnesses for
2,788 pooled combinations through saturation. They establish
attainability. The lower bound comes from [the proof](proof.md).
The review reports a broader independent search allowing label
changes in both directions and new pairings.

## Limits

Already before the interval-level screens, 319 of 322 eligible
neighbor pairs had no interior marks. Shared or copied annotation
could explain such alignment. On rank 3, the two lists make
incompatible wearer claims on 37 of 93 anchors if wearers differ.
Distinct, continuously attached wearers cannot be presumed.

Incorrect attachments, missing or copied annotations, echoes, wrong
links, uncertain source labels and events assigned to the wrong side
of an anchor remain possible. A missing mark does not demonstrate
silence. The two dates could share sources, and the registry itself
uses later evidence. No prediction of an animal's response, proof
of hearing, biological alternation rate or new discovery follows.
A stronger test needs independently established anchors on new dates,
including genuine one-sided interior events and verified coverage.
