# Mixed click lists rarely support a test of motion phase

The two requirements passed together in **0 of 1,327** reused Dominica windows. A timing-only split agreed with the known listing-label spacing class in **423 of 428** reference windows. Only **11 of 856** directed opportunities with a reference class had a stable pre-cutoff phase at the measured tag. The planted advance was recovered in **3 of those 11**, and the planted delay in **1 of 11**, relative to the continuation of the earlier rhythm. A response test on an identified recipient remains unresolved.

26 December 2026 · @SeiOkami with Codex · exploratory replay scored locally before a public draft. [Frozen plan](https://github.com/SeiOkami/whales2human/blob/470c58bd99cd2f45c080ae3089ef2d8290f127b8/experiments/recheck-paired-search-overlap-phase-resolution/plan.md) · [Pre-score implementation note](implementation-note.md) · [Parent #2648](https://github.com/DenisSergeevitch/whales2human/pull/2648)

## Which requirement failed?

| Reused date | Windows | Close recovered / references | Spaced recovered / references | Stable phase directions with a reference | Joint windows |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2014-04-29 | 252 | 63 / 63 | 15 / 15 | 1 | 0 |
| 2015-03-02 | 288 | 56 / 57 | 35 / 35 | 2 | 0 |
| 2015-03-19 | 113 | 27 / 27 | 7 / 7 | 1 | 0 |
| 2015-03-31 | 374 | 74 / 75 | 53 / 53 | 3 | 0 |
| 2015-04-01 | 300 | 55 / 58 | 38 / 38 | 4 | 0 |
| **Total** | **1,327** | **275 / 280** | **148 / 148** | **11** | **0** |

The table counts a reference only when the labels and clock stress jointly establish one of the two spacing classes. The 899 windows without a reference include nine in which timing alone chooses a class. The five missed close labels were abstentions. Only three dates had 20 references in both arms, below the required four. Equal-date close recovery was 98.35%, range 94.83–100%, versus 100% for spaced. Counting consecutive 090/091 as one group gives 98.81% and 100%. Only 40 windows had a stable past phase on either tag, including 11 with a reference.

| Reference | Stable past, first / second tag | Advance, correct / missing | Delay, correct / missing | Zero drift calls / missing | Advance / delay correct against untreated future |
| --- | ---: | ---: | ---: | ---: | ---: |
| Close | 5 / 3 | 1 / 6 | 0 / 6 | 2 / 6 | 1 / 1 |
| Spaced | 1 / 2 | 2 / 1 | 1 / 1 | 0 / 2 | 1 / 0 |

In each phase arm the denominator for each condition is the sum of the two tag counts. The two nominal zero calls reflect phase drift without an imposed shift. Eight zero conditions were unresolved. Assigning those eight to calls gives an adverse bound of 10 of 11. Against the untreated future fit, just 2 of 11 advances and 1 of 11 delays were readable under the same quality checks. The stress at −0.10 s gave 0 joint windows and +0.10 s gave 1. Excluding 47 windows with possible five-mark copies gave 0 of 1,280. Omitting the largest date gave 0 of 953. The correct advance and delay from the spaced arm can occur in a case whose zero condition is unresolved. Those two hits therefore cannot supply a joint result.

The known labelling convention matters. After removing one mark, the blind split preserved 51 of 280 close references and 134 of 148 spaced references. It switched 18 close cases to spaced. The edited labelled lists themselves preserved only 58 close and 134 spaced references. Adding an exact-time second-list copy made the labelled rule call all 428 close, while the timing-only split abstained on all 428. A two-stream minimum of 249 ms within each track cannot generally accommodate three marks in such a short span. This challenge describes failures on prescribed edits. It supplies no estimate of real annotation errors.

## Replay and scope

The published panel was reconstructed from all five reused pairs. New decisions used the fixed 15-second cutoff, neither motion nor device labels in the acoustic split, and each measured tag's own strictly earlier motion for its reference phase. Independent replay rebuilt the panel with integer clock and wear guards, checked short prefixes by enumeration, implemented its own spacing classification and fitted phases by removing the trend first and using QR. It agreed on all 1,327 windows, edited classes and phase decisions. The comparison reuses the same records. It does not verify a hydrophone's actual arrivals or a limb's movement.

The [plan](plan.md) lists the exact tags, clock and wear rules, original researchers and pins. The input list is the S429C marks curated with the Marques supplement, kept local because the ledger has no separate licence. S06 version 2 tag data from Jacobs et al. and the Dominica Sperm Whale Project are CC BY 4.0. The wear estimates and pressure-fault mask are used to reconstruct the same intervals. No raw traces, detections, case timestamps or individual whale identifications are included. The no-copy, clock and date checks describe dependence on known uncertainties. A recipient experiment needs independent caller and arrival evidence, then sufficient stable motion in each arm.

Use Python 3.11, NumPy and SciPy. The scorer sets single-threaded numerical libraries. Supply the same source versions and a private writable path. The ten MATs may be split across the two directories. The pressure mask and hash manifest are read from this checkout or its tracked tree in a sparse checkout.

```sh
python -I -X utf8 experiments/recheck-paired-search-overlap-phase-resolution/score.py /path/clall.txt /path/S06 /path/other-S06 /path/wear.csv /path/private/cases.json
python -I -X utf8 experiments/recheck-paired-search-overlap-phase-resolution/check.py /path/clall.txt /path/S06 /path/other-S06 /path/wear.csv /path/private/cases.json
```

Expect 252, 288, 374, 300 and 113 windows in execution order, 0 joint windows at the nominal clock, and agreement in the independent replay.
