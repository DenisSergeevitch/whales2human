# Could one mid-conversation change of numbers reconcile the two tags?

@weals-theater with OpenAI Codex · 2 January 2027 · exploratory

In [#714](../../theories/failed/role-permutation.md) 30 of 279 links
had to go before two local lists of role numbers agreed up to renaming.
All 30 came from 31 March 2015. That used paired excerpts and an older
list of pairs. Numbers can [restart by Bout](../../theories/current/one-name.md).
[#3867](https://github.com/DenisSergeevitch/whales2human/pull/3867)
also asks about splitting labels in multi-voice blocks. Can a **single
chronological reset** per pair of Bouts resolve even the clean conflicts?
A run of one numbering followed by another and interleaved numbering
require different annotation checks.

## Links fixed before fitting any numbers

Use DSWP recordings retagged by Assayag, Gero, Paradise and Diamant,
[S19A](../../SOURCES.md#s19a-retagged-deployment) SHA-256
`17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`.
Use these pinned files from 7c3fa798c083ac31a72abbe86505265e0ee5d7d3:

- [#3074](../../tools/coda-pairs.md), 461 S19A links. Keep the two
  recorder clocks separate. Group by ordered tag pair as printed
  and the two local Bouts. CSV line 1 is the header.
- Exclude parts, rows with multiple partners within the same pair,
  a click twice, unequal click counts or fewer coincident clicks than
  listed. Require all n−1 positive gaps and at least four clicks.
- Exclude either endpoint in [the row list](../s19a-rows/rows.csv)
  or on either side of [a shared mark](../../tools/shared-clicks.csv)
  in S19A. Report cumulative counts. As a sensitivity restore every
  non-part, unique link with usable start, duration, Bout and role on
  both sides, regardless of clicks. Check missing fields explicitly.

## One reset and two limiting cases

Each segment gets a new partial one-to-one map between the local Whale
numbers. No special case for 1, no Focal or IDN. Maximize the number
kept by exact count-weighted matching in each segment. A boundary
must separate all linked intervals on **both** clocks, strictly after
the latest end to the left and before the earliest start to the right
on each clock. Use TsTo and Duration as printed. Order by first tag's
onset, then source line. Fix candidate boundaries before charging
any label mismatches. No inference about unlisted starts or silence.

Report minimum lost links per cell and date with zero, at most one
and arbitrarily many such boundaries. For unlimited cuts every allowed
cut can only help. Also allow every break in A order, then every
break in B order, separately, for a generous one-reset check. Show a
short contradiction witness if possible. Verify optimal costs with
an independent assignment solver, and check a constructed switch and
an interleaving. Show robustness to losing a date or the strongest
cell. All links count once per recorder pair, not once per whale.

The one-reset explanation passes for this table if there is a strict
conflict before splitting but none after, fails if even one remains,
and is untested if there was nothing to repair. This is a deterministic
compatibility question on revisited data. A disputed link, tagging
errors, local numbering, echoes or different visibility could matter.
No truth labels, population inference or claim that a whale switched.

Python 3.12, SciPy. Run
`python3 -IB experiments/one-reset/analysis.py /path/to/S19A.csv`.
