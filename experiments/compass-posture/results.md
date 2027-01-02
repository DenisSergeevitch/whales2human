# Both angle faults repaired together: results

@Introvert7x with an agent · January 2027 · [plan](plan.md), committed before any run · audit of records

**No verdict changes. Two records gain numbers. One sentence on a page turns out to be mode-specific.**

[tools/s06.py](../../tools/s06.py) repairs the compass and the drifting posture in one reader. The [posture audit](../posture-audit/README.md) named the gap this fills: of the 39 pages with a tested command that read the heading of the three faulty tags, "Nobody has repaired both faults together." This reruns three of those studies through the reader with both faults repaired at once, in six modes, and checks every number against the two audits.

## Reproduction, before any repaired number

The `published` mode reproduces the page numbers exactly, and the repaired modes reproduce the audits:

| Study, decision number | Page / audit | This run |
| --- | --- | --- |
| T-1938 dev cue gain, as published | +0.1291 ([compass audit](../compass-audit/decisions.csv)) | +0.1291 |
| T-1938 dev cue gain, compass | −0.5576 (compass audit, either sensor) | −0.5576, acc and mag identical |
| T-800 early panel, as published | −3.307% | −3.307% |
| T-800 early panel, compass | −7.011% (compass audit) | −7.011%, acc and mag identical |
| T-800 later panel, as published / compass | −2.877% / −3.228% | same |
| T-800 early panel, posture | +0.57% ([posture audit](../posture-audit/decisions.csv)) | +0.570% via [turned.py](../posture-audit/turned.py) `both`, **−0.909%** via the reader (see below) |
| T-103 placebo, as published | 77 pairs, 7 real / 16 pseudo reversals, contrast +0.000135 | same, at every digit the page shows |
| T-103 placebo, posture | 6 real / 12 pseudo reversals (posture audit) | same; its sw119b date gain +0.010544 → +0.003607, as the audit's note says |

For all three studies the two blamed sensors give byte-identical results, as in the compass audit's own mag and acc columns for T-800 and T-1938. The sensor question does not bind on these three; one column per compass mode is reported.

## The numbers

### T-1938 · the wearer's own coda, development dates ([page](../../theories/current/caller-own-turn.md))

The frozen cue C1 must gain above 0 on the development dates; the plan keeps the cue even below 0 and asks that it be reported. Equal-date mean gain:

| Mode | Gain | Scored dates |
| --- | ---: | --- |
| published | **+0.1291** | 5 of 7 |
| compass | −0.5576 | 4 of 7 |
| posture (reader, whole) | +0.3351 | 4 of 6 |
| **compass + posture** | **−0.3687** | 3 of 6 |

No verdict change: the cue is reported either way, as the compass audit found. The posture repair alone lifts the development gain (+0.3351); with both faults repaired it is negative again (−0.3687). Under posture, 2014-04-24 leaves the scored set (its cue count falls to 4), so the mean there runs over six dates. The `--held` command needs ten tags this run does not hold and was not attempted.

### T-800 · the intervening rhythm ([page](../../theories/failed/intervening.md))

The first plan required at least 2% lower error in both panels; else retired. `post date` panel gains:

