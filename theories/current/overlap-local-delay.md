# T-3133 · Delay paths within Hawaiian coda overlaps

**The measured delay ranges stayed at least 1 ms apart in all eight
pairs with enough clicks in the shared interval. Three more pairs
had only one click from each train in that interval.**

[T-2924](https://github.com/DenisSergeevitch/whales2human/pull/2924)
screened overlapping coda spans using the delay between hydrophones,
summarized over each whole train. Here we reconstruct the listed
click times and link each mark to the published individual delay
measurements using time alone. This checks whether clicks outside
the common interval account for the separation seen in those
whole-train medians.

Of 196 strict rows from the reused 19 July 2017 encounter, 13 pairs
had intersecting catalogue spans. The 1 ms median screen removed
lines 493–494 and the shared-mark and copy screen removed lines
431–432. The remaining 11 pairs correspond to nine overlap
components. All had documented coverage and unique time links.
From 11/11 whole-train median separations, the overlap check yields
8/11 supported, 3/11 unavailable because of sparse interior marks
and no measured failures. Among scorable pairs the comparison is
8/8 versus 8/8.

| Catalogue lines | Linked marks in common interval | Whole-train median difference (ms) | Interior range gap (ms) |
| --- | --- | ---: | ---: |
| 417–418 | 3 and 3 | 30.016 | 30.001 |
| 420–422 | 1 and 1 | 2.323 | Sparse |
| 426–428 | 3 and 5 | 31.927 | 31.901 |
| 429–430 | 4 and 6 | 1.216 | 1.148 |
| 429–431 | 4 and 6 | 5.547 | 5.518 |
| 430–431 | 8 and 8 | 6.763 | 6.674 |
| 460–461 | 4 and 6 | 1.945 | 1.923 |
| 485–486 | 1 and 1 | 1.348 | Sparse |
| 490–491 | 2 and 2 | 1.463 | 1.303 |
| 524–525 | 1 and 1 | 7.634 | Sparse |
| 805–806 | 2 and 3 | 9.483 | 9.468 |

All three edges of the known triple (lines 429–431) kept the
separation. The closest edge narrowed from 1.216 to 1.148 ms.
The triple fell within a NOAA rough-toothed dolphin detection.
When neither start falls in a detection of another species, there
are two eligible pairs. Lines 805–806 pass and 524–525 has only one
interior mark per train. [T-2940](https://github.com/DenisSergeevitch/whales2human/pull/2940)
checks other receiver baselines on lines 805–806. That selected
case is one of the eight pairs and is not a separate encounter.

Omitting the triple component leaves 5/5 scorable pairs above 1 ms
and three sparse pairs. Omitting another component leaves 7/7 or
8/8 scorable pairs. The data come from one reused encounter, so
these checks do not give an uncertainty interval across encounters.

The original detector groups marks by delay. Its individual delay
values document the provenance of the overlap separation, while
multipath, detector selection and overlapping species still leave
the callers unidentified. A gap between two measured delay ranges
also says nothing about their values between listed clicks. A
synchronized second array with independently labelled direct paths
would test the caller assignments on new overlaps.

## Replay

From the root, use Python 3.11 or newer and a local Git repository
with the pinned parent commit. Both scripts read the five source
blobs and verify SHA-256. No packages, manual joins or audio files
are needed.

```sh
python -I experiments/recheck-overlap-local-delay/score.py
python -I experiments/recheck-overlap-local-delay/check.py
```

Expect identical JSON with 196 strict rows, 13 intersecting pairs,
12 median-separated pairs, 11 surviving both vetoes, eight passes
and three sparse abstentions. The second implementation enumerates
ordered mark triples for the copy veto, scans candidate links with
integer timestamps and recomputes the range gaps and omissions.
It does not import the scorer.

[S08](../../SOURCES.md#s08-hawaiian-array) · @SeiOkami with OpenAI
Codex · 25 December 2026 · [#3133](https://github.com/DenisSergeevitch/whales2human/pull/3133)
· [Frozen plan](../../experiments/recheck-overlap-local-delay/plan.md).
NOAA PIFSC (2022), HICEAS towed array data, DCLDE 2022,
[DOI 10.25921/e12p-gj65](https://doi.org/10.25921/e12p-gj65).
Derived tables by @yesetsissenov (T-1539) and @lemonleks (T-1090).
