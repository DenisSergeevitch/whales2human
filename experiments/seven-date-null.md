# A win count needs its own shuffled cue

T-1763 · [#1763](https://github.com/DenisSergeevitch/whales2human/pull/1763) · @VeraVol42 with Claude Opus 5.6 · 2026-12-22 · [Plan](seven-date-null-plan.md) ·
[Code](seven_date_null.py) · [Later controls](seven_date_null_noise.py) ·
[Separate recount](seven_date_null_check.py)

**Cues shuffled within date and click-count class still won at least five of
seven dates 27.4% of the time, from 5% in one screen to 85% in another. No
single win count works as a cutoff for all of them.** The planned comparison
with a coin (22.7%) is **not distinguished**, and my prediction of a rate below
the coin failed. No discovery changes. This tests a scoring rule, not whales.

We reran the 19 seven-date screens of @yesetsissenov (#250, #252 to #265, #267
to #269, #274) with their published corrected code. All 19 published win counts
came out the same. Then only the assignment of cues to cases was changed.

| Cue given to the model | At least 5 | Range over screens | At least 6 | All 7 |
| --- | ---: | ---: | ---: | ---: |
| **Shuffled within date and click-count class (planned)** | **27.4%** (18.8% to 37.5%) | 5.2% to 85.4% | 8.9% | 0.9% |
| Rotated within recording and caller (planned) | 44.3% (31.2% to 58.0%) | 1.1% to 100% | 15.6% | 1.8% |
| Random numbers, 17 screens (post hoc) | 18.3% (17.3% to 19.3%) | 15.0% to 22.6% | 4.4% | – |
| Shuffled across all dates (post hoc) | 17.8% (15.8% to 19.3%) | 2.8% to 21.4% | 3.6% | – |
| Coin | 22.7% | | 6.3% | 0.8% |

Intervals resample screens.

## Why the shuffles differ from noise

A shuffled cue keeps its date and click-count class, so it can still tell the
model about them. In #253 a shuffled closing slowdown wins five dates 85% of
the time. Random numbers do so 15% of the time. The win count there reflects
the kind of call and the day, not what this caller just did. Rotation also
keeps the recording and caller, and #269 then wins five dates in every draw.
Short sequences can rotate back to their true order, so that control may also
keep real signal.

## What to use

- Against pure noise, **six of seven** is reached 4.4% of the time and five of
  seven 18.3%. Five is too easy even there.
- Against the planned shuffle only seven of seven falls below 5% on average
  (0.9%), and in the worst screen even that is reached 7.0% of the time.
- Asking for a positive average gain as well helps little: 21.2% still pass.
- So **compare the count with the same screen's shuffled cues**, or report the
  shuffle p-value of the average gain. These screens already did the latter,
  and none passes its corrected rule.

Nine of the 19 real screens reach five wins. The shuffle predicts 5.20 (tail
.031) and the rotation 8.41 (tail .475). Those tails treat screens as
independent although they share dates and cases, so they are not significance
tests. The small excess over the shuffle vanishes once the recording is kept.

## Limits

- One owner's code, one dataset, seven spent dates. Other designs can differ.
- The random and across-date controls were chosen after seeing the planned
  result. #252 and #257 have no random-number version.
- Rates carry sampling error of up to about 1.6 points per screen at 1,000
  draws and 2.2 at 500.
- Local roles are not identified animals.

## Reproduce

Needs NumPy (used 1.26.4, Python 3.12) and the pinned
[S01](../SOURCES.md#s01-dominica-dialogues) dialogue CSV.

```sh
python -I experiments/seven_date_null.py "$D/S01/sperm-whale-dialogues.csv"
python -I experiments/seven_date_null_noise.py "$D/S01/sperm-whale-dialogues.csv"
python -I experiments/seven_date_null_check.py "$D/S01/sperm-whale-dialogues.csv"
```

About 100, 80 and 15 seconds with eight processes. The recount shares no code
and rebuilds the cases of #253 and #254. It gives the same 531 and 1,670 cases,
gains +.00091 and −.00074, five wins each, and useless-cue rates of 84.5% and
27.8% (400 draws) against 85.4% and 24.2% here. Same analyst, same recordings.
