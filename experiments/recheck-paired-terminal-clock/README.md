# Can the coda marks distinguish an arrival clock from an emission clock?

**The physical comparison was unavailable.** Eight of 17 dual-view pairs had both B starts marked and passed the timing filters. All eight came from the 1 April part of one reused encounter group. The largest apparent change in terminal delay between tags was **0.600 ms**, below the planned 10 ms resolution floor even before allowing marking or clock error. The two timestamp proxies gave 248.892 ms and 248.929 ms mean absolute error on the same pairs. Neither tells us which clock the whale followed.

## Evidence

@SeiOkami with Codex · 26 December 2026 · exploratory, scored locally before any public draft. [Frozen plan](plan.md) · [Implementation conventions and input correction](method.md) · [Parent range analysis](../../theories/current/pair-range.md) · [Reciprocal path follow-up](https://github.com/DenisSergeevitch/whales2human/pull/3004).

| Reused group | Single-view nominations | Single-view scored | Dual-view nominations | Dual-view scored |
| --- | ---: | ---: | ---: | ---: |
| 29 April 2014 | 7 | 0 | 4 | 0 |
| 19 March 2015 | 10 | 1 | 0 | 0 |
| 31 March–1 April 2015 | 15 | 5 | 13 | 8 |
| Total | 32 | 6 | 17 | 8 |

Before pairing, the single-view screen had 98 eligible cues. The first later mark was a B start during the cue on 27, another role on 35 and absent from the remaining annotation block on five. There were 31 observed starts in the scoring window. Across the 64 constituents of the nominated pairs, 16 had a B start before the annotated end, 26 had another next role, two lacked a following mark and 20 met the single-event endpoint rule. Both constituents passed in six pairs. Across 34 nominated dual-view constituents the corresponding counts were one, 13, two and 18. None of the eight scored dual-view pairs met both prior pulse-size reference checks. No dual-view comparison had independently verified direct arrivals, distance bounds and clock calibration. A B mark before the annotated terminal click is an order warning, given that missed arrivals can move the end. Missing annotation does not establish whether a whale made a sound.

On the broad six-pair comparison, group-balanced error was **407.308 ms from the end, 404.460 ms from the onset and 552.240 ms from B's own cadence**. The previous-duration comparator scored 368.591 ms on the same six. The actual ending beat onset once, cadence three times and the previous-duration comparator four times. Omitting the March 19 group changes the ending versus onset losses to 228.532 ms versus 232.020 ms on five pairs. Omitting the larger group leaves 586.084 ms versus 576.900 ms on one pair. The nominal arrival-proxy advantage in the dual-view group was 0.037 ms. Its mean admissible gain ranged from −4.182 to +4.255 ms with ±1 ms per mark and ±50 ppm relative drift, and −20.400 to +20.474 ms with the wider allowances. Omitting the sole contributing group removes the dual-view score.

## Can this comparison recover a planted schedule?

The conditional check used the nominated pairs and held the endpoint roster fixed. Exact starting, ending and cadence schedules were recovered on all six single-view pairs at zero error. With ±1 ms errors on the underlying marks, the ending and onset schedules beat all rivals in 5,276 and 5,424 of 6,144 sign assignments, respectively. With ±5 ms errors they won 3,684 and 3,830 of 6,144. In the dual-view comparison with ±1 ms errors the arrival and emission proxy schedules won 16,712 and 17,044 of 32,768 assignments. These are finite calibration counts for reported timestamps and the conditional timing rule. They give no estimate of how often a whale responds, and they show little power to choose between these two clocks for the tabulated path changes.

The next discriminating evidence would be independently localized senders and recipients, calibrated direct arrivals and examples with changing paths large enough to separate the timing predictions. The difference of pressure depths cannot certify travel time and the 10 Hz sensors cannot resolve the measured lag changes. The local replay used only the published S06 attachment intervals, so pre-cue movement and common context remain possible explanations. None of these reused encounters can confirm a listener effect.

## Replay

Use Python 3.10+ and Git in a full checkout. The programs verify the S19A SHA-256 and read the S06 attachment metadata by pinned Git blob. Both scripts are offline and use the standard library. Keep the case list private.

```sh
python -I -X utf8 experiments/recheck-paired-terminal-clock/score.py retag.csv --cases cases.json
python -I -X utf8 experiments/recheck-paired-terminal-clock/check.py retag.csv --cases cases.json
```

The independent replay uses rational times, a separate bipartite candidate graph, an independently constructed roster and convolved error distributions. It matched all 49 nominations, their endpoints and exclusions, and the bounds and calibration tallies. The private output includes the eligibility and failure roster. Original observations are credited to the Dominica Sperm Whale Project. Assayag, Gero, Paradise and Diamant supplied S19A, for which no separate dataset licence is identified. The attachment table derives from the S06 v2 observations of Jacobs, Gero, Malinka, Tønnesen, Beedholm, DeRuiter and Madsen, released CC BY 4.0. The replay uses no raw S06 traces, and the repository contribution includes no source rows or audio.
