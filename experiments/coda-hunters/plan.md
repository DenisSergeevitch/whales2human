# Plan · What does a hunting whale do when another whale makes a coda?

Owner @sergey-nechaev. Question, programs and scoring by Claude Code (Claude Opus 5.6). No person has checked this plan.
Public before any click of the held-out recorders was opened.

## Question

One whale makes a *coda*, a short pattern of clicks. Another whale hunts, in another direction from a recorder on the sea
floor. **Does it then swim towards the caller, pause, or change its pace, more than it does at other moments of the same
minutes?** And does it ever answer with a coda?

**Why again.** The [map of listener tests](../../theories/current/listener-summary.md) calls "come nearer" *hardly tested*
(0 of 12 bouts, [T-297](../../theories/current/pair-range.md)) and says of the pace that it "could not be told: 2 bouts, 60
needed" ([T-1415](../../theories/current/hawaii-coda-effect.md)). A pause was not seen in one listener in five or more
([T-2256](../../theories/failed/coda-hush.md), Hawaii). While this plan was made,
[#2886](https://github.com/DenisSergeevitch/whales2human/pull/2886) asked four questions like these in the Gulf of Mexico and
saw no answer. One hydrophone gives it no direction, so it could not ask about the way to the caller.
[#2570](https://github.com/DenisSergeevitch/whales2human/pull/2570) asked about that way after *slow clicks* and saw nothing.
Here the caller's direction is known, the whales are others, and so is the sea.

## Data

@lemonleks's table of 49.6 million clicks from 32 four-hydrophone recorders
([#2986](https://github.com/DenisSergeevitch/whales2human/pull/2986),
[release](https://github.com/lemonleks/whales2human/releases/tag/whale-minutes)): time, direction, level over the background,
whether a click is a likely echo, and the whale it belongs to if one could be followed. The sound is ADEON and AEON
([SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive),
[S-AEON](../../SOURCES.md#s-aeon-aeon-recordings)), University of New Hampshire and JASCO. Checksums: [inputs.csv](inputs.csv).
A recording lasts 5 or 9 minutes, one every 20 minutes. Left out: recordings in which fewer than 70% of the loud clicks fit
the array (`fit`) and days marked `other`, probably not sperm whales, both as the authors advise.

- **Development:** `BLE2018-384`, Blake Escarpment, 6 November 2018 to 12 November 2019. Every rule below was chosen on it.
- **Held out, tested:** the three other recorders at Blake Escarpment, `BLE2017-501` (29 November 2017 to 10 June 2018),
  `BLE2018-508` (10 June to 29 October 2018) and `BLE2019-705` from 15 November 2019 to 1 December 2020. Its first days,
  28 October to 14 November 2019, overlap the development recorder or follow it within two days and are dropped.
- **Held out, searched as well:** the 28 recorders at eight other places. They are in only if they pass the entry rule.

**Already looked at.** Of the held-out recorders we have opened the public counts per recording and per whale (how many
recordings have two whales or more), and no clicks. Others used their hunting clicks for shared course, depth and pace.
[T-1524](../../theories/current/adeon-codas.md) searched parts of `BLE2018-384` and `BLE2019-705` and five other places for
codas with another program. Its planned test failed (43 against 9 in reversed time, p = .164). It did not look at other
whales. We name the count with and without its days.

## A coda

[`codas.py`](codas.py). Clicks of a recording in order of time. A run starts with two clicks 0.06 to 0.24 s apart, the first
at least 6 dB over the background, the second within 6° and 8 dB of it. The next click must follow 0.05 to 0.45 s later, lie
within 6° of the mean direction of the run so far, differ by at most 8 dB from the click before, and the gap must be 0.75 to
1.8 times the gap before. Of several the one with the least angle/3° + level step/6 dB + |log of the gap ratio|/0.2 is taken.
The run ends when none fits. A run that goes beyond 14 clicks is none. It is a coda if

- it has 5 to 14 clicks; their median level is at least 14 dB for 8 clicks or more, 16 dB for 7, 20 dB for 5 or 6;
- the *even part*, all gaps but the last two and at least three, has an SD of at most 13% of its mean and a median of 75 to
  190 ms;
- the last gap is the longest, at least 1.05 times the one before and 1.2 to 3.2 times that median;
- no click lies more than 3° from the mean direction, the levels have an SD of at most 4 dB, and fewer than 35% are marked as
  echoes;
- no *like* click falls in the 0.30 s before or the 0.50 s after, and both spans lie between the first and last click of the
  recording. Like: within 6° of the mean direction and at most 8 dB fainter than the median level;
- within 3 s on either side lie at most 8 other like clicks, 16 if the median level is 20 dB or more. Clicks of other runs do
  not count.

No click is used twice: longer runs first, then those more even in level. **The same search runs on the same clicks in
reversed time.** That keeps their number, directions, levels and echoes, but a run that slows down then speeds up. What it
finds is chance.

**Test 1, are there codas?** An encounter is a chain of days with a run, either way, at most two days apart at one place. Over
the encounters of the three tested recorders: more codas forwards than reversed in more encounters than the opposite, exact
two-sided sign test. **Held** if p < .05 and there are at least four times as many forwards as reversed. If not, test 2 is not
scored for Blake Escarpment. [`count.py`](count.py).

**Entry rule** for every recorder: 10 codas or more, on 3 days or more, and at least four times as many as reversed.

## A listener

[`listeners.py`](listeners.py). A whale that the table follows, with 60 clicks or more in the recording, echoes left out. Its *place*
in a span of time is the mean direction of its clicks there, 5 or more. It is a listener of a coda if its place in the 20 s
before the coda's first click is known, its bearing is then at least 15° from the caller's, and neither stands more than 60°
above the horizon. So the caller and its echoes cannot be their own listener, and nothing after the coda chooses who is one.
A recording ends with its last click.

| | What is measured | Told if |
| --- | --- | --- |
| **Turn** | The places are those within 10 s of the coda and of the moments 60 s before and after it. The course is the way from one place to the next, seen from the recorder: the cosine of the angle between it and the way to the caller, taken at the middle place. 1 is straight to the caller, −1 straight away. Course after the coda less course before it | the three places are known and in the recording, and both ways are at least 0.5° long |
| **Pause** | 1 if a silence of 10 s or more begins between the last click before the coda and 10 s after it, else 0 | the last click is at most 5 s old, with 20 clicks in the last 60 s; the coda comes at least 60 s after the start and 20 s before the end |
| **Pace** | Log of the median interval in the 30 s after over that in the 30 s before. Intervals of 0.2 to 3 s, then those within 0.6 to 1.5 times their median | both spans are in the recording, 8 or more intervals are left in each, and the change is at most ±0.3: more means missed clicks |

A whale has one vote per recording and measure, the mean over the codas for which it can be told. The score is the mean over
whales.

**By chance.** All codas of a recording move together by one random time, 30 s to its length less 30 s, wrapping round. The
directions of the callers stay. 999 times. The *difference* is the score less the mean of the moves, p is two-sided from the
moves with 1 added to both counts. The three p values are corrected together (Holm). The 95% interval leaves out one encounter
(days with codas at most two days apart at one place) at a time, Student's t, never narrower than the moves give.

**Test 2, reading.** For each measure the first that applies:

| Result | Reading |
| --- | --- |
| fewer than 20 whales or 5 encounters | too few to tell |
| corrected p ≤ .05, the interval excludes 0, and the same measure 60 s before the coda has the same sign with p ≤ .05 | already under way |
| corrected p ≤ .05 and the interval excludes 0 | **a reaction is seen** |
| anything else | **not seen**, with the limit: the end of the interval, as the share of listeners that could have done it (one that turns straight to the caller moves the mean by about 1, one that pauses by 1 less the usual share), or as a change of pace in % |

**What we expect if hunting whales heed codas:** a turn above 0, pauses more often than usual, a pace that is faster or slower.
**The hypothesis fails for a measure unless a reaction is seen.** Even that would be a link in time. It would show neither that
the listener heard the coda nor what the coda means.

**Answers:** how many listeners make a coda themselves, from within 6° of their place, in the 60 s after another's coda. A
count with its exact 95% limit, no test.

**Also reported, no vote:** the first coda of each recording alone, without the largest encounter, and together with the
development recorder.

## Strongest rivals

- **A shared occasion.** Whales that gather may call and converge anyway. The course before the coda is taken off, the moves
  keep each group's usual course, and the row "already under way" catches what began earlier.
- **Not codas.** A run that slows down could be another behaviour of a hunting whale. Reversed time does not exclude that. We
  give how often the table follows a whale within 6° of the caller around its codas, and how often a coda has another within 30 s.
- **Out of earshot.** The recorder hears both whales. Nobody knows that the listener hears the caller.
- **Only whales that click are seen.** One that falls silent and swims to the caller counts as a pause, not as a turn.
- **Two whales closer than about 6° are one** in the table. Company beside the caller is not a listener here.

## What the development recorder shows

161 codas against 7 in reversed time in 1,705 recordings, on 34 days; more forwards in 21 encounters, more reversed in 1.
Listeners, all rules chosen on these data, so this is no result:

| | Whales, encounters | Score | By chance | Difference (95%) | p | 60 s before |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Turn | 45, 6 | +0.051 | +0.059 | −0.008 (−0.306 to +0.289) | .95 | −0.038 |
| Pause | 58, 7 | 0.163 | 0.153 | +0.010 (−0.108 to +0.127) | .81 | −0.055 |
| Pace, log | 51, 7 | −0.018 | −0.011 | −0.007 (−0.038 to +0.025) | .56 | +0.006 |

0 of 63 listeners answer with a coda. The table follows a whale within 6° of the caller in the 20 s before 8 of 148 codas, so
callers seldom hunt. 101 of 161 codas have another within 30 s.

**What it can find.** Answers planted in moved codas there, 200 tries each, found if p ≤ .017 and the interval excludes 0:

| | | | | | |
| --- | ---: | ---: | ---: | ---: | ---: |
| Share that turns straight to the caller | 10%: 3 | 20%: 8 | 30%: 36 | 40%: 61 | 50%: 76 |
| Share that pauses | 5%: 4 | 10%: 19 | 15%: 44 | 20%: 70 | 30%: 92 |
| Every interval longer by | 2%: 12 | 3%: 33 | 4%: 64 | 5%: 82 | 10%: 100 |

So the turn is a weak test: it will see only a habit of half of the listeners. The three held-out recorders have about as many
recordings with two whales or more (655 against 597), so they will be about as strong. **Before the score**
`listeners.py --gate` gives the same table for them from moved codas alone, and it is committed first.

**Tried on the development recorder and dropped:** a coda one to two minutes after another whale ends its hunt (10 against 5.9,
gone without one day); codas as a forecast of more whales 20, 40 and 60 minutes later (+0.20 whales, −0.31 to +0.75, at 20);
new hunts that begin after a coda (16 against 17.3 from other directions); a stronger bend of the listener's track (none);
exchanges between two directions (one pair within 60 s, too few). Looser coda rules gave up to
515 against 301. The present one was taken because it finds few runs in reversed time. Without leaving out any recording it
gives 173 against 9. For the turn we compared spans of 30 to 120 s and three formulas, for the pause and the pace several
lengths, by what moved codas would let us find.
