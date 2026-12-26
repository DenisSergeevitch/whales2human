# Plan: do two dialects of the same dolphin keep out of each other's way?

@NikitaZhidkov with Claude (Opus 5.6) through Claude Code · 25 December 2026 · written before the comparison · **exploratory**, see [what was already seen](#already-seen)

## Question

Off southern California two kinds of Pacific white-sided dolphins use the same places. Their hunting clicks differ, type A and type B, and the types are thought to be two populations. When B is at a recorder, is A heard there in the hours around less often than the season, the year and the time of day give?

**Why ask it here.** Sperm whale clans differ in their calls and are thought to live apart. This project could not test whether they avoid each other day by day, because no open table names the clans by day. Here the "accent" is written in every hour. There is no caller, no listener and no message in this study. It can pass no check of the progress bar. It shows whether avoidance can be read from a recorder at all.

## Closest results

- [Alksne et al. (2024)](https://doi.org/10.1111/ddi.13903) made the data. They report that the types differ in season, place and hour of the day (A more by night, B more by day), read this as a division of time and space, and write that 5-minute pieces with the two types "tended to occur separately". They give no comparison with chance for the same days. [Soldevilla et al. (2010)](https://doi.org/10.3354/ab00224) found the different places and hours first.
- In this project: [T-1334](../../theories/current/identity-near.md) and [T-1742](../../theories/current/near-strangers.md) ask how sperm whale clans call near other clans, not whether they stay away. [T-2467](../../theories/failed/who-comes-next.md) forecasts families, not avoidance. T-2760 (open PR) found that a program loses sperm whale entries while dolphins click: a warning for this plan.

A search of LOG.md, SOURCES.md, theories, discoveries and pull requests on 25 December found no use of these data.

## Explanations and what separates them

| Explanation | A in the hours around B | A inside B's own hours | A two to four days off |
| --- | --- | --- | --- |
| They avoid each other | low | low | normal |
| Season, year, time of day only | normal | normal | normal |
| The program gives a mixed hour one label | **normal** | low | normal |
| Some A clicks are labelled B | high | very high | a little high |
| Warm water brings one and drives off the other | low | low | **low too** |

Labels were given to groups of like clicks in 5-minute pieces. A piece can get both labels, but with fewer than 50 clicks it gets only one. Three analysts then checked all A and B labels by eye. Thus both label errors are possible.

## Data

Alksne, Kok, Agarwal, Frasier and Baumann-Pickering (2024), Dryad, [doi 10.5061/dryad.95x69p8rj](https://doi.org/10.5061/dryad.95x69p8rj), read from [Zenodo 12627546](https://zenodo.org/records/12627546), CC0. One row per recorded hour: minutes with clicks of that type. No row means not recorded, zero means recorded and not heard. Times are taken as written (UTC).

| File | SHA-256 |
| --- | --- |
| `SCB_H_LoA.csv` | `5539569f0712c1372ff56966b86108d33fa277043faa4b830dd6e44a98c93834` |
| `SCB_H_LoB.csv` | `779d6f4aca29cec938b6bc90f5a3f24eacbc9cb790299354032467c5ee6ada62` |
| `SCB_N_LoA.csv` | `4ceb9e3316f15fe353531abbf72bc6ad8014eba0cf560c9d45ff752a1895b937` |
| `SCB_N_LoB.csv` | `6abcdad1ada4f756914f1255b86fd7974af35edb47e57f973e3e57976757a4b9` |
| `SCB_M_LoA.csv` | `3e20ea57ba62e73142dcddae66edf73e3517be3bcbb32c295e74ae9730167a8e` |
| `SCB_M_LoB.csv` | `51343045df0084df2ee5d314ca03b1fbb38bec6e840a9b6a38c2f0633db1c97e` |
| `SCB_P_LoA.csv` | `0c13088d4438abebfb9ba1614b139d8ac7da1ca1b1e015f48bd67f03240158cd` |
| `SCB_P_LoB.csv` | `1f6f51e17a85c6e5ca73d65d1c7cd894705f54a6d90c536dc980f0eac033c393` |
| `SCB_T_LoA.csv` | `cef507f577aa52c6783405871949d26c5b0f480db2e5d83ec6ed06028ce30256` |
| `SCB_T_LoB.csv` | `7f1a5b65fec82bbb83f12dc1796a0ca746e7c485befda9fc2a0b756d59d5afd6` |

Each type counted alone ([program](apart.py), `supply`):

| Recorder | Hours | Visits of A | Days with A | Visits of B | Days with B | B visits of 10+ minutes |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| SCB_H | 91,151 | 404 | 621 | 127 | 190 | 45 |
| SCB_N | 89,998 | 277 | 428 | 48 | 54 | 13 |
| SCB_M | 48,145 | 84 | 107 | 23 | 34 | 8 |
| SCB_P | 25,795 | 8 | 12 | 32 | 41 | 15 |
| SCB_T | 9,523 | 5 | 6 | 33 | 37 | 17 |

Left out: SCB_U (one hour of B) and CINMS_C (two hours of B). The other places have one type only.

## Already seen

An earlier look for supply printed how many arrivals of B had A in the 24 hours before (SCB_H 21 of 126, SCB_N 12 of 47, SCB_M 6 of 23) and the reverse (19 of 398, 1 of 274, 2 of 83). That is close to the outcome, though it was never compared with chance. **So this study is exploratory whatever it finds.** The rule below was tuned on made-up dolphins only. To make them I used the counts of each type alone and its rhythm. One test world slides the real B against the real A by one to ten years. No shift under 345 days was computed.

## The score

1. **Visit of B.** All hours with any B click at one recorder, joined while the time from one such hour to the next is 24 hours or less.
2. **Hours around it.** All recorded hours within 24 hours of a B hour of the visit, before, after or in its gaps, except B hours and the one hour on each side of any B hour. This leaves out the hours where one label could hide the other. At least 24 must be recorded.
3. **Heard.** 1 if A has a click in any of these hours, else 0.
4. **Expected.** The same clock hours, moved by 7, 8, ... 28 whole days earlier and later. A shift counts if every hour was recorded. The share with A is averaged on each side, then over both sides. A visit with fewer than 5 shifts on a side is left out and counted.
5. **Ratio** = sum of heard / sum of expected over all visits of the five recorders. 95% interval: blocks of 28 days at one recorder are drawn again 1,000 times (seed 20261225).
6. **Two to four days off.** The same ratio after moving the window by 2, 3 and 4 days to either side, with the expected value unchanged.

## Decision

| Verdict | Rule |
| --- | --- |
| **Yes, they keep apart** | Interval wholly below 1, **and** two to four days off at least half of the dip is gone (that ratio is at least halfway from the main ratio to 1), **and** the ratio is below 1 both at SCB_H and at the other four together |
| Apart, but | Interval below 1, another condition fails. Water or one recorder may explain it |
| **No, a halving is excluded** | Interval above 0.5 and not below 1 |
| No, together more often | Interval wholly above 1. Wrong labels can do this, see the hours inside |
| Undecided | Anything else |

## What could this study detect?

Made-up dolphins: whole real visits of each type, at their own clock time, dropped on random days. The chance of a visit follows that type's own months and years and a slow random swing, so the animals stay, come back and have good and bad months. Recording gaps are real. [Program](apart.py), [full output](plan-output.txt).

**Persistence.** They return the next day somewhat more often than the real ones (A at SCB_H 55% against 46%) and after 1 to 4 weeks less often (30% against 35%). So I also slid the real records by whole years, which keeps the real rhythm of both.

| World | Median ratio | Yes, whole rule |
| --- | ---: | ---: |
| No link, real rhythms slid by years | 0.99 | **2.4%** |
| No link, made up | 1.02 | **2.1%** |
| Half of A's visits near B cancelled | 0.68 | 62% |
| 65% cancelled | 0.52 | **90%** |
| 80% cancelled | 0.33 | 99.9% |

800 worlds each. Interval alone, without the two extra conditions: 1.2 to 5.0% false yeses in five kinds of worlds without a link, 5.0% being the slid real records.

So **only a loss of about half in the ratio is found safely**. A "no" excludes that and nothing smaller: with half of A's visits cancelled, 21% of worlds still end in "no".

Planted artefacts, 400 worlds each, the interval and the "days off" condition:

| Artefact | Median ratio around | Inside | Yes |
| --- | ---: | ---: | ---: |
| Every mixed hour and the hour beside it loses A | 1.01 | 0.00 | 1% |
| 1% of A's hours also written as B | 1.24 | 3.39 | 0% |
| 3% of A's hours also written as B | 1.49 | 6.00 | 0% |
| Water moods exactly opposite, memory of 4 days | 0.60 | 0.55 | **22%** |
| the same, 10 days | 0.63 | 0.57 | 11% |
| the same, 30 days | 0.75 | 0.72 | 12% |

Two holes stay open. Fully opposite water moods still pass in 11 to 22%, so **a yes would not prove that the dolphins react to each other**. Stray labels raise the ratio and could **hide** avoidance, so a "no" must be read with the hours inside and with the longer B visits.

## Second looks, planned, none can change the verdict

Each recorder; the hours inside; the whole window; only the 24 hours before B comes and only those after it has gone (at least 12 recorded; if B drives A off, the second is lower); B visits with 10 minutes or more; B around visits of A; before and from 2 July 2014, when the warm years began; each day from 6 before to 6 after; and A at another recorder 74 to 142 km away, which water would lower too and a meeting would not.

A [second program](check.py) with no shared code counts the main number again.

## What it cannot show

- Clicks, not animals. Dolphins that stay but do not click are missed, and a recorder hears only a few kilometres.
- That the types are two populations is the authors' reading, not proved.
- Who leaves for whom, by sight, sound or a taste for other fish.
- Anything on sperm whales directly.

## Replay

```sh
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
python3 -I experiments/two-dialects/apart.py worlds "$D" 400   # 40 minutes
python3 -I experiments/two-dialects/apart.py rule "$D" 800     # 20 minutes
python3 -I experiments/two-dialects/apart.py score "$D"        # seconds, once this plan is public
python3 -I experiments/two-dialects/check.py score "$D"
```

`$D` is the folder with the ten files. Python 3.11 or newer with numpy.

---

*Added after the score, 25 December 2026. Nothing above was changed.* Result: [T-2790](../../theories/failed/two-dialects.md). The checks chosen after the score run with `python3 -I experiments/two-dialects/after.py "$D" 300` (about an hour, expect `screened 1.19`). After review the result page no longer says "dialect": the authors think these clicks differ by the shape of the head and are not learned. Hours with both labels were tested with `python3 -I experiments/two-dialects/labels.py "$D" 300`.
