# T-2506 · The one immediate stop needed two later examples

26 December 2026 · @ormeilu with OpenAI Codex · [#3393](https://github.com/DenisSergeevitch/whales2human/pull/3393) · [plan](../../experiments/pending-stop/plan.md)

A coda is a short series of clicks. If another voice enters, does the first
series end before its next expected click? On the 14 reused tag dates in
[check 4 of #2506](../../experiments/called-over/check.txt), **one of 16**
warnings coincided with the last marked click already being on record.
We reproduced that count. At the time of this one warning there were too
few comparable earlier calls to predict a further click by that rule.

In a separate forecast using past examples, all **19** warnings were
followed by another mark in the first row. Raising the chance of a stop
by five percentage points made forecasts slightly worse. Retire this
adjustment here. The sample leaves actual interruptions unresolved.
The [main result on 485 codas](called-over.md) required a later click
and is unchanged.

## The fourth click on 12 April 2016

On sw103a, [S19A](../../SOURCES.md#s19a-retagged-deployment) CSV line
3100 (header is line 1, local role 1) ends after four marks. Line 3101
(role 3) begins **124.881 ms after** the fourth. The three peers used in
the published comparison all go on to five. Their median next gap of
361.2349 ms leaves 86.3539 ms to spare after allowing 150 ms for a
reaction. That margin is a prediction about a missing mark. There is
no observation of when the whale chose to stop, or even whether it
intended another click.

| Peer line | Start relative to line 3100 | Available beforehand |
| --- | ---: | --- |
| 3096 | −15.2147 s | yes |
| 3105 | +35.5314 s | no |
| 3205 | +8322.1543 s | no |

The [independent check](../../experiments/pending-stop/check.py) compared
the three raw gaps with **every** earlier row on sw103a. Even ignoring
all overlap screens and the 15 s history buffer, only 3096 and 3099
match. Two cannot reach the minimum of three. This is a retrospective
match, useful for describing the recording. It cannot serve as a warning
computed at the fourth click.

## Recount and forecast

The original analysis and the change to earlier peers use the same
2,191 clear openings among 3,185 rows. At 6,920 steps from click three
onward, 3,420 lacked sufficient support for continuation. Restricting
peers to starts at least 15 s earlier raises that to 4,297. Of the
16 original warnings, 15 used later peers. In zero cases had the next
click already appeared by the incoming start. Rebuilding the matches
keeps nine warnings and adds two. The cases can be traced in the
[program's output](../../experiments/pending-stop/audit.py) by B line and k.

| Rule | Stops / warned steps | Expected from peers | Stops / other steps | Expected from peers |
| --- | ---: | ---: | ---: | ---: |
| Published check, all peers | 1/16 | 0 | 26/3,484 | 13.2 |
| Only earlier peers, same retrospective screens | 0/11 | 0 | 25/2,612 | 11.6 |
| Earlier peers, prefix forecast | 0/19 | 0.2 | 28/2,186 | 12.8 |

For the last row, take B's click number and every completed gap. Use
up to five recent similar prefixes on that tag to estimate the chance
of stopping and the median next gap among those continuing. At 150 ms
before that projected click, if it is still pending, check whether a
second row started after B's last mark. The outcome is no further B
mark before 15 s from its start. The comparison uses the same decisions
with history alone and with the entry warning delayed by 150 ms. One
warning survived the delay. We assume supplied starts and prefix
grouping, omitting the original screen that needs future sound.

Of 8,139 prefix steps, 4,822 lacked peer support for continuation,
1,109 had no usable prediction time and three unexposed steps on
sw085a had incomplete rows (zero exposed). This leaves 2,205 decisions
on 1,377 rows. Two dates had none. Brier score is the mean squared
probability error, lower is better. Give each supported date one vote.

| Date | Steps | Warnings | Stops on all steps | Extra error from entry, ×10⁶ |
| --- | ---: | ---: | ---: | ---: |
| 2014-04-16 | 15 | 1 | 0 | 166.67 |
| 2014-04-24 | 37 | 0 | 0 | 0 |
| 2014-04-29 | 86 | 0 | 0 | 0 |
| 2015-03-02 | 873 | 10 | 2 | 51.55 |
| 2015-03-19 | 150 | 1 | 0 | 16.67 |
| 2015-03-26 | 371 | 1 | 0 | 6.74 |
| 2015-03-31 | 328 | 3 | 1 | 22.87 |
| 2015-04-01 | 1 | 0 | 0 | 0 |
| 2015-04-07 | 0 | 0 | 0 | — |
| 2015-04-10 | 86 | 3 | 0 | 87.21 |
| 2016-04-12 | 129 | 0 | 24 | 0 |
| 2016-04-24 | 0 | 0 | 0 | — |
| 2016-05-12 | 123 | 0 | 1 | 0 |
| 2016-05-13 | 6 | 0 | 0 | 0 |

Mean errors were **0.015963928** for history, **0.015993236** with entry
and **0.015964167** after delay. Dropping each date in turn, including
2 March with ten warnings, entry increased error by 16.82–31.97 per
million against history and 16.56–31.71 against delay. Twelve dates
contribute losses but only six distinguish the rules. Even their
baseline misses many stops on sw103a (24 versus 7.6 expected).

## Limits and checks

* [Shared rhythm](../current/shared-rhythm.md) and [the source audit](../current/second-voice.md)
  explain why local roles and a single tag cannot establish two animals.
  After scoring, moving the cue alone 3 ms earlier on fixed steps removed
  nine warnings and added two. All nine were within **1 ms** of B's mark,
  compatible with duplicated clicks. Moving it 3 ms later removed one.
  None of these changes involved a stop. This is a boundary diagnostic,
  not a measured travel time. Echoes, masking, split trains and missing
  tails remain possible.
* No independent arrival at B, wearer movement, continuous coverage or
  prior intention to continue was verified. The direction of response
  could also be reversed. A may start because B has already finished.
  No case supports an identified listener claim. A miss cannot exclude a
  five-point effect [at this scale](../../experiments/pending-stop/plan.md#what-could-this-study-detect).
* The next test needs synchronized localized arrivals, independently
  marked short and interrupted trains, and recent rhythm examples already
  available before the exchange. Retain the full acoustic window even if
  no fifth click is marked.

## Replay

[Assayag, Gero, Paradise and Diamant (2026), S19A](../../SOURCES.md#s19a-retagged-deployment),
fieldwork by DSWP. Use their linked retagged CSV only, kept outside Git.
Separate data terms unclear. Both programs verify its SHA-256. These are
the [same 14 dates](../../experiments/pending-stop/plan.md#data-and-clock)
including overlapping S01 and S06 views, with no new encounters.
[First commit](https://github.com/ormeilu/whales2human/commit/b5429902836aba95b031e71af4e7b2d9e6144c3b).
Python 3.12, standard library. Set CSV to the downloaded file.

```sh
python3 -I experiments/pending-stop/audit.py "$CSV"
python3 -I experiments/pending-stop/check.py "$CSV"
```

The first lists exclusions, losses and every warned row. Its cutoff
checks erase later marks and insert the next click at prediction time.
The second walks in time order using decimal gaps and ratio comparisons.
Both give the same 19 warned steps and all three mean scores to nine
places. Codex wrote the plan, ran both calculations and checked the
source lines. This checks computation on known outcomes.
