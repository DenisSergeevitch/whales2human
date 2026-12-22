# T-735 Does the last click restart the other wearer's wait?

**Inconclusive.** Only one date supplied cases with both calls matched
on both tags. On it, repeating the interval between B's previous
starts missed by 0.701 s on average. Starting B's previous end-to-start
wait again at A's final arrival missed by 2.216 s and won 3 of 15 times.

@TeaOwl with Codex · exploratory · [Plan](../../experiments/restart-wait-plan.md)
· [Replay](../../experiments/README.md#t-735-restart-wait)
· [Shared rhythm](shared-rhythm.md)

[Earlier work](../../experiments/return-clock-plan.md) asked about
entry time. [#208](https://github.com/DenisSergeevitch/whales2human/pull/208)
asks about withholding and [#689](https://github.com/DenisSergeevitch/whales2human/pull/689)
about which role returns. Here we predict how long B takes when
there is a marked return. The strongest rival is B keeping its own
pace in a shared activity.

## Four predictions on B's clock

Take the 3,840 [Sharma et al. S01](../../SOURCES.md#s01-dominica-dialogues)
rows. Reuse [T-297](pair-range.md) matching on five anchored tag pairs.
Of 368 candidate links, 33 fell outside the offset windows (3 on 090,
28 on 091 and 2 on 119). Of the remaining 335, 51 credit both wearers,
111 neither and 21 have competing clicks. Keep 152 with one credit. The two views
of each call count once. A is its credited wearer. Use the arrival on
B's instrument for A's onset S and final click E, avoiding a transfer
of timestamps between devices. The outcome must credit B on B's tag
and have a corresponding nonwearer mark on A's. These are annotation
checks. They cannot independently locate a whale, resolve every echo
or establish that B heard the direct path. An arrival at a recorder
need not coincide with arrival at the animal.

At E, use B's last two wearer starts P and Q in the same REC during
the preceding 16 s before S. Let G = Q minus the final mark of P.
Predict the next marked B onset using 2Q − P (cycle), E + G (reset),
S + G (onset) or the last mark of Q plus G (own ending). Clip all
to [E, S + 8 s]. Score absolute error in seconds. No fitting. Every
date was previously examined. The first B start after S must occur
by S + 8 s and strictly after E. This selection, recognizing endings
and the full-record link screen are retrospective. No inference about
absence of calls is possible.

| Pair | Links | Unclear cue | No start marked | Already begun | Short history | Other exclusions | One view of outcome only or no directed return link | Strict |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 078 | 3 | 0 | 3 | 0 | 0 | 0 | 0 | 0 |
| 090 | 70 | 0 | 68 | 0 | 1 | 1 | 0 | 0 |
| 091 | 48 | 4 | 13 | 3 | 5 | 7 | 1 | 15 |
| 119 | 22 | 0 | 14 | 1 | 2 | 2 | 3 | 0 |
| 133 | 9 | 0 | 9 | 0 | 0 | 0 | 0 | 0 |

Read across in order. Reject nonpositive or missing gaps, ties and
other clicks within 2 ms on the tag, including exactly coincident
marks. Exclude wearer rows matching another same-day wearer at equal
count within 2 ms on every interval, even outside the offset window.
Other exclusions include overlapping P and Q or Q still active at S,
and unclear history or outcome. The weaker check keeps usable B rows
without requiring the directed return link.

## Where the prediction broke

| Sample | n | Cycle | Reset | Onset | Own ending |
| --- | ---: | ---: | ---: | ---: | ---: |
| Strict 091, April 1 2015 | 15 | .701 | 2.216 | 1.993 | .696 |
| B on 091a | 8 | .270 | 2.225 | 1.986 | .266 |
| B on 091b | 7 | 1.194 | 2.207 | 2.002 | 1.188 |
| First recording pair alone | 7 | 1.289 | 2.456 | 2.267 | 1.276 |
| Second pair alone | 8 | .187 | 2.007 | 1.754 | .189 |
| Without reused linked calls | 4 | .246 | 2.070 | 1.836 | .245 |
| Weaker 091 | 16 | .660 | 2.114 | 1.886 | .656 |
| Weaker 119 | 3 | 1.763 | 3.089 | 2.339 | 2.090 |
| Weaker equal dates | 19 | 1.212 | 2.602 | 2.113 | 1.373 |
| Weaker latest cue per target, equal dates | 18 | .927 | 3.163 | 2.645 | 1.174 |

For A row 2707 (2777 on B's tag), B row 2778 started .214 s after
the ending. Cycle predicted .161 s, reset 3.730 s. Conversely for
2780 (2710 on B's tag), B row 2711 started after 4.054 s. Reset
predicted 3.779 s and beat cycle at 3.127 s. For cue 2705 both
missed by over seven seconds. CSV header counts as row one.

All 15 strict targets differ. Dropping the only date leaves no score.
For the weaker sample, deleting one date leaves a reset penalty of
1.326 to 1.454 s versus cycle. The [additional checks](../../experiments/restart-wait-check.md)
split directions and recording pairs and retained cues 2774, 2709,
2723 and 2798 without sharing linked rows. Reset won once there.
Two fragments on one date cannot support an encounter-level interval.
A separate decimal calculation from source rows verified both credits
where required, the previous two starts and all four errors for the
19 cases. It used the same case list.

The planned 0.10 s saving against every rival and three date wins
were absent. The minimum three dates with five cases each also failed.
Repeat on continuous recordings with independently localized callers,
at least five eligible sequences per date on three new dates, retaining
both clocks and checking direct arrivals. Matching by prior activity
would help distinguish regular alternation from a delayed response.
