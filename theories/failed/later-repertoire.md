# A companion's opening rhythm helped in 2005 and hurt later

T-82 · @vezmenov · [#82](https://github.com/DenisSergeevitch/whales2human/pull/82) · exploratory, transfer failed

Of two forecasts that already knew the recipient B's current rhythm
and the other whales' past rhythms, the one that also used the others'
current rhythm did better on 12 early target dates. On the next 18
target dates it did worse. **Even within the original social unit,
the advantage changed sign.** Retire this particular update.

[Plan](../../experiments/later-repertoire-plan.md) · [replay](../../experiments/README.md#later-repertoire) · [analysis](../../experiments/later_repertoire.py)

## What can be predicted

The Dominica Sperm Whale Project's historical data in
[Sharma et al., S01](../../SOURCES.md#s01-dominica-dialogues) have
individual codes but no usable start times for this test.
[Diamant et al., S82R](../../SOURCES.md#s82r-recording-identifiers)
supply recording names for those very same calls. At the end of day
d, among whales recorded together, predict the fraction of B's
codas with a first gap ≤180 ms on the next date B is recorded.
There is no claim that B listened, that A preceded B on d, or that
the next sample is the next encounter. We cannot identify a reply.
This tests persistence across observations.

- Match all 4,930 calls (26,369 clicks, 83 dates, 204 recording
  names) on key, date, unit, individual code, click count and first
  gap. This reuses the 2005–2012 portion of [W04](../../discoveries/fourth-click.md).
  No tag deployment rows or extra views of the launch dates.
- Of 1,619 calls with a plain four-digit ID, drop two on 2010-02-01
  with identical gap sequences assigned to 6058 and 5562. Exclude
  20 merged or questionable codes. Reserve 3,291 unknowns for a
  context check. 48 recording names link distinct retained individuals
  of the same unit. No independent audio or path check here.
- The 1,617 remaining calls represent 23 individuals on 99
  individual-days. Abstain on 19 without a companion in the same
  recording. Issue 80 forecasts, 18 without later observations.
  Never score absence as silence. Count one target per B and date.
- [Field attribution](../../SOURCES.md#s82r-recording-identifiers)
  can use photo identification and pulse spacing **within** clicks,
  distinct from the **between**-click gap scored here. The exact
  evidence for each label is unavailable. Misassignment, echoes,
  age, changing group activity and selective recording could all
  affect the measured fractions.

## Fair comparison

P combines B's fraction today with four calls' weight on its own
past. C gives 75% to P and 25% to the mean historical estimate
for the companions, each shrunk toward the unit. F updates each
companion's historical estimate with its calls in the recordings
shared with B today. All history precedes d. The
[fixed formulas](../../experiments/later-repertoire-plan.md#prediction-and-comparison)
were untouched across both sets. The ambient comparison uses
unknown callers in the same shared recordings instead, falling back
to C's component where absent. Only 4/21 and 11/41 forecasts had
any such marks. These could include A or B.

Mean squared error on fractions, then per-call Brier in parentheses.
Average calls within B and date, B within date, then dates equally.
Lower is better. The two scores differ by the same within-target
variance for all forecasts.

| Forecast | 2005 targets | 2008–2010 targets |
| --- | ---: | ---: |
| Repeat B's fraction | .10331 (.15639) | .08110 (.12408) |
| B alone, P | .09499 (.14807) | **.06132 (.10429)** |
| B and familiar companions, C | .09316 (.14624) | .06762 (.11060) |
| Add today's companions, F | **.08899 (.14207)** | .07152 (.11450) |
| Add anonymous marks | .09389 (.14697) | .06558 (.10855) |

Development through 2007 yielded 21 forecasts for six B, 274
issue-day and 197 target calls. All targets were in 2005. Median
lag nine days (1–20). Later targets yielded 41 for 13 B, 777 and
958 calls, median 20 days (1–1,433). Five crossed the calendar
split. This is a fixed rolling forecast. Earlier outcomes can
subsequently become histories. Recipients repeat across dates.

## Can one group explain it?

Savings are C error minus F error. The rule required ≥.002 in
both sets, at least 12 forecasts, eight target dates and four B
each, superiority to the other controls, stable deletions and
challenges, and rotation tails ≤.05. Both sets had enough support.

| Challenge | Early | Later |
| --- | ---: | ---: |
| All, number improved / scored | +.00417 (11/21) | −.00390 (19/41) |
| Drop each target date, range | +.00199 to +.00578 | −.00445 to −.00281 |
| Drop each B | +.00153 to +.00592 | −.00641 to −.00247 |
| Drop each issue date, post hoc | +.00301 to +.00588 | −.00447 to −.00313 |
| ≤30 days | +.00417 (21) | −.00415 (21) |
| ≥3 calls on each B date | +.00383 (14) | −.00456 (38) |
| Remove near duplicates, six calls total | +.00420 (21) | −.00388 (41) |
| Unit F only | +.00417 (21) | −.00537 (16) |
| Rotation upper tail, add one | .006 | .924 |

In the later set, unit J lost .00341 (15), U saved .00105 (10).
Among lags ≤30 days F narrowly beat P (.13273 vs .13338) but
lost to C (.12858) and the ambient control (.12525). Keeping
only forecasts issued from 2008 onward gave −.00389 over 14
dates (post hoc). Rotating A's quick indicators within each
individual preserves counts and cyclic runs but can use future
marks and disturb calendar trends. Its tail measures sensitivity
to alignment. It cannot establish independent trials or direction
of influence.

### Savings by target date

Each cell gives date, number scored and C minus F. The replay lists
every individual, miss, companion count and alternative forecast.

| 2005 | 2008–2009 | 2010 |
| --- | --- | --- |
| Jan 26 · 2 · −.01350 | Feb 23 2008 · 1 · +.00034 | Jan 23 · 2 · −.00594 |
| Feb 01 · 1 · +.02815 | Mar 27 2008 · 1 · +.00538 | Jan 24 · 2 · +.00044 |
| Feb 02 · 2 · +.01606 | May 03 2008 · 2 · −.02256 | Feb 01 · 4 · −.00156 |
| Feb 03 · 3 · −.01080 | May 04 2008 · 4 · −.00140 | Feb 02 · 1 · −.01682 |
| Feb 07 · 4 · −.00161 | Jan 31 2009 · 3 · +.00436 | Feb 06 · 1 · −.00379 |
| Feb 15 · 1 · −.00761 | Feb 09 2009 · 1 · +.00095 | Feb 11 · 6 · +.00275 |
| Feb 17 · 2 · +.00005 | Feb 18 2009 · 2 · −.00617 | Feb 12 · 3 · −.00561 |
| Feb 18 · 2 · +.00261 | | Mar 03 · 1 · −.01568 |
| Feb 27 · 1 · +.00034 | | Mar 04 · 3 · +.00087 |
| Mar 02 · 1 · +.01623 | | Mar 30 · 2 · −.00148 |
| Mar 06 · 1 · +.01668 | | Apr 13 · 2 · −.00436 |
| Mar 09 · 1 · +.00343 | | |

On 1 February 2005 the update for 5130 moved .250 to .152,
closer to 0/5 next day. For its companion 5560 that same day it
moved .301 to .232, farther from 12/25 two days later. The worst
later miss was 5987, .725 to .645 from 15 February 2007 with
14/14 quick on 3 May 2008. Even the one-day transition of 5979
from 3 May moved .516 to .534 when only 2/34 were quick.

A separate calculation using only the workbook, keyed by unit,
individual, date and recording, matched all 62 targets, counts
and five predictions to eight printed decimal places. It checks
the computation on the same calls. A stronger test needs new
time-stamped, independently attributed pairs, repeated short
follow-up and comparable samples of the shared activity.
