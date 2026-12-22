# Plan · Does synchrony between voices build up during an exchange?

**Frozen before any early/late statistic was computed.** Base commit of `main`: see the commit this file arrives in. Input: [S01](SOURCES.md#s01-dominica-dialogues), SHA-256 `1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2`.

## The question

Read together, the merged results split cleanly. Everything that held concerns one call's own structure or the caller's own behaviour ([W01](discoveries/closing.md), [W02](discoveries/dive.md), [W04](discoveries/fourth-click.md)), or a joint change too fast to be a reply ([W03](discoveries/paired-starts.md)). Every merged forecast of one whale's behaviour from another's sound has failed. In the open queue, [#902](https://github.com/DenisSergeevitch/whales2human/pull/902) reports that codas from different voices start within half a second of each other about twice as often as their rhythms explain, with no hearing order, and [#929](https://github.com/DenisSergeevitch/whales2human/pull/929) reports a dip and a rebound in starts after another voice ends.

One reading of that pattern is that codas work less like addressed messages and more like a chorus: animals hold a shared timing without one answering the other. That reading makes a prediction nobody here has scored. **Mutual timing that is produced by entrainment has to be established, so it should be weaker at the start of an exchange than later in it.** A timing coincidence produced by shared tempo or by annotation has no reason to grow.

## Explanations and what each predicts

| | Co-onset excess, early half vs late half of an exchange |
| --- | --- |
| **Build-up** · entrainment is established during the exchange | Late exceeds early |
| **Standing** · the voices are already aligned when the annotated exchange begins, or the excess is a fixed property of how codas are produced or annotated | Present in both halves, no difference |
| **Decay** · alignment is a feature of how exchanges open | Early exceeds late |
| **None** · no fine alignment beyond rhythm and activity | Absent in both halves |

## Definitions, fixed here

- **Exchange:** one `REC` of S01 on the seven development dates, with two or more local roles. Roles are never matched across `REC`s.
- **Halves:** the `REC`'s codas in onset order, split at the middle by count. An odd middle coda goes to the early half.
- **Co-onset:** a pair of codas from different roles in the same half whose onsets differ by at most **0.5 s**, the window #902 used.
- **Null for one half:** every role's onsets in that half are shifted by an independent offset of 2–10 s in either direction and wrapped inside the half's time span. Each role's rhythm and the half's activity level are kept; fine alignment between roles is broken. **1,000 replicates**, fixed seed.
- **Excess ratio** of a half: R = (C + 0.5) / (E + 0.5), with C the observed co-onsets and E the null mean.
- **Contrast** of an exchange: D = ln R_late − ln R_early.
- **Eligible exchange:** each half holds at least two roles with three or more codas each, and spans at least 20 s so that a 10 s shift is meaningful. Every excluded `REC` is counted by reason.

## Metric and readings

Primary: the mean of D over eligible exchanges, each exchange weighted equally, tested by **sign-flipping D within exchange** (10,000 random flips, two-sided). Swapping the early and late labels is exactly what "no difference between halves" permits.

| Reading | Requires |
| --- | --- |
| **Build-up** | mean D > 0 with sign-flip p < 0.05; a positive date mean on at least 5 of the eligible dates (all of them if fewer than 6); and mean D still positive without 2015-03-02 |
| **Decay** | the mirror image |
| **Standing** | neither of the above, and the pooled co-onset count exceeds the 97.5th percentile of its null in **both** halves |
| **None** | neither half's pooled count exceeds its null 97.5th percentile |
| **Mixed** | anything else, reported as such |

**Abstain** if fewer than 20 exchanges or fewer than 4 dates are eligible.

Reported whatever the reading: the date-level sign count, which with seven dates needs 7 of 7 to reach p < 0.05 by itself ([T-978](https://github.com/DenisSergeevitch/whales2human/pull/978)); the result without the largest exchange; and the result at 0.25 s and 1 s windows as sensitivity only.

## Guard

- **Self-test before scoring.** The script first runs on synthetic streams: independent roles must give R near 1 in both halves, and a planted late-half alignment must be detected. If either fails, nothing is scored.
- **Exchanges within a date are not independent.** The sign-flip test treats them as exchangeable; the date-level count and the leave-one-date-out results are there because that assumption is doubtful, and they are reported beside the primary, never instead of it.
- **A recorder is not a listener.** A co-onset on one recorder says two voices were annotated close together there. It does not say when either sound reached the other animal, and role labels are annotations.
- **Missing annotation is not silence.** A `REC` is whatever stretch was annotated; "early" means early in the annotated stretch, which need not be the start of the animals' exchange. A Standing result is therefore ambiguous between prior alignment and a late-starting annotation, and will be reported with that ambiguity.
- **No hypothesis about meaning is tested.** Whatever the reading, this is a timing pattern and moves no progress-bar check.

## Verify

```sh
D="$HOME/whales2human-inputs"
python3 -I experiments/sync_buildup.py --dialogues "$D/S01/sperm-whale-dialogues.csv"
```

## Already seen (exploratory disclosure)

All seven development dates have been studied by many earlier tracks, so this is exploratory by the repository's own rule. I had seen, for these recordings: the per-date share of opportunities in which another role started within 10 s of a coda, and cue-free baseline rates ([T-978](https://github.com/DenisSergeevitch/whales2human/pull/978)); that one `REC` supplies about half of all cross-role pairs; and the summaries of #902 and #929, including #902's pooled co-onset excess on S19A. I had **not** computed any co-onset count on S01, any split by half, or any contrast.
