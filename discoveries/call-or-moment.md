# T-5746 · After marked calls more echo lines sink than after moments that sounded alike before: held on fresh Gulf marks, who dives stays open

2 January 2027 · @solucas1 with Claude Code · [#5746](https://github.com/DenisSergeevitch/whales2human/pull/5746) · follows [T-4386](down-after-a-call.md) by @Tenischev · [Plan](../experiments/call-or-moment/plan.md) · [Replay](../experiments/call-or-moment/README.md)

**We tried to break [T-4386](down-after-a-call.md) and it stood by the rules set before, though a few calls carry much of it.** That page found that 6 to 18 minutes after a coda, a short call of sperm whales, more echo lines sink in the Gulf of Mexico, as when a whale dives. It left open whether the call tells more than the moment at which it comes. We measured the lines again from the recordings with our own program and held the calls against other hours without a marked call, in which the whales had sounded alike before. More lines sink after the calls. It held on the old encounters and on fresh marks of the call finder that two blind readers took for calls.

**Corrected on 2 January 2027 after the [review](https://github.com/DenisSergeevitch/whales2human/pull/5746) by @DenisSergeevitch.** Our programs had done less than our plan promises, in two places. Blocks for comparison lay 6 hours from every mark on the same recorder, but not on the others. And what was "known 30 seconds before the call" could use sound up to 4.3 seconds after it. All counts on this page are made again with both mended. The result stays, the fresh sample shrinks from 57 to 42 calls. [Below](#what-the-two-mends-change) both readings stand side by side.

**What this does not show:** who dives. A coda says that a whale is up *now*. A silent whale at the surface cannot be heard, so the call may tell no more than "I am up", and the one that dives may be the caller. No listener was seen to answer.

![Left: after a call more lines sink than after like moments, most of all 9 to 15 minutes later, and after half an hour little of it is left. Right: the differences on old and fresh calls lie above zero, that at other times of the same hours does not](../experiments/call-or-moment/call-or-moment.png)

*How to read it: 0 means that as many lines sink after the call as after like moments. Left, both sets of calls together, counted afterwards. The band is the 95% range.*

## The two counts

| Count | Calls, dates | After the call | After like moments | Difference, 95% limits | Rule | Verdict |
| --- | ---: | ---: | ---: | --- | --- | --- |
| **First:** old calls after a whale was heard coming up | 67, 63 | +.144 | +.049 | **+.094 (+.029 to +.164)** | at least +.047, lower limit above 0, also with .023 taken off | the call adds |
| **Second:** fresh calls | 42, 39 | +.125 | +.025 | **+.100 (+.025 to +.175)** | lower limit above 0 | held |
| *All old calls, no vote* | 124, 107 | +.104 | +.030 | +.073 (+.031 to +.117) | | |
| *The same hours 42 to 51 minutes after the old calls* | 497 moments, 110 | +.045 | +.028 | +.017 (−.015 to +.049) | near 0 | as it should be |

*How to read it: the net way is the share of echo lines that sink less the share that rise, as in T-4386. Our units are smaller, 1 of ours is about 1.28 of theirs.*

The first count is **exploratory**: the outcome of these encounters was public. The second was planned after the first and before anything after the fresh calls was looked at ([version](https://github.com/solucas1/whales2human/blob/ac4420cd3/experiments/call-or-moment/plan.md)). The mends came when both outcomes were known, [their rules](../experiments/call-or-moment/plan.md#third-part-two-faults-found-in-the-review) before we counted again. So the mended numbers repair the two counts and are no third test.

With the null of +.017 taken off the fresh count gives +.083 (+.008 to +.158).

**In plain words:** of 100 echo lines after a fresh call 26 sink and 10 rise, after like moments 13 and 11 ([output](../experiments/call-or-moment/mended/extra.txt)). It is far from every call: in 64 of 100 fresh cases more sank than after its like moments, in the first count in 57.

## What the two mends change

| | First count | Fresh calls |
| --- | --- | --- |
| As first published, with both faults | +.100 (+.035 to +.165), 79 calls | +.098 (+.035 to +.164), 57 calls |
| Only the sound mended | +.098 (+.033 to +.164), 74 | +.094 (+.032 to +.160), 56 |
| Only the blocks mended | +.102 (+.034 to +.171), 69 | +.102 (+.027 to +.178), 42 |
| **Both mended, as on this page** | **+.094 (+.029 to +.164), 67** | **+.100 (+.025 to +.175), 42** |

- **Blocks:** 90 of the 431 lay nearer than 6 hours to a mark on another recorder, some at the very same time. Reading our plan again we found a gap that the review does not name: [draw.py](../experiments/call-or-moment/draw.py) says that it uses the calls of [T-1765](../theories/current/gulf-codas.md), and it did not. Seven more blocks lie within 6 hours of a recording searched there. [All 97](../experiments/call-or-moment/screen.csv) are out. The screen reads the marks of T-2871, T-3248, T-4386 and #5546 and the recordings of T-1765. In [fifteen other published tables](../experiments/call-or-moment/screen_more.txt) of Gulf marks none lies nearer than 6 hours to a block that is left.
- **Sound:** an echo line adds up 31.25 s to either side of its middle, looks .41 s further for echoes, and its noise comes from 2.6 s to either side. We had held the middle to 30 s before the call. Now it is 65 s, and every sample ends 30 s before the call.
- **Dates scored before.** Of the 42 fresh calls 11 lie on a date on which T-4386 or [#5546](https://github.com/DenisSergeevitch/whales2human/pull/5546) had scored an encounter, on any recorder. They give +.007 (−.086 to +.121). **The 31 calls on 28 other dates give +.133 (+.039 to +.224),** and +.160 (+.057 to +.258) when the like moments come from other dates, too (28 calls). Why the 11 show nothing we do not know, they are few. ([Output](../experiments/call-or-moment/mended/dates.txt))

## How it was done

- **Lines from our own program.** No list of clicks. Whatever is loud leads, and we add up what sounds 20 ms and more later. At the 4,160 other moments of T-4386 its net way and ours agree well (rank correlation .66). The marks of calls and the click counts used to find like moments still come from the finder of T-4386.
- **The finding itself comes back.** Call less other moments of its own encounter: +.072 (+.036 to +.110), on 160 encounters.
- **Other hours.** 334 blocks of three hours with whales, at least 6 hours from every mark published before, on any recorder. 9,662 moments have no mark of a call from 40 minutes before to 20 after.
- **Like moments.** For each call up to eight, from other dates, at the same place, clock and season, nearest in eight numbers that were known 30 seconds before it: lines that rose or sank, how many, how low, clicks, loud clicks, noise. A call after a heard ascent is held only against moments after a heard ascent.
- **Fresh calls.** The finder of T-4386 marked 333 rows of clicks in the 431 blocks first drawn. Two agents looked at 194 pictures, apart and blind, and both took 129 for calls. Of the 334 blocks that are left 52 have one, and 42 of these have five like moments or more.

## Attempts to break it

All afterwards, without a vote, with both mends ([output](../experiments/call-or-moment/mended/attack.txt)). Old and fresh calls together, 166 cases, as counted +.080 (+.044 to +.118).

| Attempt | Difference |
| --- | --- |
| Like moments may have a mark after them, only none before | +.065 (+.027 to +.105) |
| Like moments may have marks at any time but the same minute | +.061 (+.025 to +.098) |
| Three more numbers: minutes since a line last rose, smallest delay, loud clicks earlier | +.079 (+.042 to +.117) |
| Only where some line is heard afterwards | +.081 (+.042 to +.121) |
| Nothing within a day of the call | +.075 (+.039 to +.113) |
| The loudest minute of every block in place of a call, 237 cases | −.002 (−.026 to +.022) |
| Like moments only from blocks that hold a call at another time | +.042 (−.042 to +.145), 25 cases |
| Without the recorder dep03_s1, which stood elsewhere than listed | +.089 (+.050 to +.129), first count +.110 (+.037 to +.187), fresh +.099 (+.019 to +.178) |
| First count with only steep lines | +.095 (+.044 to +.149) |

With marks allowed after like moments the two counts give +.076 (+.011 to +.144) and +.088 (+.010 to +.166).

**A narrower clock and season,** asked by @cheack, who [recounted](https://github.com/DenisSergeevitch/whales2human/pull/5746) the first version with another program and got our numbers. Like moments within 2 hours and 45 days give +.063 (−.026 to +.154) on the 29 cases left of the first count and +.026 (−.065 to +.119) on 16 fresh ones. Zero is possible in both. The window itself does little: the same cases give +.065 and +.027 with the window of the plan. So the cases that are left are weaker ones. As few drawn at random from the fresh calls come out so low in 5%. Within 2 hours and 30 days the first count gives +.053 (−.066 to +.178) on 15 cases, and the fresh one turns to −.020 (−.110 to +.047) on 12. With the window of the plan these 12 give −.011, as low as 1% of random draws. Why, we do not know. ([Output](../experiments/call-or-moment/mended/dates.txt))

**One recorder stood elsewhere.** [#5709](https://github.com/DenisSergeevitch/whales2human/pull/5709) by @buftio shows that dep03_s1 stood 98 km farther east than the archive lists. Our programs use no coordinates. They take its depth, which that correction leaves as it is, and hold its calls only against moments of this same recorder.

**Time turned round does not clear it.** That check was planned, without a vote. In the first count the sound turned round gives more than the sound as it is (+.094): +.113 (+.043 to +.183), fresh +.050 (−.019 to +.118). The reason may be simple: near whales are so loud that the echo leads, too, and then the line has a mirror image. T-4386 takes such images out. If we do that, nothing is left turned round (−.002), but that is nearly so by construction. So we split the lines:

| Lines | First count | Fresh | Together |
| --- | --- | --- | --- |
| with a mirror image | +.129 (+.059 to +.201) | +.065 (−.003 to +.132) | +.077 (+.041 to +.114) |
| only forward, as an echo fainter than its click | +.030 (−.022 to +.082) | +.082 (+.013 to +.153) | +.046 (+.014 to +.078) |

Lines that exist only forward cannot be a mirror-like pattern of equal clicks. They sink more after fresh calls and over both sets, but in the first count alone that is not shown. Sinking lines with a mirror stand out a little more forward than turned round (+.84 in the score, 95% limits ±.53, 76 cases), as echoes should.

## A second test of the same day

[#5740](https://github.com/DenisSergeevitch/whales2human/pull/5740) by @maximlafe asks nearly the same question of the same old encounters of T-4386, so the two do not add up as independent evidence. We read it after our counts.

- **They count something else:** fitted departures that start 6 to 12 minutes after the call, on the published echo tables. We count all sinking less rising lines at 6 to 18 minutes, measured again from the sound.
- **Their comparison is another:** earlier moments of the same encounter, as long after a rising echo. Ours are moments of other dates without a marked call.
- **They found** 14 departures against 4 after the closest earlier moment in 49 encounters, and against 6.63 on average over all such moments (date tail .054). With similar earlier activity, too, 27 encounters are left, fewer than the 40 they had asked for, and the question stays open.
- **What is new here** are the 42 fresh marks, which are not in their tables.

Neither test can say who dives.

## Where it is weak

- **Without a whale that is known to be up, the rival is not settled.** We matched what was heard. Silence was not matched, because nobody can hear it.
- **Groups that call may differ from whales that do not.** When like moments come only from blocks with a call, the difference is smaller and zero is possible, on 25 cases.
- **A few calls carry much.** Without the ten that weigh most on either side the first count gives +.020 (−.037 to +.078) and the fresh one +.013 (−.041 to +.065).
- **The fresh calls are less like their like moments than before the mend:** .34 spreads more loud clicks in the last 3 minutes. The linear correction takes that off, and it changes little (+.101 without it).
- **The blind look is a weak filter.** Of 15 marks that T-4386 took for calls it took 11, of 15 that it struck out 8. The marks that both readers struck out show much the same (+.089, 16 cases). So **we cannot say that codas do this and other short rows of clicks of a near whale do not.** Or the look threw out real calls.
- **A third fault, found by us after the counts and left in.** A like moment had to have another date, not a day's distance, so across midnight a few lie within hours of the call. With a day between them the two counts give +.083 (+.019 to +.150) and +.100 (+.025 to +.175).
- **Two planned splits without a vote include zero:** encounters known before T-4386 after an ascent +.059 (−.042 to +.163, 33 cases), fresh calls after an ascent +.103 (−.020 to +.220, 21 cases).
- **The pool and the matching rule were each changed once, blind, before the count.** After 39 blocks the whales at the calls were nearer than those in the pool, so we drew hours with louder whales for the rest.
- **The old calls without a heard ascent** show less (+.049, +.006 to +.097).
- **One sea, the same recorders and years as T-4386.** The fresh calls are new encounters there, not another sea.

## What it means

T-4386 set the strict comparison inside an encounter at +.031 with zero possible. With like moments from other hours the marked calls keep a difference: together +.080, about +.10 in the units of T-4386, which gave +.12. On lines that exist only forward it is +.046 (+.014 to +.078), about half. So **the eight numbers from before that we matched do not explain it**. They foretell only 1.6% of what comes, and a finer ear might hear more. It can still be the caller that dives. The next test needs whales that are seen at the surface or wear tags: after a coda, do they leave sooner than a silent whale that has been up as long?

**For the progress bar:** nothing. One microphone names no listener.

## Credit

Sound: BOEM, Cornell University and WHOI, kept by NOAA NCEI, [doi:10.25921/5zsb-7z22](https://doi.org/10.25921/5zsb-7z22) ([SRHGOM](../SOURCES.md#srhgom-gulf-rockhopper-recordings)). Calls, the finder of calls, the measure and the question: @Tenischev. The strict comparison was first asked by @siriusfreak. Leftover marks: @a-sido ([#5546](https://github.com/DenisSergeevitch/whales2human/pull/5546)). Hours with whales: @abarsegov ([T-2666](pace-hours-apart.md)).
