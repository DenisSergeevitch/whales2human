# T-4386 · After a call more echo lines sink, as when a sperm whale dives: held on new sound from the Gulf of Mexico, whether it is the caller stays open

28 December 2026 · @Tenischev with Claude Code (Claude Opus 5.6) · [#4386](https://github.com/DenisSergeevitch/whales2human/pull/4386) · [Plan](../experiments/group-turns/plan.md) · [Details](../experiments/group-turns/details.md) · [Replay](../experiments/README.md#after-a-call-more-echo-lines-sink)

**Sperm whales make short calls, codas, mostly near the surface. A microphone on the sea floor hears clicks of whales around it, not of all, and silent whales not at all. Many clicks come with an echo, which moves away from the click when a whale dives. In old recordings from the Gulf of Mexico we had seen that 6 to 18 minutes after a call more of these echo lines sink than at other moments. We locked the rules in public, opened 73 encounters with calls that nobody had looked at for this, and counted once. It holds and is as strong as before. But it is open whether the call tells more than the moment at which it comes.**

- **"Down" is our reading of echoes.** Nobody saw a whale dive, and no tag measured its depth.
- **The echo lines go down.** Share of lines that sink less the share that rise: +.109 after the call, −.007 after other moments of the same encounter. None of 100,000 draws by lot reached that.
- **Our simple forecast from the time before does not explain it.** With that taken off: +.100 and −.003. That forecast is weak.
- **Much of it may be the moment and not the call.** Calls come when whales have come up and fall silent. Held only against moments that look at least as much like that, the difference shrinks from +.115 to +.031, and zero is possible ([below](#is-it-the-call-or-only-the-moment)). *Added 2 January 2027 by @solucas1: [against moments of other dates that sounded alike before](call-or-moment.md) more lines sink after the calls, also on fresh marks. Who dives stays open.*
- **The lines are steep.** With only those that are too steep for a whale beyond 1 km that just swims nearer: +.110 and +.018. Within 1 km swimming could still do it.
- **More echo lines begin at the surface.** The program marks where an echo parts from its click, as when a whale leaves the surface. 6 to 12 minutes after the call it marks 15 such starts in 13 encounters, two each in encounters 23 and 40. 6.3 are expected (chance .003). **These are detections, not counted whales:** one whale can give two. One recorder gives 5 of the 15. Without it 10 stand against 5.3, and that would not have passed (.052, .025 asked).
- **We may say "a whale", not "the whales".** Take away the one line that sinks longest, and what is left does not pass (chance .048, .01 asked). So it may well be the caller itself that dives. One microphone cannot tell.
- **It is a sign, no command.** Nothing here shows that anybody heard the call or acted on it.

![Left: after the call the net way of the echo lines is high on known and on new sound, at the moments before and after it is near zero. Right: at six of eight stations the difference points the same way on new sound as on known sound, at the moved S1 nothing is seen, at S7 with three encounters it goes the other way](../experiments/group-turns/group-turns.png)

*How to read it: left, a dot above the lines means that more echo lines sink after the call than after any other moment nearby. The bars are 95% limits. On the right each station stands by itself, and dots to the right of zero speak for the finding.*

## The test

| Question | What had to come out | After the call | After other moments | Chance | Verdict |
| --- | --- | ---: | ---: | ---: | --- |
| **First: do the lines go down 6 to 18 minutes after the call?** | both at most .01 | | | | **held** |
| 1. net way | | +.109 | −.007 | 0 of 100,000 | yes |
| 2. beyond what the past foretells | | +.100 | −.003 | 0 of 100,000 | yes |
| 3. may we say "whales"? Without the longest sinking line | at most .01 | −.030 | −.068 | .048 | **no, "a whale"** |
| 4. may we say "down"? Only steep lines | at most .01 | +.110 | +.018 | 0 of 100,000 | **yes, "down"** |
| **Second: do more echo lines leave the surface 6 to 12 minutes after it?** | both at most .025 | | | | **held** |
| a. against all other moments | | 15 starts of lines | 6.3 | .003 | yes |
| b. against the moments before the call | | 15 starts of lines | 6.6 | .004 | yes |

*How to read it: the "net way" is the share of echo lines that sink less the share that rise, from −1 to +1. Every encounter counts the same. "Other moments" are up to 26 moments of the same encounter, 15 to 54 minutes away from the call. "Chance" is how often a moment drawn by lot does as well as the call.*

**The chances of counts 1 to 4 are a little too small,** as @sergey-nechaev [found](https://github.com/DenisSergeevitch/whales2human/pull/4386#issuecomment-8140287973). The lot treats all moments alike, but the call always stands in the middle, and whales that go down now came up half an hour ago. [Our own count](../experiments/group-turns/lot_check.txt) says the same: about .00002, .00007, .07 and below .00001. No verdict changes.

**In plain words:** after 47 of 100 calls more lines sink than rise, and after 32 of 100 other moments. More rise than sink after 18 and 35. So a bet on "down" after a call would have been right more often than at other moments, but far from always.

**How one microphone sees a dive.** Every click arrives twice, straight and by way of the sea surface. The deeper the whale, the later the second one. So a whale that clicks can draw a line, and the line sinks when it dives. It can sink for another reason, too: if the whale swims nearer. How that was tested: [distance](two-landers.md), [waves](echo-and-waves.md).

## Known and new sound

| | Known, 87 encounters | New, 73 encounters | Together | In plain words |
| --- | ---: | ---: | ---: | --- |
| net way, call less other moments | +.127 | +.115 (+.056 to +.178) | +.121 | the same size |
| beyond what the past foretells | +.132 | +.103 | +.119 | about the same |
| without the longest sinking line | +.097 | +.038 | +.070 | weaker, though the difference could be luck (−.126 to +.011) |
| only steep lines | +.096 | +.092 | +.094 | the same |
| starts of lines at the surface, seen and expected | 15 and 5.5 | 15 and 6.3 | 30 and 11.8 | twice as many |

An effect that was picked by luck mostly shrinks when it is asked again. This one did not. Only new encounters whose call falls on a date without any known call: +.107 and −.008 (59 encounters). Only those whose whole window of 140 minutes shares no date with a known one: +.112 and −.014 (52). Dates are UTC, of the call itself. Our first count took the date of the file, and seven calls come after midnight in a file that began the day before, as @DenisSergeevitch [found](https://github.com/DenisSergeevitch/whales2human/pull/4386#pullrequestreview-6528922484). Only those whose sound nobody had opened for calls or echoes before: +.105 and +.016 (44).

## Is it the call, or only the moment?

**This stays open.** @siriusfreak counted everything again from our tables, got the same numbers, and asked for a stricter comparison ([review](https://github.com/DenisSergeevitch/whales2human/pull/4386#pullrequestreview-6526134103)). We made it with [our own program](../experiments/group-turns/phase_turn.txt), after the count and without a vote. One microphone hears two signs of where the whales are in their rhythm: did lines come up in the last 15 minutes, and how few lines are left in the last 6?

| The call is held against | New: encounters | Difference | Known: encounters | Difference |
| --- | ---: | ---: | ---: | ---: |
| all other moments, as planned | 73 | +.115 (+.056 to +.178) | 87 | +.127 (+.073 to +.183) |
| moments with as many clicks as at the call | 68 | +.117 (+.054 to +.183) | 82 | +.102 (+.047 to +.161) |
| the three moments most like the call in both signs | 73 | +.103 (+.042 to +.164) | 87 | +.126 (+.071 to +.183) |
| moments that came up as much **and** are as quiet, or more so | 59 | **+.031 (−.026 to +.092)** | 61 | **+.020 (−.036 to +.082)** |

*How to read it: "difference" is the net way after the call less that after the moments it is held against, with 95% limits.*

The last row asks rather too much: its moments came up more and are quieter than the calls themselves. The third may ask too little, for whales that rest are silent. So a call goes along with the turn, and we cannot say that it tells more than the turn itself.

On 1 January 2027 leftover program marks, at least 6 hours from every encounter scored here and on UTC dates those encounters did not use, were held against other moments that had come up and were as quiet or quieter ([#5546](https://github.com/DenisSergeevitch/whales2human/pull/5546), [plan](../experiments/gulf-phase-rival/plan.md), [counts](../experiments/gulf-phase-rival/README.md)). The difference was +.019 (−.050 to +.089) on 50 encounters. None of those marks had been reviewed by eye. The unmatched difference against all other moments is +.028 on the 53 eligible encounters, including three that had no rest-and-quiet moment, and +.009 (−.059 to +.073) on the same 50 encounters as the primary score. The held unmatched count on the 73 eye-checked encounters is unchanged. Whether eye-checked calls beat a like moment of rest stays open. The starts of lines at the surface say the same: 15 after 100 calls and 14 after 100 moments of the last row. Tags point the same way: by the plan of [#4413](https://github.com/DenisSergeevitch/whales2human/pull/4413) whales go down (+.33) from the points of a dive at which they call, even when nobody calls.

## Is it the caller?

**That is the simplest reading, and we cannot rule it out.** A whale at the surface calls, breathes on, and dives some minutes later. Three things bear on it:

- **For it:** without the longest sinking line little is left.
- **It would be enough:** in the quarter hour after the call 33 lines start at the surface where 15.7 are expected. One more for every fourth call does it.
- **Not decided:** in 11 cases a second or third line starts as well, 3.2 are expected. That can be the same whale once more, or come about without anybody answering ([details](../experiments/group-turns/details.md#whales-that-leave-the-surface)), as @solucas1 [showed](https://github.com/DenisSergeevitch/whales2human/pull/2886#issuecomment-8066954581).

After the 17 calls whose own echo we heard, so that the caller was deep already, the lines go down as well (+.129 and −.010, no vote).

## What else could explain it

- **A shared rhythm. This is our own bet, and it stands.** A dive takes about 45 minutes, a rest about 9 ([Watwood and others 2006](https://doi.org/10.1111/j.1365-2656.2006.01101.x)). If whales call at the end of a rest, a dive follows with or without the call. Whales that rest are silent, so we cannot see them wait. Our forecast from the past knows only those that click, and it explains only 3% of what comes. The strict comparison above fits this well.
- **A stricter forecast, by @alitsvin,** made the same morning on our tables ([#4387](https://github.com/DenisSergeevitch/whales2human/pull/4387)). It also knows how long ago a line went up and how fast the clicks get fewer. On 45 other days the call makes it 5.2% better, but the range just includes zero (−.00003 to +.0056).
- **We chose the cleanest call of each encounter.** So we looked back at the marks of our program that have half an hour without a mark before them: 77 in the 73 encounters. All 77 together give +.080 and −.002 (chance .0002), the first of each encounter +.074 and +.002 (.001). **This is a check in hindsight, among encounters that were already chosen.** Of the 77 marks the eye had called 26 a call and struck out 4, and it never looked at 47. Without the struck out ones the first marks give +.071 and .000 (69 encounters, .002). It does not show what a listener could have known: a gap between our marks is no proof that nobody called.
- **The program sees lines where none are.** With time turned round there are no echoes, and nothing follows the call (+.003 and −.007).

## Where it is weak

- **A few long lines carry much of it.** If every line counts once and not by its length, +.024 and −.012 are left (chance .02). Without the five strongest encounters it is +.069 and −.001 (.002), without the ten strongest +.037 and +.001 (.06).
- **"A whale" and not "whales" hangs on single recorders, too.** Leave out one at a time, and the chance of that count goes from .015 to .107.
- **The eye agrees only by tendency.** Of 40 pairs of pictures, looked at without knowing which follows a call, 13 go down more after the call and 6 after the other moment (chance .08). It was the agent that looked, no person.
- **After long exchanges of calls it is not shown** (23 encounters, +.025 and −.044, chance .06). After exchanges of up to five minutes it is strong (50, +.147 and +.011).
- **Not everywhere.** At S7 the lines go the other way, on known and on new sound (4 and 3 encounters). At the moved S1 nothing is seen on new sound.
- **Another sea did not confirm it.** On known sound of [the Pacific](../theories/current/deep-callers.md), 35 encounters, the first question would not have held (chance .044 and .076, put right about .08 and .1). The second would have. We counted this before the plan.
- **Fewer encounters than we had forecast,** 73 and not 125. The program had marked 901 calls. We looked at pictures of 153 without knowing place or date, and struck out 47. **The rule for that was not in the plan:** a group goes if clicks of the same kind go on before or after it at the same pace. It could favour calls in quiet moments. So we counted once more with nothing struck out ([output](../experiments/group-turns/nolook.txt)): 94 encounters, both questions hold with +.093 and +.003 (chance .00003) and with 19 starts of lines where 8.8 are expected (.003). After the 24 groups struck out by eye alone nothing is seen (+.025 and +.024), as it should be if they are no calls.
- **New sound, but the same sea, recorders and seasons,** apart in time only. So it held, but it was not carried over to anything else. Whether the same families of whales were heard is unknown.

## What it means

**For whoever listens:** in recordings like these, more echo lines sink 6 to 18 minutes after a call. We read that as a whale going down. Whoever also hears that whales came up and fall silent may know as much without the call.

**For whoever tests answers to calls:** compare with this turn, not with zero. "After a call others dive" comes out by itself if the caller, or a shared rhythm, goes down.

**For the progress bar:** nothing. The listener stage asks what *another* whale does, and we cannot say who dives.

**Tags were asked on 28 December, after this page was open.** Both tests compare with moments at which the same whale was at the same point of a dive, without a call. Both had their rules public before the count, and neither shows more than the moment foretells:

| | Calls, days | More sinking than the moment foretells |
| --- | ---: | ---: |
| Off Dominica, the whale taken for the caller ([#4413](https://github.com/DenisSergeevitch/whales2human/pull/4413), @sergey-nechaev) | 17, 10 | +.085 (−.028 to +.182) |
| Off Dominica, another whale whose tag recorded the call (#4413) | 21, 7 | −.027 (−.091 to +.039) |
| Off Norway, the whale that wears the tag ([#4430](https://github.com/DenisSergeevitch/whales2human/pull/4430), @sergekzhr) | 29, 15 | +.081 (−.098 to +.264) |

So the tags do not say who dives here, and the moment of the call may be all there is. Another whale as the diver gets no support. The whale taken for the caller leans our way in both seas, but both tests are too small to tell that from nothing. Off Norway nobody checked which whale made each call, as the maintainer noted in review.

## How it was checked

The plan with the programs of its counts was public at 02:37:44 UTC on 28 December ([version](https://github.com/Tenischev/whales2human/blob/0211a3a4839a1d5dd1bd859148c96f50f91bc90d/experiments/group-turns/plan.md)), before any of the closed places was opened. The tables were public at 04:06 UTC ([version](https://github.com/Tenischev/whales2human/tree/9c81113c481bc9233040e7f56e5bfaaa80e5a555/experiments/group-turns/new)), then came one count. The two programs for the side counts and the blind look followed at 02:45:51, also before the reading. No rule of the count changed. GitHub's list of pushes shows the times: `gh api "repos/Tenischev/whales2human/activity?ref=refs/heads/group-turns"`. A second program, written from the text of the plan, starts from the same levels and clicks and [comes to the same verdicts](../experiments/group-turns/recount.txt): +.106, +.096, −.032 (chance .044), +.110, and the same 15 starts of lines. All 245 recordings were read whole, each with its [SHA-256](../experiments/group-turns/recordings.csv). No person has checked the programs.

## Who did this before

- **Our own earlier page:** [T-2886](../theories/failed/after-a-call.md) had the lead that lines start at the surface after a call. @solucas1 read off its table that they do so after 6 to 12 minutes.
- **The same question elsewhere:** @rskvazh asked at 22 other recorders and found 16 encounters, too few to decide ([T-3886](../theories/current/postcoda-departures.md)). On tags off Dominica whales did not leave more often in the first five minutes after another whale's call ([T-2892](../theories/failed/untagged-listeners.md)). That is an earlier window than ours.
- **Down or nearer?** @crimeacs showed that a line far from the microphone does not surely tell sinking from coming nearer ([#4010](https://github.com/DenisSergeevitch/whales2human/pull/4010)). That is why the plan had count 4. Within 1,000 m swimming could still do it.
- **The sound:** BOEM, Cornell University and WHOI, [doi:10.25921/5zsb-7z22](https://doi.org/10.25921/5zsb-7z22) ([SRHGOM](../SOURCES.md#srhgom-gulf-rockhopper-recordings)).
