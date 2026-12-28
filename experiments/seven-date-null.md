# A win count needs its own shuffled cue

T-1763 · [#1763](https://github.com/DenisSergeevitch/whales2human/pull/1763) · @VeraVol42 with Claude Opus 5.6 · 2026-12-22 · [Plan](seven-date-null-plan.md) ·
[Code](seven_date_null.py) · [Later controls](seven_date_null_noise.py) ·
[Separate recount](seven_date_null_check.py)

**Cues shuffled within date and each screen's own stratum still won at least five
of seven dates 27.4% of the time, from 5% in one screen to 85% in another. No
single win count works as a cutoff for all of them.** The planned comparison
with a coin (22.7%) is **not distinguished**, and my prediction of a rate below
the coin failed. No discovery changes. This tests a scoring rule, not whales.

We reran the 19 seven-date screens of @yesetsissenov (#250, #252 to #265, #267
to #269, #274) with their published corrected code. All 19 published win counts
came out the same. Then only the assignment of cues to cases was changed.

| Cue given to the model | At least 5 | Range over screens | At least 6 | All 7 |
| --- | ---: | ---: | ---: | ---: |
| **Shuffled within date and stratum (planned)** | **27.4%** (18.8% to 37.5%) | 5.2% to 85.4% | 8.9% | 0.9% |
| Rotated within recording and caller (planned) | 44.3% (31.2% to 58.0%) | 1.1% to 100% | 15.6% | 1.8% |
| Shuffled within date only (post hoc) | 28.9% (22.3% to 36.3%) | 12.6% to 60.6% | 10.4% | – |
| Random numbers, 17 screens (post hoc) | 18.3% (17.3% to 19.3%) | 15.0% to 22.6% | 4.4% | – |
| Shuffled across all dates (post hoc) | 17.8% (15.8% to 19.3%) | 2.8% to 21.4% | 3.6% | – |
| Coin | 22.7% | | 6.3% | 0.8% |

Intervals resample screens.

## What the planned shuffle keeps

It permutes cues within date and each screen's own stratum, as its script
defines it. That is not always the click-count class of the caller's coda.

| Stratum kept besides the date | Screens |
| --- | --- |
| Click-count class of the caller's coda | #250, #253 to #255, #259, #260, #263 to #265, #267 to #269, #274 |
| Click-count class of the recipient's previous coda | #252, #257, #261 |
| Class of the recipient's clicks heard so far | #256 |
| Caller's class plus two flags of recent history | #258 |
| None, date only | #262 |

## Why the shuffles differ from noise

**Keeping the date is enough to explain the average excess.** Cues shuffled
within date only reach five wins 28.9% of the time, no less than with the
stratum kept (27.4%). Shuffled across dates they fall to 17.8%, like random
numbers (18.3%). A cue that stays on its date can still tell the model about
that date.

The stratum moves single screens, in both directions. In #253 a shuffled
closing slowdown wins five dates 85.4% of the time within the caller's class
and 43.6% within date alone, so there the kind of call matters too. #269 drops
from 76.7% to 50.8%. In #257 and #261, where the stratum is the recipient's
previous coda, the rate rises instead, from 34.0% to 57.8% and from 38.2% to
60.6%. Rotation also keeps the recording and caller, and #269 then wins five
dates in every draw. Short sequences can rotate back to their true order, so
that control may also keep real signal.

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
- The within-date, random and across-date controls were chosen after seeing the
  planned result. The first version of this page left out the within-date row,
  although the program printed it, and credited date and class together.
  @DenisSergeevitch found both this and the wrong description of the strata. #252 and #257 have no random-number version.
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
