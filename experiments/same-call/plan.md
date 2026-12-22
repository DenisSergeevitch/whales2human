# Plan: does it matter which coda a listener heard?

Owner @gulldan. Agent: Claude. Committed before any coda was compared with
the movement it was actually followed by.

Earlier movement tests here each picked one cue: a fast opening, a rare
click count, an added click. A miss leaves every other cue open.
This test asks about all rhythms at once. If a coda tells the listener
anything it acts on, the listener should **move alike after alike codas**.

| Explanation | What it predicts |
| --- | --- |
| The rhythm matters to the listener | After two similar codas, two different listeners change their movement more alike than after two dissimilar ones. Swapping codas inside an exchange destroys this. |
| Only the exchange matters | Swapping codas changes nothing. |
| Both follow something slower, or the movement came first | The same likeness is already there in the five seconds before the coda. |

The last explanation is the strongest rival. A caller may choose a rhythm
by what the group is already doing.

## The test in short

- **Caller and listener.** The listener wears the tag. The caller is any
  other whale in the [S19A](../../SOURCES.md#s19a-retagged-deployment) table.
  The tag recorded the sound on the listener's body. Attention is unknown.
- **When.** At the coda's last click. The forecast covers the next 5 seconds.
- **What.** Change in vertical speed, nose-up angle, belly-down share,
  activity and body direction, from
  [S06](../../SOURCES.md#s06-depth-and-posture).
- **Baseline.** The listener's own last 10 seconds, depth, both sides'
  recent coda counts and the age of the exchange. Fitted on the other listeners.
- **Unit.** A pair of codas heard by two different whales. One tag per date.
  Whales count equally: Fork wore the tag on three of the 14 dates.
- **Null.** Turn each exchange's movement by a random number of codas.
  Rhythm, timing and smooth movement survive. Only the pairing is lost.
- **Abstain** when a movement window has a gap, comes after the last time the
  tag was deeper than 5 m, or the exchange has fewer than five usable codas.

Before scoring: 2,071 codas in 76 exchanges on 14 dates with 11 listeners.
2015-03-02 alone holds 852 of them.

## Decision

1. The largest of the five scores beats the rotations at p ≤ .01.
2. For that measure, the likeness after the coda exceeds the likeness
   before it at p ≤ .05.
3. Without 2015-03-02 that measure alone still has p ≤ .05.

| Result | Verdict |
| --- | --- |
| All three hold | Supported on reused recordings. New encounters still needed. |
| p > .05 in step 1 | Not supported. Retire this form and report what it could have seen. |
| Anything else | Inconclusive. Name the step that failed. |

Reported next to it, never deciding: each date left out, a forecast for each
date learned from the other listeners, windows of 10, 20 and 30 s, the second
listener on seven dates, pairs inside one exchange, and the wearer's own codas
with its own next move.

## What this can see

`--calibrate` never uses the real pairing. Moving the movement record by 6 to 60
minutes gives false alarms. For power, movement is first turned inside each
exchange. Then every kind of coda pushes the listener up or down by the
stated size, with a random direction per kind.
A *replaced* push ends at the next coda. A *lasting* push runs for 20 s and
adds to others. Fifty repeats per row, 38 shifted clocks.

| Push | Size | Replaced: p ≤ .05 | Replaced: all three steps | Lasting: p ≤ .05 | Lasting: all three steps |
| --- | --- | ---: | ---: | ---: | ---: |
| Vertical speed | 0.05 m/s | 30% | 10% | 80% | 68% |
| Vertical speed | 0.1 m/s | 84% | 68% | 96% | 92% |
| Nose up | 0.05 (sine, about 3 degrees) | 60% | 30% | 94% | 82% |
| Nose up | 0.1 (sine, about 6 degrees) | 96% | 90% | 98% | 98% |
| Belly down | 0.1 (share of gravity) | 60% | 46% | 98% | 74% |
| Belly down | 0.2 (share of gravity) | 100% | 94% | 96% | 88% |
| Activity | 0.1 (log10) | 30% | 24% | 84% | 64% |
| Activity | 0.2 (log10) | 92% | 76% | 96% | 90% |
| None, 38 shifted clocks | | 1 of 38 | 0 of 38 | | |

## Already seen

- Every date has been scored in this repository before, so the result
  is **exploratory** whatever it says. [#539](https://github.com/DenisSergeevitch/whales2human/pull/539)
  reports more regular codas from companions while the wearer descends.
  [#429](https://github.com/DenisSergeevitch/whales2human/pull/429) finds
  movement as unusual before a companion's coda as after it.
- I had counted other whales' codas by the wearer's depth, counted codas
  during rests (none) and plotted surface depth for three tags.
- I chose settings by the leftover error of the own-past forecast and by the
  calibration above. Neither used the kind of coda with its real movement.
  My first comparison covered all 14 dates, although the later ones
  [must not select settings](../README.md#which-recordings-count). Repeated on
  the seven development dates alone, it picks the same settings:
  5 s windows, a 3 s current state, change as the outcome, drift removed.
- A longer window and pairs inside one exchange lost in that comparison.
  They had less power, and undetrended pairs inside one exchange raised
  false alarms to 10–20% at p ≤ .05.

## Exact definitions

**Codas.** Sort the rows of each tag by `TsTo`. Drop a row that starts less than
10 ms after the row above it. The coda ends at `TsTo` plus the sum of `ICI1`–`ICI40`.
It is the wearer's own if `Whale` is 1 or `Focal` is 1. An exchange ends when
the next start on that tag, by anyone, is more than 60 s later.

**A window** [a, b) holds samples ⌊a·fs⌋ to ⌊b·fs⌋ − 1. All must be finite and b must
not exceed the end of the last sample deeper than 5 m.

| Measure | Definition |
| --- | --- |
| Vertical speed | Median depth in the last second minus that in the first, over b − a − 1 seconds |
| Nose up | Mean of sin(pitch) |
| Belly down | Mean of cos(pitch)·cos(roll) |
| Activity | Half the log10 of the mean squared distance of acceleration from its centred moving average over 2·fs + 1 samples (zeros beyond the ends) |
| Turn | Angle between the mean of (cos p·cos h, cos p·sin h, sin p) in this window and in the window before it |

**A forecast at time u** predicts [u, u + 5). For the first four measures the
outcome is that window minus [u − 3, u). The past is 17 numbers: four measures
in [u − 3, u), five in [u − 5, u), four in [u − 10, u − 5), and ln(1 + v) of the depth at u,
of the wearer's own codas and of others' codas that ended in the last 60 s,
and of the seconds since the exchange's first start.
The main forecast has u at the last click. The control has u five seconds
before the first click. A coda needs both.

**Own past.** Leave one listener out. Give each other listener a total weight of one.
Standardize the predictors, leave the intercept free, set the ridge penalty to one.
Divide the leftover by its weighted spread on the training listeners and limit it to ±4.
Then remove each exchange's mean and its straight-line drift over coda starts.

**Likeness of two codas.** exp(−d² / 0.02), where d is the distance in seconds between
their 40 intervals, zeros included. Subtract the means over both exchanges.

**Score.** Sum over all ordered pairs of different listeners: likeness × leftover × leftover,
divided by √(n₁n₂), the two listeners' scored codas. One sum per measure.
z compares it with 20,000 rotations drawn independently for every exchange, zero included,
the same turn for both forecasts. p counts rotations whose largest z is as high.
Step 2 does the same with z after minus z before.
Leaving out a date keeps the fitted forecasts and repeats the sum and the rotations.
On each date take the tag with most usable codas.

**Forecast for a date.** Guess each leftover (before removing means and drift) as the average over
other listeners' codas, weighted by likeness, with ten codas' worth of zero added.
Report the squared error saved against the mean of the same calculation over 2,000 rotations.

## Run

```sh
D="$HOME/whales2human-inputs"
(cd "$D" && shasum -a 256 -c -) < experiments/same-call/inputs.sha256
P=(uv run --no-project --with numpy==2.5.5 --with scipy==1.18.1 python -I experiments/same-call/same_call.py)
"${P[@]}" --self-check
"${P[@]}" "$D" --who
"${P[@]}" "$D" --calibrate
"${P[@]}" "$D" --score
```

## Addendum, written after the first score

2026-12-22. The plan above and its verdict stay as they were at the first commit.

**A mistake in the plan.** Tag sw133b has no row marked as its wearer's and a blank `Focal`
in all 157. Its wearer may have been silent or may have called unmarked. Earlier tests
([#276](https://github.com/DenisSergeevitch/whales2human/pull/276),
[#403](https://github.com/DenisSergeevitch/whales2human/pull/403)) left it out for that reason.
I had seen the blank field and still counted its 154 codas as heard.
Without the tag, sw133a stands for 2016-05-12.

**A lead I did not predict.** Without sw133b one measure of the five, belly-down share, scores
p = .04 in 5 s windows and .002 to .006 in 10 and 20 s windows. It leans on two dates.
I chose this view after seeing the result, so it needs listeners that did not produce it.

**One more frozen step.** Six more whales wore tags on six of these dates and heard 362 usable codas.
So far I have only compared them with each other, in 5 s windows (belly down z = −.3).
For each of their codas, take the belly-down change expected from the first listeners on other
dates, weighted by likeness as in the score. The lead survives if the products with the
real change beat rotations of the second listeners' exchanges at p ≤ .05 in 10 s windows.
Windows of 5 and 20 s and the window before the coda are reported beside it.

This step is weak. A lasting push of 0.2 passes in about 70% of tries and one of 0.1 in about 40%.
A pass keeps the lead open. A miss does not refute it.

```sh
"${P[@]}" "$D" --follow-up
```

## Added after that step

Both checks below are post hoc. Their results are on the [result page](../../theories/failed/same-call.md#trying-to-break-the-answer).

- @abarsegov [pointed out](https://github.com/DenisSergeevitch/whales2human/pull/1079#issuecomment-7932502379)
  that the frozen step fits the first listeners' own past with the second listeners among the others.
  `--follow-up` now also repeats it with the second listeners, the date in question and the same wearer's
  other tags left out of every fit behind the expectation.
- "Fitted on the other listeners" above means the other *scored* listeners, as in the committed scorer.
  An independent recount showed that the words also allow every tag. `--follow-up` prints that reading too.
