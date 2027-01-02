# After a call more echo lines sink: details

[Page](../../discoveries/down-after-a-call.md) · [Plan](plan.md) · [Replay](../README.md#after-a-call-more-echo-lines-sink)

## From sound to encounters

| Step | Number |
| --- | ---: |
| hours of 18 deployments that a first look had covered | 30,471 |
| of these with many clicks, looked at more closely in 8 further pieces | 8,567 |
| occasions with something that may be a call, 6 hours or more from every known call | 282 |
| calls that the program marked there after reading the sound around | 901 |
| calls looked at as pictures, without place, date or echo, in three rounds | 153 |
| struck out: trains of clicks, or clicks of several whales | 47 |
| encounters with a call | **73** |
| of these with whole sound, so that they count | 73 |

The forecast in the plan was about 125 encounters. The program marks many hints in crowds of clicks that are no calls once the sound around them is read. The three rounds had 140, 9 and 4 pictures, and [looks.csv](looks.csv) has every word. As a working rule we struck out a group if clicks of the same kind go on before or after it at the same pace. This rule was made during the look and is not in the plan, which it should have been. The count without it stands [below](#nothing-struck-out). The column `looked` in [calls.csv](calls.csv) is something else: it says whether a call lies in the pieces of the first look. The echo pictures that the same program draws were not looked at, as the plan asks.

## Every place

Net way after the call and after the other moments, new sound ([output](count.txt)). The known sound stands beside it ([output](known.txt)).

| Place | New: encounters | After the call | Other moments | Known: encounters | After the call | Other moments |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| S1 | 8 | +.254 | +.006 | 7 | +.124 | +.014 |
| S1 moved | 9 | +.000 | −.009 | 14 | +.120 | +.057 |
| S3 | 8 | +.093 | −.016 | 6 | +.327 | −.049 |
| S3 moved | 8 | +.131 | −.021 | 20 | +.143 | −.021 |
| S6 | 21 | +.091 | −.013 | 16 | +.100 | +.000 |
| S7 | 3 | −.067 | +.034 | 4 | +.000 | +.048 |
| S9 | 10 | +.175 | −.004 | 14 | +.165 | +.014 |
| S9 moved | 6 | +.108 | +.010 | 6 | +.060 | +.005 |

Without any one place the first count stays between +.091 and +.124 after the call, with a chance of 7 in 100,000 at most.

S6 has more encounters here because the plan took in `dep01_s6`, the practice recorder of T-2871. The lead was not found there.

## Counts without a vote

All on the new sound ([output](side.txt), [known and new together](both.txt)).

| What | Encounters | After the call | Other moments | Chance | In plain words |
| --- | ---: | ---: | ---: | ---: | --- |
| the count of the plan | 73 | +.109 | −.007 | 0 of 100,000 | |
| against moments before the call only | 73 | +.109 | −.001 | 0 of 100,000 | holds |
| against moments after it only | 73 | +.109 | −.012 | 0 of 100,000 | holds |
| after fast calls | 41 | +.119 | +.016 | .002 | holds |
| after slower calls | 32 | +.096 | −.035 | .00005 | holds |
| every line once, not by its length | 73 | +.024 | −.012 | .02 | much weaker: long lines carry it |
| without the two longest sinking lines | 73 | −.069 | −.103 | .057 | not shown |
| every day of a recorder once | 70 | +.119 | −.003 | 0 of 100,000 | holds |
| without the five strongest encounters | 68 | +.069 | −.001 | .002 | weaker, holds |
| without sound opened for calls or echoes before | 44 | +.105 | +.016 | .001 | holds |
| no known call of any recorder on the date of the call | 59 | +.107 | −.008 | .00001 | holds |
| no date shared by the two windows of 140 minutes | 52 | +.112 | −.014 | .00001 | holds |
| no known encounter at the recorder within 72 hours | 48 | +.117 | −.002 | .00002 | holds |
| other moments without a call within 15 minutes | 73 | +.109 | −.011 | 0 of 100,000 | holds |
| other moments with as many clicks as at the call | 68 | +.112 | −.005 | 0 of 100,000 | as many clicks alone do not do it, but see the next section |
| exchanges of calls up to 5 minutes long | 50 | +.147 | +.011 | 0 of 100,000 | strong |
| longer exchanges | 23 | +.025 | −.044 | .061 | not shown |
| callers whose own echo is heard | 17 | +.129 | −.010 | .004 | holds |
| callers without an echo of their own | 56 | +.103 | −.005 | .00008 | holds |
| all calls within 20 minutes alike | 73 | +.106 | −.007 | 0 of 100,000 | not a matter of the cleanest call |
| all 77 marks after half an hour or more without a mark | 73 | +.080 | −.002 | .0002 | a look back, see below |
| only the first of them in each encounter | 73 | +.074 | +.002 | .001 | a look back, see below |
| the same without 4 that the eye had struck out | 69 | +.071 | .000 | .002 | a look back, see below |
| time turned round | 73 | +.003 | −.007 | .21 | no echo, no effect |

**Dates** are UTC, of the call itself. Until the [review](https://github.com/DenisSergeevitch/whales2human/pull/4386#pullrequestreview-6528922484) by @DenisSergeevitch we took the date in the name of the file. Three known and seven new calls come after midnight in a file that began the day before. The window of an encounter runs from 68 minutes before the call to 72 after it.

**Marks after a gap.** The plan asked for every call after half an hour or more without one and called it what a listener could know at the time. That was too much. The marks are groups of clicks that our program took for a call. They are picked afterwards, and only inside encounters that were chosen for another call. There are 77 of them. The first count took only the first one of each encounter, 73, against the words of the plan. The eye had called 26 of the 77 a call (25 of the 73), struck out 4 and never looked at 47 (44). And a gap between marks does not show that nobody called: the program can miss a call.

**So many counts without a vote find something by chance here and there.** They are here to show where the finding is weak, not to add to it.

## Moments like the call

After the count, without a vote, asked by @siriusfreak in the [review](https://github.com/DenisSergeevitch/whales2human/pull/4386#pullrequestreview-6526134103). Program [phase_turn.py](phase_turn.py), [output](phase_turn.txt), with the known sound and the Pacific. Two signs are taken before every moment: the net way of the pieces in the last 15 minutes (below zero if lines came up), and the number of pieces in the last 6. New sound:

| The call is held against | Encounters | Net way after the call | Other moments | Difference | Whales that leave, for 100 calls | For 100 moments |
| --- | ---: | ---: | ---: | --- | ---: | ---: |
| all other moments | 73 | +.109 | −.007 | +.115 (+.056 to +.177) | 21 | 9 |
| came up as much or more | 69 | +.092 | +.013 | +.078 (+.020 to +.141) | 17 | 12 |
| as quiet or quieter | 69 | +.098 | +.009 | +.089 (+.028 to +.154) | 20 | 10 |
| **both** | 59 | +.063 | +.032 | **+.031 (−.026 to +.092)** | 15 | 14 |
| came up at all, and as quiet or quieter | 68 | +.093 | +.023 | +.070 (+.006 to +.136) | 19 | 13 |
| the three nearest in both signs | 73 | +.109 | +.006 | +.103 (+.042 to +.164) | 21 | 8 |

**How strict "both" is:** the moments that it leaves have a net way of −.109 before them and 7.0 pieces, the calls themselves +.038 and 11.7. So the calls are held against moments that are further in the turn than they are. That can hide an effect. The 14 encounters whose call is itself the furthest moment fall out. The three nearest have no such lean, but whales that rest are silent, and then two moments that sound alike can be far apart in the rhythm.

## Is the lot fair?

@sergey-nechaev [asked](https://github.com/DenisSergeevitch/whales2human/pull/4386#issuecomment-8140287973) after the count. The call stands in the middle of its moments, 15 to 54 minutes from each. A whale that goes down now came up half an hour ago, so moments 30 minutes apart lean opposite ways (−.43 on new sound, −.52 on known sound). The middle then lies further from the mean than a moment drawn by lot, with no effect at all. They made 4,000 sets without an effect and found *z* 1.2 times too large. We took another way, from the mean square difference of the moments that are no call ([lot_check.py](lot_check.py), [output](lot_check.txt)):

| New sound | *z* by the lot | Too large by | *z* put right | Chance by the lot | Put right, about |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1. net way | 4.7 | 1.15 | 4.1 | 0 of 100,000 | .00002 |
| 2. beyond what the past foretells | 4.5 | 1.19 | 3.8 | 0 of 100,000 | .00007 |
| 3. without the longest sinking line | 1.7 | 1.14 | 1.5 | .048 | .07 |
| 4. only steep lines | 5.5 | 1.13 | 4.8 | 0 of 100,000 | below .00001 |

For the whales that leave the surface *z* is not too large on the new sound (.91). All other chances of the net way on this page, in the outputs and for the Pacific come from the same lot, so they are a little too small, too. The 95% limits come from encounters drawn again and do not depend on it.

## What single recorders carry

The 73 encounters come from 16 of the 18 deployments ([output](phase_turn.txt)).

- **Whales that leave:** `dep02_s9_2` gives 5 of the 15, with 10 encounters. Without it 10 leave where 5.3 are expected (chance .052, against the moments before the call .063). Without any other one the first chance is .014 at most. If whole deployments are drawn again, the difference is +.119 for an encounter (+.009 to +.227).
- **Net way:** with whole deployments drawn again +.115 (+.067 to +.163). Without the ten encounters that weigh most +.037 and +.001 (chance .06).
- **Without the longest sinking line:** without one deployment at a time the chance goes from .015 to .107.

## Nothing struck out

The eye struck out 47 of 153 pictures by a rule that the plan did not have. So all was counted once more as if the eye had struck out nothing ([no_look.py](no_look.py), [tables](nolook), [output](nolook.txt)). For that 68 more recordings were read whole ([all 313](nolook/recordings.csv)). There are 94 encounters then. 70 keep their call, and in 24 the call is a group that the eye had struck out.

| | As planned, 73 encounters | Nothing struck out, 94 encounters |
| --- | --- | --- |
| 1. net way | +.109 and −.007, 0 of 100,000 | +.093 and +.003, .00003 |
| 2. beyond what the past foretells | +.100 and −.003, 0 of 100,000 | +.087 and +.004, .00001 |
| 3. without the longest sinking line | −.030 and −.068, .048 | −.040 and −.064, .12 |
| 4. only steep lines | +.110 and +.018, 0 of 100,000 | +.097 and +.024, 0 of 100,000 |
| whales that leave after 6 to 12 minutes | 15 and 6.3, .003 | 19 and 8.8, .003 |

**The verdicts are the same.** After the 24 struck-out groups nothing is seen: +.025 and +.024 ([output](phase_turn.txt)). That fits groups that are no calls. It would also come about if the rule had kept the calls of a quiet moment and dropped others.

## Whales that leave the surface

What is counted is starts of echo lines at the surface, found by the program. One whale can give two. The 15 after 6 to 12 minutes stand in 13 encounters, two each in 23 and 40 ([list](new/leaving.csv)). That a start is a whale leaving the surface is our reading.

In steps of 3 minutes from the call on, new sound, 73 encounters:

| Minutes after the call | 0 to 3 | 3 to 6 | 6 to 9 | 9 to 12 | 12 to 15 | 15 to 18 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| whales that leave | 3 | 6 | **9** | **6** | 9 | 7 |

*The plan asked about the minutes in bold. The other moments have about 3 in three minutes. So it does not end at 12 minutes, it goes on to 18.*

In the quarter hour after the call, counted as T-2886 did ([output](both.txt)):

| | Known, seen and expected | New, seen and expected | Together | Chance, together |
| --- | ---: | ---: | ---: | ---: |
| all whales | 25 and 13.7 | 33 and 15.7 | 58 and 29.3 | 0 of 100,000 |
| encounters with one or more | 19 and 11.5 | 22 and 12.5 | 41 and 24.0 | .00003 |
| whales beyond the first | 6 and 2.2 | 11 and 3.2 | 17 and 5.3 | .0001 |

The last row does not show that others than the caller leave. If the caller leaves and others leave as often as at other moments, there are more whales beyond the first, too.

## The blind look at the lines

40 encounters by lot, two pictures each of 20 minutes, one from the call on and one from another moment. In random order, without a word on them. The agent wrote down what the lines do from 6 to 18 minutes ([words](blind_words.txt), [key](blind_key.csv), [output](blind.txt)). It knew the result of the count by then, but not which picture was which.

| | down | up | both | level | nothing |
| --- | ---: | ---: | ---: | ---: | ---: |
| after the call | 16 | 4 | 8 | 7 | 5 |
| after the other moment | 9 | 9 | 11 | 6 | 5 |

In 13 pairs the picture after the call is more down, in 6 the other one, 21 are alike. Chance .08, so the eye leans the same way and does not show it.

## Sound opened before

Of the 73 encounters 5 have only recordings that no table of this project names. For 67 a program had read the first two minutes of one of the recordings for the pace of clicks ([T-2666](../../discoveries/pace-hours-apart.md)). For 29 some of the sound had been opened for calls or echoes ([list](opened.csv)): by T-1765 and others for calls, by our own T-2975 and T-3821 and by the pages on [echo lines](../../theories/current/echo-lines.md) and [echo direction](../../theories/current/echo-direction.md) for echoes. No ways up or down after a call were counted in any of them. Without these 29 the first count gives +.105 and +.016 (chance .001).

## The second program

[recount_turn.py](recount_turn.py) is written from the text of the plans and not from [turn.py](turn.py). It starts from the same levels and clicks ([output](recount.txt)).

| | First program | Second program |
| --- | ---: | ---: |
| 1. net way after the call | +.109 | +.106 |
| 2. beyond what the past foretells | +.100 | +.096 |
| 3. without the longest sinking line, chance | .048 | .044 |
| 4. only steep lines | +.110 | +.110 |
| whales that leave after 6 to 12 minutes | 15 | 15 |

At 1,765 of 1,971 moments both give the same net way, the largest difference is .167. Where two lines cross or an echo is faint, they sometimes choose another straight minute. On the known sound of the Pacific, with fewer whales at once, it was 1,155 of 1,188 ([output](pacific_recount.txt)). The whales that leave the surface are the same at every moment.
