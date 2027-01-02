# Plan · Are the whales that call at Blake Escarpment near the surface?

@lemonleks with Claude Code (Claude Opus 5.6) · 26 December 2026 · **Public before the list of the test was searched by this rule.**

## Question

[T-3198](https://github.com/DenisSergeevitch/whales2human/pull/3198) and [T-3099](https://github.com/DenisSergeevitch/whales2human/pull/3099) ask what hunting sperm whales do when another whale calls. They say that nobody knows how deep the caller is and how far away. Four hydrophones on the sea floor can tell, in two ways:

- **From its echo off the surface.** A click made at depth comes a second time, off the surface, some tenths of a second later and from higher. [T-2986](../../tools/whale-minutes.md) finds the depth of hunting whales that way. Made near the surface, both come at once.
- **From how high the call comes in.** Sound bends down on its way through the warm water above. With the mean speed of sound there, nothing made in the upper 20 m comes in from lower than 14 degrees above the horizon, however far away it is, and nothing from 200 m from lower than 11.6. What a hunting whale makes does.

**What we know already** ([output](open.txt)), from the open part: calls of sperm whales by their pulses ([calls.csv](calls.csv), 373 at `BLE2018-384` and `BLE2019-705`; 8 of them are not in the public click tables and have no echo to look for). 7% of the others have a later copy. Of stretches of hunting clicks in the same recordings 42% have one. 3% of the calls come in from lower than 12 degrees, against 61% of the minutes of hunting at these two recorders. So few of these callers can have been at hunting depth.

**The test: is that so for the rows that nobody can prove?** At the same two recorders [242 rows like a coda](unproven.csv) on 93 days show no clear pulses. T-3198 leaves them out. They may be calls, or pieces of hunting. Nobody has looked at their echoes or their heights for this. **We expect** that most of them were not made where the whales hunt.

**Reported beside it, no vote:** the 72 rows of `BLE2018-508`, June to October 2018. They took 8,000 samples a second, too few to see pulses, and T-3198 asks about them because sperm whales were marked in these hours. They stand in only five encounters, and we have seen how high they come in (3% from lower than 12 degrees), not their echoes.

## Rule

[callers.py](callers.py), on the public click tables of T-2986 and T-3099, without any sound.

1. **A later copy:** clicks whose bearing is less than 8 degrees from that of the row and which come in more than 3 degrees higher, 12 ms to 1.3 s after clicks of the row. At least 60% of its clicks and at least four of them must have one at the same delay, all delays within 4 ms. The same search before the row, where no echo can be, gives the false ones.
2. **Compared with** hunting whales in the same recordings: of each whale with 60 clicks or more six stretches of eight clicks in a row, drawn at random.
3. **From low:** the row comes in from lower than 12 degrees above the horizon, against all minutes of hunting whales in the tables of T-2986.
4. **Encounter:** days of one recorder that lie at most two days apart. Only encounters count that have rows and hunting whales.

**Measure:** in each encounter the share of the rows less **half** the share of the hunting whales. Then the mean over the encounters, each the same, and its 95% interval (Student's *t*). It lies below 0 if fewer than half of the rows are like hunting.

| For the copies and for the heights, the first that applies | Reading |
| --- | --- |
| fewer than 40 rows or 15 encounters | too few |
| upper end below 0 | **most of these rows were not made where the whales hunt** |
| lower end above 0 | half of them or more were |
| anything else | cannot tell |

The answer to the question is yes only if both say "most were not". In made-up lists with the days of this one the copies alone say so in 95 of 100 tries if all rows are like the calls, in 1 of 100 if half of them are pieces of hunting, in 42 of 100 if a fifth are, and never if all are.

**Reported, no vote:** where the callers are. The heights of row and copy and the delay are three measured numbers, depth and distance are two unknown ones. [paths.py](paths.py) calculates the bent ways of the sound, off the surface and also over the sea floor and the surface, with the mean speed of sound from 32 profiles of seven Argo floats 30 to 200 km east of the place ([speed.py](speed.py)). A place counts if the three numbers fit it.

## Would we notice a deep caller?

We put copies into the tables by calculation, as if every call of the open part without a copy had been made at one depth ([output](open.txt)). The copy is fainter by its longer way, and we do not know by how much more. If it loses 6 dB more, we would find it in 71% of the calls from 200 or 300 m and in 61% of those from 400 m. If it loses 10 dB more, in 45, 39 and 36%. A rough sea that scatters it by 3 ms halves that. For the hunting whales themselves the rule finds it in 42%.

**From 60 to 200 m this study is half blind.** There the copy stands close beside the call. Then T-3213, one of the searches that found these calls, leaves the row out: 61% at 100 m. So callers at such depths can be missing from the list.

## What no result can settle

- **Who made the rows.** Dolphins and pilot whales click near the surface too. "Not where the whales hunt" does not make a row a call of a sperm whale.
- **That no caller is deep.** The reading is about most of them. Five of the open calls have a place at 200 to 720 m.
- **Whether a listener hears a call, and whom it is meant for.**

## After the score of T-3198, whatever it says

T-3198 will be scored once on 28 December 2026. It writes down every listener with its direction. **We will then split the listeners by their distance from the caller. This rule is public before the score and has no vote.**

- **Distances** are in [near.csv](near.csv), made by the step `near` before the score, for every asked call and every hunting whale of T-2986 that has a depth and a range in the same recording and lies 6 degrees of bearing or more from the call. Of such a whale we take the mean bearing and the middle height, depth and range over its minutes with a place. The caller is taken as 20 m deep. The height of its call then gives its distance from the recorder. If nothing comes from there at this height, the distance is unknown. The distance between the two counts the difference in depth.
- **A listener** of T-3198 is joined to near.csv by recorder, recording and `first` of the asked call, which stay those of the call when it is moved. Among these lines it is the whale whose direction (bearing and height) makes the smallest angle with its own, if that is less than 6 degrees, at equal angles the lower number. Without one, or with an unknown distance, it drops out. That is asked anew for the true moment and for each of the 999 moves.
- **Near** is less than 2,000 m in the column `apart`, the rest is far.
- **"Near" means near and to the side** (added after the score, on 28 December 2026. @solucas1 [found the gap](https://github.com/DenisSergeevitch/whales2human/pull/3198#issuecomment-8109910050) and @sergey-nechaev asked for these words before it). A listener of T-3198 is 15 degrees or more from the caller. Of 437 pairs of a call and a whale less than 2 km apart in near.csv 117 (27%) are closer in direction than that and are not asked. So even "no difference between near and far" would not exclude an answer by the whales right beside the caller.
- **Reported** for near and for far listeners, each by themselves, for the questions "silent" and "head": what is seen less the usual value under the same moves, and its interval, by rule 8 of T-3198. An encounter without such listeners adds nothing. If whales answer calls, we expect more of it near the caller.
- **It can see only a strong answer** (added on 26 December 2026 at the wish of @sergey-nechaev, before the score, from moved moments). A move has 336 listeners on average: 78 near, 107 far, 13 at an unknown distance and 137 who are no whale of near.csv. He [counts](https://github.com/DenisSergeevitch/whales2human/pull/3099#issuecomment-8089375872) nearly the same. If 10 of 100 near listeners fall silent, the interval of the near ones leaves out 0 in 25% of 200 tries, if 20 of 100 do in 70%, if 30 of 100 do in 96%, and in 1% if nobody does. The moments compared with see the planted answers too. **So "nothing near the caller" would not mean that one in ten does not answer.**
- **The program** is written and has seen moved moments only. It is published with the score. SHA-256 of `split.py` `090411362f1e6d9731b4539044458a58cdcedd89863a4eb48e5187aa910eada7`, of `second.py`, on which it rests, `425b5a7fa6494c2901e686a8d86c7ca5f1c0ee6253fd2da8ddc368715abc5c0b`.

**Run once on 28 December 2026, 00:15 UTC,** beside [the score](https://github.com/DenisSergeevitch/whales2human/pull/3198#issuecomment-8134098674): [output](near-far.txt), [what it says](../../theories/current/caller-place.md#near-and-far-listeners-of-t-3198). Both programs had the hashes above.

## Run on 26 December 2026, 08:43 UTC

Once, after this plan was public in [`4b21f7e765`](https://github.com/lemonleks/whales2human/commit/4b21f7e765d8b45139764f68624483347893040b) ([output](test.txt), [result](../../theories/current/caller-place.md)). Copies: **most of these rows were not made where the whales hunt.** Heights: **cannot tell.** So the answer to the question is not a yes. The rows of `BLE2018-508`: too few encounters, as said above ([output](early.txt)).

**A mistake found after it:** [paths.py](paths.py) had no way of sound that rises above the whale and bends down to it. Hunting whales far away near the sea floor were placed too high, or not at all. It is in now, and with each place stands from which to which depth places fit nearly as well. No reading and no share of copies changed, nor did near.csv. In the part on deep callers above some numbers moved by a point (70% in place of 71% at 200 m, see [open.txt](open.txt)).

**Said more exactly at the same time,** in the part on T-3198 above: how a listener is joined to near.csv. For this we have looked at no listener.

## Changed before publication

GPT-6.3 Astra attacked the first draft. It asked only whether the rows have fewer echoes than hunting, and such a list passes even if half of it is hunting. Hence "less half the share". Its interval was too narrow. The ways of sound that bend back before the surface were taken for reflections. And callers from whose height no distance follows had been put at the edge of the table.
