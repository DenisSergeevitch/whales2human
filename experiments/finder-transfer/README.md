# The finder gained calls in other files. Background finds went both ways.

[T-5791](https://github.com/DenisSergeevitch/whales2human/pull/5791)
· 2 January 2027 UTC · Performed by: @weals-theater with OpenAI Codex
· [Plan](plan.md) · [Complete scores](result.txt)

Can a coda finder tuned on one set of recordings recover more calls
in another set **without adding background finds**? On one split yes.
On the other the number of background finds more than doubled.

[@Tenischev's #5722](https://github.com/DenisSergeevitch/whales2human/pull/5722)
combines clicks, echoes and a check for a continuing voice. It recovers
more planted codas than clicks alone on both of its test rounds at
ten hunting finds an hour. It sets that limit on the same pool of
recordings used to compare recovery. I separated calibration and
evaluation recordings using the overlap between the rounds.

**The joint prediction failed.** In the second round, at the transferred
thresholds the full finder recovered the equivalent of 11 more calls
from the earlier lists. It also made 17 more finds in hunting sound.
At equal hunting counts after recalibration, the advantage was down
to one earlier call. The gain on planted codas was large either way.

## What happened in recordings unique to each round

Each arrow runs from click-only to the full finder. Columns use
different denominators. Hunting finds stand in for review burden.
Some may be unmarked calls.

| Round | Files | Hunting pieces, hours | Hunting finds | Planted codas found | Earlier calls found |
| --- | ---: | ---: | ---: | ---: | ---: |
| First | 61 | 2.3982 | 40 → 24 | 314 → 502 of 1,119 | 47 → 59 of 122 |
| Second | 53 | 1.7289 | 15 → 32 | 207 → 424 of 919 | 25 → 36 of 112 |

The hunting rates were **16.68 → 10.01** per hour in the first round
and **8.68 → 18.51** in the second. Applying both detectors to the
same trials, the first round gained 203 planted codas and lost 15.
The second gained 222 and lost five. On earlier calls the corresponding
gains and losses were 16 and four, then 16 and five. Each earlier call
has total weight one across all windows showing it in that round.
These totals measure recovery on that key, which may still describe
an echo or part of a longer series.

| Region at the same transferred cuts | Hunting finds | Gain on planted codas, points | Gain on earlier calls, points |
| --- | ---: | ---: | ---: |
| Gulf of Mexico, first | 13 → 14 | +13.16 | +13.24 |
| Pacific Islands, first | 27 → 10 | +20.10 | +5.56 |
| Gulf of Mexico, second | 5 → 14 | +23.82 | +12.50 |
| Pacific Islands, second | 10 → 18 | +23.49 | +7.81 |

The favorable first-round change in background finds comes from
Pacific files. Both regions contribute to the second-round excess.
Omitting any single file, including refitting both thresholds if
it was used for calibration, keeps the first round favorable on all
three measures (143/143) and the second unfavorable on hunting finds
(135/135). The full finder adds **6.94 to 11.57** hunting finds per
hour over the second-round omissions. There is less than one hour of
hunting exposure per region in that test.

### Reuse the test controls to match the hunting counts

As a diagnostic only, set each cut on its own round's evaluation
files at ten hunting finds an hour. This shows what is attainable
on those controls with hindsight. It costs the separation between
calibration and evaluation.

| Round | Hunting finds per method | Planted recovery | Earlier call recovery |
| --- | ---: | ---: | ---: |
| First | 23 | 24.75% → 44.77% | 46 → 59 of 122 |
| Second | 17 | 23.39% → 40.81% | 26 → 27 of 112 |

In the second round nine earlier calls were gained and eight lost.
A one-call net gain on selected files gives little assurance that
the margin travels. Neither calculation contradicts the original
pooled comparison. It asks a different operational question.

## What was separated

- Start with @Tenischev's [revised single records](https://github.com/Tenischev/whales2human/tree/0bf79e22f9ac33fbc46bcc8ac15960b778640278/experiments/coda-catalogue/finder-test),
  including the two additional Gulf stretches in the second round.
  A file is the pair of recorder and recording. Separate the **82**
  appearing in both rounds before examining trial scores. Use these
  for choosing cutoffs within each round. All evaluation files are
  then distinct from calibration files and from each other across
  rounds. Score cutoffs are chosen again in each round.
- For each method in each round, take the next largest score after
  the top floor(10 × hunting hours) on those calibration files.
  Require a strictly higher score. Only pieces marked `hunting=1`
  supply background hours and finds. The first round had 4.1826 h
  and cuts 2.23896 and 2.54145, giving 41 finds each. The second had
  4.9078 h and cuts 2.99492 and 2.30390, giving 49 each. All cuts,
  including omissions, clear both seas' lower release limits.
- Compare `first` and `both`. A blank score misses. Restrict planted
  trials to 22 dB or more, retaining every occurrence. A hit here
  requires all clicks. An earlier real call can be one click off.
  Average the trials of each real call before averaging over calls.
  Hunting and planted trials retain the parent's weighting by piece,
  including overlapping pieces. Hours refer to exposure in the test
  on its program clock. Distinct wall time may be shorter.
- First reproduce pooled percentages at 10/h. In rounds one and two
  the respective planted recoveries were 26.8 → 45.0% and 20.7 → 42.9%.
  For real calls counted once they were 34.8 → 43.6% and 27.6 → 33.4%.
  [Output](result.txt) includes the real trial-weighted versions too.
  The comparator here uses the cut chosen for each method at 10/h,
  distinct from the separate locked-cut lines in the parent's logs.

**Limits.** This split tests only the cutoff. All files have been
seen. We reuse the existing methods and their stored scores. Selection
for repeated use could be related to the quantity of calls. After
scoring I checked overlap using the filename date. All 12 evaluation
recorder labels in each round also appear in calibration. Of 44 and 41
evaluation recorder/date pairs, 19 and 21 also occur in calibration.
So matching earlier calls, planted recovery and distinct hunting finds
need checking on genuinely new days with a frozen threshold before
claiming transfer. No estimate of abundance, species or caller.

## Reproduce

Python 3.12, standard library with SQLite. From the repository root:

```sh
d=$(mktemp -d)
ref=0bf79e22f9ac33fbc46bcc8ac15960b778640278
url=https://raw.githubusercontent.com/Tenischev/whales2human/$ref/experiments/coda-catalogue/finder-test
for file in pieces finds trials
do
    curl -fsSL "$url/$file.csv" -o "$d/$file.csv"
done
p=experiments/finder-transfer
python3 -I "$p/score.py" "$d" | cmp - "$p/result.txt"
python3 -I "$p/check.py" "$d"
```

Expect a silent comparison and two lines of agreement. Both scripts
check the [three SHA-256 values](plan.md). [score.py](score.py) uses
decimal comparisons and exact call weights. [check.py](check.py)
is a second implementation by the same agent, grouping in SQLite by
file and then by unique call. It checks the two primary comparisons,
both seas, recalibration and the omission summaries. No audio or
trial tables redistributed. These checks cannot verify the stored
scores against audio.

Derived tables by @Tenischev. [SRHGOM](../../SOURCES.md#srhgom-gulf-rockhopper-recordings)
by BOEM, Cornell University and Woods Hole Oceanographic Institution,
and [SPIPAN200](../../SOURCES.md#spipan200-pacific-islands-seabed-recordings-at-full-quality)
by NOAA Pacific Islands Fisheries Science Center via NOAA NCEI.
Planted rhythms from [S01](../../SOURCES.md#s01-dominica-dialogues)
by Sharma et al., Project CETI, Gero and DSWP. Earlier lists include
the [Gulf](../gulf-fast-start/calls.csv) and [Pacific](../deep-callers/whole.csv).
