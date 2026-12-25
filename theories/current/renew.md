# T-190 | All 33 early returns to rapid clicking fall outside the paired test

**Inconclusive.** In four Norwegian tag records, 33 of 566 scorable buzzes
had a return to rapid clicking within ten seconds. None survived as a
target of the paired forecast. Even perfect predictions of the selected
labels would tell us little about the proposed response.

## What dropped out

Each row starts with every buzz on the target tag in the filtered
[S101B tables](../../SOURCES.md#s101b-buzz-tables). Exclusions are sequential.
Parentheses count positive targets within each column. Missing includes any
unscorable member of the triple. Across all 696 marks, 130 lacked a usable
six-bin run, including some already excluded for other reasons.

| July 2017 tag | All | Outside overlap | No recent B | No qualifying A | Missing | Scored |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 182a | 142 (4) | 64 (2) | 15 (0) | 54 (2) | 1 | 8 |
| 182b | 88 (9) | 0 | 28 (3) | 48 (6) | 0 | 12 |
| 186a | 188 (20) | 34 (10) | 18 (1) | 123 (9) | 4 | 9 |
| 186b | 278 (0) | 29 (0) | 11 (0) | 224 (0) | 3 | 11 |

At a marked B onset, take the immediately previous B buzz ending within
600 seconds and the latest A buzz completed by onset. Require A to have
ended after the previous B ended and at least 30 seconds before onset.
A more recent completion blocks a fallback. Require complete marks in the
joint window. For each mark, read up to ten seconds of detected click rates.
Within one continuous run look for two bins above 5 Hz, then anywhere
later two consecutive bins at or below 5 immediately followed by two above.
See the [plan](../../experiments/renew-plan.md) for bin checks and weights.
A zero means no such sequence detected in usable bins. Shorter marks
have fewer chances. An onset and a valid future window are retrospective
selection conditions. Nothing here predicts whether a buzz will start.

## Two false alarms

On July 1, sw17_182a_44 preceded sw17_182b_35 (prior 34).
On July 5, sw17_186a_92 preceded sw17_186b_134 (prior 133).
These were the only two positive donor flags. Both raised the probability
from zero to 0.095 with a negative target. The other 38 stayed at zero.

Each date trained on all 20 trials of the other date. Both missed the
planned minimum of 25. Consequently the nearest-neighbor model used every
training trial regardless of depth, speed, lag or history. Its probability
was zero because the training labels were constant. Each updated forecast
added 0.10 times the donor flag centered on 1/20, clipped to [0,1].
Each date gave mean Brier loss 0.00045125 against zero. Every circular
shift within recipient tied because all targets were zero. The loss increase
was zero for 182a and 186a, 0.009025/12 for 182b and 0.009025/11 for 186b.
Keeping one target per donor changed nothing. Neither date drives the result.
Two recording days cannot establish uncertainty across populations.

Shifting donor times by -60 seconds left 17 and 18 trials respectively,
all forecasts zero. At +60 seconds both dates had 16 trials, with loss
increases of 0.0004785 and 0.0010986. Neither shift recovered a positive
target. The update failed here. The biological question stays open.

## Interpretation and replay

@TeaOwl used Codex for design, implementation and checks. A separate
CSV pass encoded runs as strings, matched `FF[FS]*SSFF` by regular expression
and rebuilt all 40 triples and their errors. This checks arithmetic only.
The [replay](../../experiments/README.md#t-190-early-renewal) prints every
case. The [earlier screen](https://github.com/DenisSergeevitch/whales2human/pull/181)
addressed annotation differences. These 2017 dates already appeared in
[#121](https://github.com/DenisSergeevitch/whales2human/pull/121) and
[#123](https://github.com/DenisSergeevitch/whales2human/pull/123).
Both directions share one encounter per date. This is exploratory.

Use [S101T](../../SOURCES.md#s101t-paired-tag-times) attachment through
earlier release and [S148M](../../SOURCES.md#s148m-norwegian-minute-records)
recording offsets from #148 (-282, 0, 0, +5 seconds in table order).
We rely on the original teams' assignment of buzzes to wearers.
We cannot check echoes, missed detections, competing sources, range or
travel time from these tables. A 30-second gap cannot establish hearing.
Prey, dive phase and exposure may affect both tags. B may already have
started pursuing prey before A finished. On new synchronized pairs,
check for both target classes and adequate training counts under the
same rule before evaluating improvement. Seek independent acoustic
assignments and information about prey and exposure.

[Independent check by @siriusfreak](https://github.com/DenisSergeevitch/whales2human/pull/190#issuecomment-7892751817) reproduced all 40 forecasts and rebuilt the renewal labels from contiguous runs on the same recordings.