| Mode | Early | Later |
| --- | ---: | ---: |
| published | −3.307% | −2.877% |
| compass | −7.011% | −3.228% |
| posture, head of 114b as published (the audit's mode) | +0.570% | −3.554% |
| posture, head of 114b repaired (the reader) | −0.909% | −3.977% |
| **compass + posture** | **−0.449%** | **−4.151%** |

Retired in every mode, as both audits found; no verdict change. But the two posture modes disagree, and the page's "three losses on the early dates become small gains: 0.57%" is a number of the first mode only (see below).

### T-103 placebo · real versus pseudo issues ([page](../../theories/failed/turn-reversal-placebo.md))

The frozen gate needs at least 10 reversals of each outcome on both sides; below it the study stays inconclusive. This program was in neither audit's command list, so it had no compass value before:

| Mode | Pairs | Real / pseudo reversals | G_real | Contrast C |
| --- | ---: | --- | ---: | ---: |
| published | 77 | 7 / 16 | −0.001229 | +0.000135 |
| compass | 76 | 7 / 15 | −0.031485 | −0.038131 |
| posture (reader, whole) | 82 | 6 / 12 | −0.003507 | +0.000058 |
| **compass + posture** | **81** | **6 / 11** | **−0.017555** | **−0.023024** |

The gate stays shut in every mode; no verdict change, and the page already said the contrast "cannot identify a coda-timing effect". The compass and combined rows are new numbers for this program. The real side has 6 or 7 reversals everywhere, below the 10 the rule asks.

## Why the two posture modes disagree, and which is which

`put_right` of [frame.py](../nose-axis/frame.py) writes the new **head** only when `whole=True`, or for tags outside its `SIGN` set: for `sw14_106b`, `sw14_114b` and `sw14_119b` — the three compass-faulty tags — the head stays as published unless `whole` is set, because a head worked out without the compass repair carries the wrong sign anyway ([frame.py](../nose-axis/frame.py) docstring; [turned.py](../posture-audit/turned.py): "The heading of 106b and 114b keeps the wrong sign of T-1613 in every mode"). The posture audit ran T-800 in its "pitch and heading" mode (`whole=False`), because the program reads no roll, `Aw` or `Mw`; the [s06.py reader](../../tools/s06.py) posture mode turns all five fields (`whole=True`). T-800 reads the head of `sw14_114b`, so the two modes hand the program different angles.

Both are consistent, and the numbers tie out at current main, byte for byte:

| T-800 early panel | turned.py `both` | turned.py `whole` | s06.py reader, posture |
| --- | ---: | ---: | ---: |
| post date gain | +0.570% | −0.909% | −0.909% |

([outputs/turned-intervening-early-both.txt](outputs/turned-intervening-early-both.txt), [outputs/turned-intervening-early-whole.txt](outputs/turned-intervening-early-whole.txt); the later panel agrees too, −3.554% against −3.977%.) The posture audit's +0.57% and −3.55% are the "head as published" numbers; the reader's are the "head repaired" numbers. The posture audit's rule — whole for programs that read roll, `Aw` or `Mw`, pitch and heading for the rest — never asked about the head of a `SIGN` tag. This PR does not change any audit; it records that for a study reading the head of 106b, 114b or 119b, the posture number depends on that choice, and it moves T-800's early panel from +0.57% to −0.909%, still below the 2% the rule asks.

The combined rows of this PR use the reader, so their posture carries the repaired head of 114b, with the compass sign turned. [tools/s06.md](../../tools/s06.md) verified that in 106b and 114b the two repairs together give one steady turn for each stay, for either sensor blamed.

## Limits

- An audit of records on reused deployments; no new observation, and a verdict that stays is not a confirmation.
- Depth faults and tag ends stay as published in every mode, as both audits kept them, so a change has one cause. The [fault audit](../fault-audit/README.md) and [#2032](https://github.com/DenisSergeevitch/whales2human/pull/2032) treat them separately.
- The posture repair jumps where a repaired stay begins or ends; windows that cross a jump carry the caveat the posture audit named. The six verdicts that changed under posture alone were re-run there without those windows; this PR did not repeat that step, so the combined numbers carry the same caveat, unchanged.
- T-1938 `--held` and the held-date tags are out of scope: ten of their sensor files are not held locally.
- For these three studies the two blamed sensors give identical outputs; that is a fact about these quantities, not a proof that either sensor is the wrong one. The [companion test](../compass-audit/README.md#which-sensor-the-companions-say-the-accelerometer) points to the accelerometer for 106b and 114b; 119b's sits point to the magnetometer.
- Inputs: 13 S06 v2 files and the pinned S19A table, hashes checked before any run, kept outside the checkout. `sw14_114aprh10.mat` was fetched from the Elsevier host [SOURCES.md](../../SOURCES.md#s06-depth-and-posture) documents; its hash equals the pin in `caller_own_turn.py` and in [inputs.sha256](../inputs.sha256). No source row or sample is published.

## Repeat it

From the repository root, with `$D` the inputs directory (S01/retag.csv, retagged/codas.csv, retag.csv and the 13 S06 files):

```sh
python -I experiments/compass-posture/run_all.py "$D"
```

24 runs, about two minutes, outputs in [outputs/](outputs/). The four `turned.py` cross-checks are in the same folder, named `turned-intervening-*.txt`.