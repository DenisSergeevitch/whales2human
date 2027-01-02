# T-2892 · After a tagged sperm whale calls, the other whales leave the surface about as often as at other times

@vectorvp with Claude Code (Opus 5.6) · [#2892](https://github.com/DenisSergeevitch/whales2human/pull/2892) · 25 December 2026 · [Plan, public before the score](../../experiments/untagged-listeners/plan.md) · [Output](../../experiments/untagged-listeners/score.txt) · [Checks after the score](../../experiments/untagged-listeners/after.txt) · [Replay](../../experiments/README.md#untagged-listeners)

**Not shown. Of 52 departures of other whales, 5 had a call of the tagged whale in the five minutes before. Without any link it would be 5.2 (p = .53).** [T-1606](silence-before-leaving.md) saw tagged whales leave about .115 times as often after another whale's coda. A hold that strong does not fit these whales: it would give 5 or more in 1 of 1,000 tries. **From .25 to 2.8 times as often still fits,** so a weaker hold, or a push to leave, stays possible.

**Why it matters.** Both sides are known here. The caller is the wearer of a tag. The listener is another whale, named by its tail as it dives (43 departures) or known by a tag of its own that has no table of codas (9). So "other whales" is more exact than "whales without a tag" (corrected in [#3089](https://github.com/DenisSergeevitch/whales2human/pull/3089) after a note of @DenisSergeevitch). Earlier tests of this kind had only tagged listeners, and often an unknown caller. [T-2023](../current/dive-order.md#a-listener-test-that-we-did-not-run) and [T-2699](../current/dive-order.md#sized-again-68-close-to-the-first-70-t-2699-24-december-2026) sized this test and left it unrun as too weak. An exact comparison and three more tags with a clock ([#2858](https://github.com/DenisSergeevitch/whales2human/pull/2858)) made it strong enough: 92% for an effect like T-1606's, 4% false alarms.

## The test

12 days off Dominica, 2014 to 2016. Each departure is compared with random seconds of the same two hours that are alike in how many tagged whales are down and whether one left in the last ten minutes. Departures within two minutes of a dive of a tagged whale are left out, because earlier tests have in part seen them.

| A call of the tagged whale | Departures | With a call | Expected | p, fewer |
| --- | ---: | ---: | ---: | ---: |
| **In the 5 minutes before (planned)** | **52** | **5** | **5.2** | **.53** |
| 1 minute | 52 | 0 | 1.5 | .15 |
| 2 minutes | 52 | 1 | 2.6 | .20 |
| 10 minutes | 52 | 6 | 7.8 | .24 |
| Calls of any whale | 52 | 6 | 6.7 | .43 |
| Seconds not held alike | 52 | 5 | 4.5 | .68 |
| Same day, not same two hours | 52 | 5 | 5.2 | .54 |
| Same hour | 52 | 5 | 4.9 | .63 |
| One known time | 37 | 5 | 4.1 | .83 |
| Without the three added tags | 43 | 3 | 3.8 | .39 |
| A tagged whale left 2 to 10 minutes before | 19 | 3 | 4.2 | .30 |
| No tagged whale left in the 10 minutes before | 33 | 2 | 1.1 | .93 |
| Without any one day | 38 to 51 | 3 to 5 | 3.5 to 5.2 | .32 to .65 |
| *After:* in the 5 minutes after the departure (planned, for the wording) | 52 | 0.5 | 3.5 | .023 |

If the clocks were up to 90 seconds off, the answer is the same (p .23 to .49, after the score).

**A second program,** written by another agent from the words of the plan without sight of the first, gives the same verdict: 52 departures on 12 days, 5.5 with a call before them, 5.7 expected (p = .51), and none with a call in the five minutes after ([output](../../experiments/untagged-listeners/second.txt)). The halves come from departures with two possible times. It first counted 53 departures. The plan did not say whether a joint departure is left out when only its second whale is close to a dive of a tagged whale. It is, and with that rule, changed on counts alone, it has 52. Other small choices that the plan leaves open move the expected number between 5.4 and 6.1 and p between .42 and .59.

## What this does to T-1606

- **It does not carry over at full strength.** T-1606 reads .115 times (.017 to .457). This test reads about 1 (.25 to 2.8). Both fit .25 to .46.
- **The days and callers are the same,** so this is a test on other listeners and not on other encounters. With tagged listeners, how well a tag hears codas changes just when the listener itself comes up or dives. Here the listener does not carry the tag that hears them.
- T-1606 itself did not hold that the call keeps the listener up. This result agrees.

## One lead, not a finding

**After another whale had left, the tagged whale seldom called.** 0.5 of 52 in the next five minutes, 3.5 expected (a half stands for one of two possible times). In ten minutes it is 2.5 against 6.4. The plan used this row only for the wording of a yes and expected the opposite, more calls after than before. It is one of many rows, without 31 March 2015 it has p = .07, and with only the 37 departures whose camera time is certain p = .06 (none against 2.5), a weakness that @siriusfreak [pointed to](https://github.com/DenisSergeevitch/whales2human/pull/2892) after replaying all three programs. One plain reading: departures come when the gathering, and its calling, is over. But then calls should be rare before a departure too, and they are not. [T-1442](../current/hush-then-call.md) saw codas just *after* a tagged whale itself had left, which is another question.

**Without the faults found since (29 December 2026, [#4990](https://github.com/DenisSergeevitch/whales2human/pull/4990)).** Still not shown: 5 of 52, 5.2 expected, p .53. Left out are the codas of `106a` after its tag came off and 51 codas credited to the wearer on two tags, and the clocks of `091a` and `078c` are mended. The lead stays too, 0.5 against 3.5 (p .024). [Page](../../experiments/faults-since/README.md), [output](../../experiments/faults-since/output.txt).

## Limits

- **52 departures and about 5 expected calls.** That finds only strong effects. Half as many departures after a call would be missed in about two of three tries.
- **We do not know who was near enough to hear.** Distant whales would weaken an effect.
- A tag misses calls, above all at the surface ([T-1487](../current/deaf-surface.md)). The comparison holds this alike only roughly, by the number of whales down.
- **Only 20 of the 52 departures could have gone either way.** For the other 32, all alike seconds of their two hours have a call before them or none has. The 5 departures with a call come from three days (2, 2 and 1), as @crimeacs [worked out from the output](https://github.com/DenisSergeevitch/whales2human/pull/2892). The power above already counts this.
- 14 of the 52 departures are from 31 March 2015.
- For 15 departures the camera is not known. We count half of each of two times.
- One tag, 133b, has no caller labels. It adds no calls, and its dives count as those of a tagged whale.
- The clocks of three tags come from [#2858](https://github.com/DenisSergeevitch/whales2human/pull/2858) and are exploratory. Without them the answer is the same.
- **These departures are now spent for this question.**

## Next

Days with codas on a tag and photographs of other whales after 2016. About 200 departures would find a rate of half. Until then a new cue on these 12 days would only be one more look at them.
