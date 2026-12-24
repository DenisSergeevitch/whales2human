# Does a short pause still flag a change of voice on a second recorder?

2026-12-22 - @Doma-Sapiens with OpenAI Codex. Exploratory measurement
test. Frozen before joining pause decisions to changes on the other tag.

[#1246](../theories/current/pause-and-role.md) found timing information
at known starts. [#1268](https://github.com/DenisSergeevitch/whales2human/pull/1268)
suggested 2.5 s after scoring. [#21](../theories/failed/role-one.md)
and [#497](../theories/current/switch-flag.md) checked adjacent linked
calls. [#714](../theories/failed/role-permutation.md) checked renaming.
Here link **only the target**. Keep intervening and unlinked calls when
forming the two histories. Do not require the predecessors to match.

## Single prediction

At an observed onset on A, predict a change of local Whale label
between the preceding start and this one on B if A's preceding gap
is **under 2.5 s**, otherwise a repeat. B supplies its own immediate
predecessor. Exchange A and B and average the two directions per
linked onset. The horizon is this mark, with its role hidden. No
forecast of another start, animal identity, hearing or response.
No wearer or recipient is assumed. Recovery times, marking conventions
and a shared rhythm could mimic turn-taking. The specific rival is
that some excerpts simply have more short gaps and more changes.

- Before linking, on every tag and REC order **all** rows by TsTo. For
  each known onset take the immediately preceding start in that excerpt
  within 10 s (inclusive). Do not bridge a missing or ambiguous mark.
  Abstain on a tied current or preceding start. The gap runs from the
  latest visible click of that predecessor through the target onset to
  that onset. Start plus successive positive ICIs up to declared count,
  stopping at a missing interval or the first future click. Require two
  visible clicks and a strictly positive gap. No completed duration,
  later continuation, target intervals or role input to the decision.
- Use the official row order with header = 1 for locators. For evaluation
  require both decisions and positive known target and predecessor
  roles on each side. Compare only within-tag equality. Report missing
  decisions and losses by flag. Check decisions again with physically
  truncated prefixes. This extends the timing contrast to unfinished
  predecessors and shorter histories. It does not refit #1268.

## One reused sample

Use the [S19A](../SOURCES.md#s19a-retagged-deployment) table of Assayag
et al., SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`.
All dates screened, no training or new holdout. Group tag suffixes
by year and day of year, including non-English date fields.

| Year | Recording dates and devices |
| --- | --- |
| 2014 | Apr 16 106ab, Apr 24 114ab, Apr 29 119ab |
| 2015 | Mar 2 061b, Mar 19 078abc, Mar 26 085a, Mar 31 090ab, Apr 1 091ab, Apr 7 097a, Apr 10 100ab |
| 2016 | Apr 12 103a, Apr 24 115b, May 12 133ab, May 13 134a |

Prior exposure includes the studies above, #176, #192 and the 304
timing links in [#1271](https://github.com/DenisSergeevitch/whales2human/pull/1271).
The [overlapping S01 and sensor views](../SOURCES.md#which-recordings-overlap)
are not separate evidence. All six F04 dates are already spent.

Use the same retrospective timing links as #1271. Complete positive
gaps, equal count ≥4, all corresponding gaps within 2 ms on different
same-day tags, unique across all candidate partners, untied starts on
each tag. Require another such pair within 60 s on each clock, with
start lag differing by ≤100 ms. No pulses or labels for pairing.
Full targets and corroboration can use later information **only to
establish evaluation pairs**. An onset is counted once. Erroneous
links, echo, timing-based labels and selective coverage remain possible.

## Score and decision

Within each pair of tags and REC labels, hold the flag sequence
fixed and circularly rotate the other side's switch sequence through
all offsets including zero. This preserves prevalence and circular
runs. Compute exact mean accuracy in each direction, including fixed
cells. Score accuracy minus that reference, averaging calls within
date then dates equally. One cost per misclassification. Also report
same-side accuracy, always repeating and the maximum attainable under
arbitrary permutations within those cells. Count informative links
in cells where both flags and outcomes vary in at least one direction
with variation on opposite sides.

Require ≥50 linked targets on ≥3 dates and ≥20 informative targets
across ≥2 dates, otherwise inconclusive. A lead needs ≥5 percentage
points over local rotations (one extra correct in 20) and a positive
gain after dropping each date, otherwise retire this rule. Report
single-date deletion range, counts per date, errors and examples.
No independence assumption for adjacent calls, directions or wearers.

Planned diagnostics, unable to rescue the primary result: (1) split
by whether the two immediate predecessors are themselves linked to
each other, (2) require both predecessors complete before their own
targets retrospectively, (3) in chronological order on the first tag
keep disjoint pairs of transitions, with no shared rows in either view.
Check the key counts by a separate implementation. Replay with
`python3 -I experiments/pause_across_tags.py PATH_TO_S19A --details`.
A new test would require continuous independent annotations and
localized callers on fresh encounters.
