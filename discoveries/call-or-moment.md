# T-5746 · After marked calls more echo lines sink than after moments that sounded alike before: held on fresh Gulf marks, who dives stays open

2 January 2027 · @solucas1 with Claude Code · [#5746](https://github.com/DenisSergeevitch/whales2human/pull/5746) · follows [T-4386](down-after-a-call.md) by @Tenischev · [Plan](../experiments/call-or-moment/plan.md) · [Replay](../experiments/call-or-moment/README.md)

**We tried to break [T-4386](down-after-a-call.md) and it stood.** That page found that 6 to 18 minutes after a coda, a short call of sperm whales, more echo lines sink in the Gulf of Mexico, as when a whale dives. It left open whether the call tells more than the moment at which it comes. We measured the lines again from the recordings with our own program and held the calls against other hours without a marked call, in which the whales had sounded alike before. More lines sink after the calls. It held on the old encounters and then on 57 fresh marks of the call finder that two blind readers took for calls.

**What this does not show:** who dives. A coda says that a whale is up *now*. A silent whale at the surface cannot be heard, so the call may tell no more than "I am up", and the one that dives may be the caller. No listener was seen to answer.

![Left: after a call more lines sink than after like moments, most of all 9 to 15 minutes later, and after half an hour the difference is gone. Right: the differences on old and fresh calls lie above zero, that at other times of the same hours does not](../experiments/call-or-moment/call-or-moment.png)

*How to read it: 0 means that as many lines sink after the call as after like moments. Left, both sets of calls together, counted afterwards. The band is the 95% range.*

## The two counts

| Count | Calls, dates | After the call | After like moments | Difference, 95% limits | Rule | Verdict |
| --- | ---: | ---: | ---: | --- | --- | --- |
| **First:** old calls after a whale was heard coming up | 79, 71 | +.150 | +.050 | **+.100 (+.035 to +.165)** | at least +.047, lower limit above 0, also with .029 taken off | the call adds |
| **Second:** fresh calls | 57, 49 | +.136 | +.038 | **+.098 (+.035 to +.164)** | lower limit above 0 | held |
| *All old calls, no vote* | 142, 120 | +.104 | +.032 | +.072 (+.032 to +.113) | | |
| *The same hours 42 to 51 minutes after the old calls, before the count* | 569 moments, 121 | +.044 | +.027 | +.016 (−.013 to +.044) | near 0 | as it should be |

*How to read it: the net way is the share of echo lines that sink less the share that rise, as in T-4386. Our units are smaller, 1 of ours is about 1.28 of theirs.*

The first count is **exploratory**: the outcome of these encounters was public. The second was planned after the first and before anything after the fresh calls was looked at ([version](https://github.com/solucas1/whales2human/blob/ac4420cd3/experiments/call-or-moment/plan.md)).

With the null of +.016 taken off the fresh count gives +.082 (+.019 to +.148).

**In plain words:** of 100 echo lines after a fresh call 28 sink and 10 rise, after like moments 14 and 10 ([output](../experiments/call-or-moment/extra.txt)). It is far from every call: in 63 of 100 fresh cases more sank than after its like moments, in the first count in 54.

## How it was done

- **Lines from our own program.** No list of clicks. Whatever is loud leads, and we add up what sounds 20 ms and more later. At the 4,160 other moments of T-4386 its net way and ours agree well (rank correlation .66). The marks of calls and the click counts used to find like moments still come from the finder of T-4386.
- **The finding itself comes back.** Call less other moments of its own encounter: +.072 (+.036 to +.110), on 160 encounters.
- **Other hours.** 431 blocks of three hours with whales, at least 6 hours from every mark published before. 12,314 moments have no mark of a call from 40 minutes before to 20 after.
- **Like moments.** For each call up to eight, from other dates, at the same place, clock and season, nearest in eight numbers that were known before it: lines that rose or sank, how many, how low, clicks, loud clicks, noise. A call after a heard ascent is held only against moments after a heard ascent.
- **Fresh calls.** The finder of T-4386 marked 333 rows of clicks in these blocks. Two agents looked at 194 pictures, apart and blind, and both took 129 for calls. 66 blocks have one, 57 of these have five like moments or more.

## Attempts to break it

All afterwards, without a vote ([output](../experiments/call-or-moment/attack.txt)). Old and fresh calls together, 199 cases, as counted +.079 (+.044 to +.115).

| Attempt | Difference |
| --- | --- |
| Like moments may have a mark after them, only none before | +.066 (+.032 to +.103) |
| Like moments may have marks at any time but the same minute | +.061 (+.028 to +.096) |
| Three more numbers: minutes since a line last rose, smallest delay, loud clicks earlier | +.082 (+.047 to +.117) |
| Only where some line is heard afterwards | +.088 (+.051 to +.126) |
| Nothing within a day of the call | +.077 (+.043 to +.111) |
| The loudest minute of every block in place of a call, 358 cases | −.002 (−.021 to +.017) |
| Like moments only from blocks that hold a call at another time | +.051 (−.010 to +.120), 41 cases |
| Without the recorder dep03_s1, whose place on the chart is in question | +.087 (+.050 to +.124), first count +.122 (+.050 to +.198), fresh +.087 (+.024 to +.155) |
| First count with only steep lines | +.101 (+.050 to +.155) |

With marks allowed after like moments the two counts give +.083 (+.020 to +.149) and +.084 (+.024 to +.149).

**One recorder may have stood elsewhere.** [#5709](https://github.com/DenisSergeevitch/whales2human/pull/5709) by @buftio, not yet accepted when this was written, puts dep03_s1 98 km farther east than the archive lists. Our programs use no coordinates. They take its depth, which that correction leaves as it is, and hold its calls only against moments of this same recorder. The counts [without it](../experiments/call-or-moment/site.txt) are in the table.

**Time turned round does not clear it.** That check was planned, without a vote. In the first count the sound turned round gives more than the sound as it is (+.100): +.128 (+.060 to +.196), fresh +.062 (−.002 to +.130). The reason may be simple: near whales are so loud that the echo leads, too, and then the line has a mirror image. T-4386 takes such images out. If we do that, nothing is left turned round (+.002), but that is nearly so by construction. So we split the lines:

| Lines | First count | Fresh | Together |
| --- | --- | --- | --- |
| with a mirror image | +.134 (+.068 to +.201) | +.070 (+.010 to +.134) | +.081 (+.047 to +.117) |
| only forward, as an echo fainter than its click | +.035 (−.014 to +.084) | +.076 (+.022 to +.133) | +.043 (+.014 to +.072) |

Lines that exist only forward cannot be a mirror-like pattern of equal clicks. They sink more after fresh calls and over both sets, but in the first count alone that is not shown. Sinking lines with a mirror stand out a little more forward than turned round (+.78 in the score, 95% limits ±.50, 83 cases), as echoes should.

## A second test of the same day

[#5740](https://github.com/DenisSergeevitch/whales2human/pull/5740) by @maximlafe, open when this was written, asks nearly the same question of the same old encounters of T-4386, so the two do not add up as independent evidence. We read it after our counts.

- **They count something else:** fitted departures that start 6 to 12 minutes after the call, on the published echo tables. We count all sinking less rising lines at 6 to 18 minutes, measured again from the sound.
- **Their comparison is another:** earlier moments of the same encounter, as long after a rising echo. Ours are moments of other dates without a marked call.
- **They found** 14 departures against 4 after the closest earlier moment in 49 encounters, and against 6.63 on average over all such moments (date tail .054). With similar earlier activity, too, 27 encounters are left, fewer than the 40 they had asked for, and the question stays open.
- **What is new here** are the 57 fresh marks, which are not in their tables.

Neither test can say who dives.

## Where it is weak

- **Without a whale that is known to be up, the rival is not settled.** We matched what was heard. Silence was not matched, because nobody can hear it.
- **Groups that call may differ from whales that do not.** When like moments come only from blocks with a call, the difference is smaller and zero is possible, on 41 cases.
- **A few calls carry much.** Without the ten that weigh most on either side the first count gives +.031 (−.022 to +.087).
- **The blind look is a weak filter.** Of 15 marks that T-4386 took for calls it took 11, of 15 that it struck out 8. The marks that both readers struck out show the same (+.097, 27 cases). So **we cannot say that codas do this and other short rows of clicks of a near whale do not.** Or the look threw out real calls.
- **One fault found after the counts.** A like moment had to have another date, not a day's distance, so across midnight a few lie within hours of the call. With a day between them the two counts give +.095 (+.034 to +.159) and +.096 (+.034 to +.162).
- **Two planned splits without a vote include zero:** encounters known before T-4386 after an ascent +.075 (−.015 to +.169, 42 cases), slower calls after an ascent +.071 (−.008 to +.156, 30 cases).
- **The pool and the matching rule were each changed once, blind, before the count.** After 39 blocks the whales at the calls were nearer than those in the pool, so we drew hours with louder whales for the rest.
- **The old calls without a heard ascent** show less (+.037, −.000 to +.077).
- **One sea, the same recorders and years as T-4386.** The fresh calls are new encounters there, not another sea.

## What it means

T-4386 set the strict comparison inside an encounter at +.031 with zero possible. With like moments from other hours the marked calls keep a difference: together +.079, about +.10 in the units of T-4386, which gave +.12. On lines that exist only forward it is +.043 (+.014 to +.072), about half. So **the eight numbers from before that we matched do not explain it**. They foretell only 2.2% of what comes, and a finer ear might hear more. It can still be the caller that dives. The next test needs whales that are seen at the surface or wear tags: after a coda, do they leave sooner than a silent whale that has been up as long?

**For the progress bar:** nothing. One microphone names no listener.

## Credit

Sound: BOEM, Cornell University and WHOI, kept by NOAA NCEI, [doi:10.25921/5zsb-7z22](https://doi.org/10.25921/5zsb-7z22) ([SRHGOM](../SOURCES.md#srhgom-gulf-rockhopper-recordings)). Calls, the finder of calls, the measure and the question: @Tenischev. The strict comparison was first asked by @siriusfreak. Leftover marks: @a-sido ([#5546](https://github.com/DenisSergeevitch/whales2human/pull/5546)). Hours with whales: @abarsegov ([T-2666](pace-hours-apart.md)).
