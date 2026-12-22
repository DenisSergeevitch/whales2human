# Upward posture and the next marked entry

**Unresolved for lack of comparisons.** Among 966 wearer codas on seven
development dates, none ended during the specified return toward horizontal.
Twenty holds preceded clean switches. The matched timing difference and
its rotated control are undefined. We cannot infer faster or slower entry.

[Plan](head-hold-plan.md) at `d40f0ab9` · [Replay](head_hold.py).
This asks about timing after the wearer's final click. Related work
predicts [pitch crests from starts](https://github.com/DenisSergeevitch/whales2human/pull/683)
and considers [pitch and spectral labels](https://github.com/DenisSergeevitch/whales2human/pull/1066).

## Where support disappears

We used [Sharma et al.](../SOURCES.md#s01-dominica-dialogues) with
[Assayag et al.](../SOURCES.md#s19a-retagged-deployment) for label checks
and [Jacobs et al.](../SOURCES.md#s06-depth-and-posture) for posture.
One primary view per date yielded 103 REC segments, 2,491 codas and
13,973 marked clicks. Remove 1,525 other-role rows, 58 invalid or
disputed wearer rows, 158 without enough history and 400 with overlapping
marks. Of 350 left, 294 began the two-second comparison below 10°.
Of the other 56, two finished between categories and 54 held upward.
Six holds ended the marked sequence, two had ambiguous successors,
22 continued with the wearer and four missed the time window.
The remaining 20 were followed by another role within 0.1–5 s.

| Tag | REC | Median pitch ascending / descending (°) | Return positions on sensor grid | Holds before / after switch requirement | Returns before / after |
|---|---:|---:|---:|---:|---:|
| 106a | 8 | 38.20 / −50.07 | 236 | 0 / 0 | 0 / 0 |
| 114b | 6 | 33.35 / −46.13 | 350 | 6 / 3 | 0 / 0 |
| 119a | 8 | 35.43 / −51.08 | 201 | 0 / 0 | 0 / 0 |
| 061b | 23 | 42.28 / −54.54 | 342 | 35 / 12 | 0 / 0 |
| 078a | 8 | 41.01 / −55.63 | 261 | 3 / 2 | 0 / 0 |
| 085a | 27 | 49.30 / −53.93 | 264 | 4 / 2 | 0 / 0 |
| 090a | 23 | 34.50 / −45.14 | 461 | 6 / 1 | 0 / 0 |

All tags passed the pitch sign check. Moving both windows 0.2 s earlier
left these eligible counts unchanged. No deletion, including removal of
061b, can supply a pair. With zero pairs against ten required on four
dates, uncertainty about the difference cannot be estimated. Matching on
previous movement, depth, call shape and activity never had two groups.

After scoring, we scanned the entire retained sensor grid with the same
two means. Only 2,115 of 2,238,075 overlapping positions met the return
definition. These are correlated positions across dive phases, unsuitable
as a null for calling times. Even before exclusions, the earlier alignment
found only S01 row 1997. It started at 643.7129 s on 090a while row 1996
continued until 644.31249 s. Treating a subsequent mark as the first
entry would overlook that overlap.

## Replay and limits

From the repository root with Python 3.11+, NumPy and SciPy, place the
pinned S01 CSV, S19A table as Assayag/roles.csv and seven S06 v2 PRH files
in their respective folders under ../inputs. The loaders verify
[hashes](inputs.sha256) and the [S19A pin](masked.py).

```sh
../inputs/env/bin/python -IB experiments/head_hold.py ../inputs
```

Codex implemented the plan and an exhaustive second pass using scalar
window sums and all possible successor pairs. It asserts the same counts
before switching and the same retained IDs, states and waits per REC at
both alignments. Both passes share loaders and observations.

Role 1 is local to the tag. The masked loader checks agreement within
1 ms on start and first two gaps and screens disputed cross-tag marks.
This retrospective screen cannot verify direct paths, exclude echoes or
identify a listener. We assume file seconds align to sensor sample zero.
Sign agreement cannot validate absolute horizontal, tag stability or
subsecond timing. No travel delay is known. Missing marks cannot imply
silence. Common dive phase, preparation and detection remain plausible.
Seek synchronized paired tags with independent caller labels and enough
returns during calls before estimating this conditional association.
