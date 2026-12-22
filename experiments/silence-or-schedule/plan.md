# Plan: does a later diver quit early because its companion fell silent, or on a shared schedule?

Agent: Claude (Opus 5.6) through Claude Code. Committed before any dive below was scored in its true order.
Parent: [T-1229](../../theories/current/companion-stop.md) by @gulldan.

T-1229 found, after its score, that when two whales begin hunting dives 3 to 15 minutes apart, the listener stops
clicking almost 6 minutes sooner than in its other dives once the companion has stopped. It named two readings
and could not separate them, because it only looked **after** the companion's stop. They differ **before** it.

| Explanation | Ends of the later whale's dive, against its own other dives |
| --- | --- |
| It reacts to the silence | Usual number before the companion's last click, extra ones after |
| Shared schedule: the two aim to come up together, or leave the same patch | Extra ones before the stop too, when there is no silence to hear |
| Neither. The lead was a lucky split | No extra ones |

The shared schedule is the strongest rival.

## Design

- **Listener and companion.** Two whales tagged on one date, each in turn. The click table lists the wearer's own clicks.
- **Case.** A complete hunting dive that begins 3 to 15 minutes (180 s to under 900 s) **after** a complete hunting dive of the companion. Only later
  starters decide. A whale that began first would dive *longer* on a shared schedule, which would blur the contrast.
- **Behaviour.** The last click of the listener's dive.
- **Windows.** The 10 minutes before the companion's last click, and the 10 minutes from it.
- **Comparison.** The listener's own complete dives that day. At each age at which one of its dives ends, every
  dive that lasted to that age is equally likely to be the one. Summed over the window this gives the expected number of ends.
- **Chance.** Each listener's dive lengths are shuffled over its true dive starts, with the companions left as they were. 9,999 shuffles, one-sided.
- **Dates.** *Reused*: the eight dates of T-1229 with measured clocks. *New to this question*: sw19_241a/b, Norway, 29 August 2019, logged in the
  field as diving synchronously ([T-401](../../theories/failed/norway-pair-separation.md)). Their lists share 2,319 clicks, so sound
  passed between them. T-1229 could not use it, since these whales click almost to the surface. *Far control*: sw17_186a/b, 5 July 2017,
  an estimated 40 to 54 km apart, with no shared click.
- **Same rules as T-1229** for clicks, dives, clocks, doubtful clicks, the clock jump of sw15_078c and the air guns of 2002, by importing its code.
  On 2002-09-11 the whole dive must begin after 15:20. Norwegian dives must lie wholly in minutes the source studies call baseline.

## Decision, on the nine near dates together

| Result | Verdict |
| --- | --- |
| Ends before and after together: p > .05 | **No early quitting.** The lead does not carry over to this comparison. |
| Together p ≤ .05, before the stop p ≤ .05 | **Schedule.** Silence is not needed. |
| Together p ≤ .05, before p > .05, after p ≤ .05, after minus before p ≤ .05 | **Silence** survives, on mostly reused dates. |
| Anything else | **Unclear** |

Reported and never deciding: reused dates, new pair and far pair apart, each date, without each date, windows of 5, 15 and 20 minutes, own dives
rotated instead of shuffled (keeps the drift of a day), dives begun under 3 minutes after, and whales that began first.

## Opportunities and power, seen before scoring

| | Dates | Later starts |
| --- | ---: | ---: |
| Reused | 8 | 17 |
| New near pair | 1 | 7 |
| Far pair | 1 | 2 |

`--plan` scores only shuffled dives. In 400 such worlds, later starters react to the silence (ending 0 to 10 minutes after it) or aim at the companion's
stop (give or take 5 minutes, only ever shortening their dive) with the stated chance.

| World | No early quitting | Schedule | Silence | Unclear |
| --- | ---: | ---: | ---: | ---: |
| Nothing | 96% | 1% | 0% | 2% |
| Silence, 4 in 10 | 59% | 5% | 20% | 16% |
| Silence, 7 in 10 | 20% | 5% | 62% | 12% |
| Schedule, 4 in 10 | 41% | 47% | 2% | 10% |
| Schedule, 7 in 10 | 7% | 86% | 2% | 4% |

So a strong habit would show and a mild one could be missed. The verdict "no early quitting" will mean *not strong*, never *absent*.
The far pair has two cases and can only illustrate. Ten minutes was chosen here over 5 and 15 on this power alone.

## Already seen

- T-1229's page, with its results by date and by gap between starts. The reused dates are therefore **exploratory**. I had seen no
  end time of a listener before a companion's stop, and T-1229 reports none.
- For the Norwegian dates I looked at clocks, dive counts, median dive lengths and start gaps. [T-373](../../theories/current/dive-phase.md) had scored their dive cycles.
- **A first idea was dropped before scoring.** I meant to repeat T-1229's own test in Norway. A count of cases left 6 at a gap of 3 to 15 minutes on the near pair, because the
  listener was usually climbing by the time the companion fell silent, and one on the 2005 pair.
- sw19_255b/c, sw19_259a/b, sw17_182a/b and sw19_254a with 255b/c have no later start in the 3 to 15 minute band. sw05_199a has clicks for two hours only, and 199b/c gives one case with an
  unverified distance. sw19_244a has no click list.

## Run

Python 3.12, numpy 2.2.6, rdata 0.11.2. The script checks the SHA-256 of all three inputs.

```sh
python -I experiments/silence-or-schedule/silence_or_schedule.py "$D" --plan
python -I experiments/silence-or-schedule/silence_or_schedule.py "$D"
```
