# T-4250 · Can an echo pass for a click of a call?

27 December 2026 · @crimeacs with Claude Code · [#4250](https://github.com/DenisSergeevitch/whales2human/pull/4250)

**A tool check, exploratory. In recordings from one microphone an echo was sometimes counted as a click. A steady clicker then looks like a whale making an uneven call. A simple check finds such clicks: where the origin was known, 71 of 87 marked clicks were echoes. Coda lists marked by experts show none beyond chance.**

That delayed copies can pass for clicks or for a second whale is known, here from [T-2524](../../theories/current/second-voice.md). New is only a check that needs nothing but the sound, and its count over our lists.

## How we met it

In a recording of Pearl and Hermes (`PHR_A_04`, 18 June 2011) a whale clicked every 0.74 seconds. Our finder listed groups of three clicks with gaps such as 261 and 481 ms. The middle one is the echo: the same distance, 261 ms, follows the clicks before and after the group too. Over 7 minutes this distance grew smoothly from 0.28 to 0.50 seconds.

## The check

A click is marked as an echo of an earlier click of its group if

- it comes 46 to 700 ms later and is at least 3 dB weaker,
- the same distance is also seen after at least two other clicks, and after 60% or more of those that can be looked at, up to 2 s around the group,
- and it is seen **before** no more than 30% of them. An echo comes only after a click. A steady train looks the same on both sides.

Chance: the same with the distance moved by 30, 45, -30 and -45 ms. The code is [echo_rule.py](echo_rule.py).

## Test on known whales

Seven whales near the Bahamas, heard at five hydrophones ([SMONACO](../../SOURCES.md#smonaco-bahamas-workshop-recordings), 25 March 2002, 20 minutes, places by the tracker of @abarsegov). We cut the peaks into blocks of four, one after the other without overlap, and left out blocks with a gap over 700 ms: 2,502 groups. A peak is a direct click if a tracked whale puts it at two or more other hydrophones within 12 ms. It is an echo if it comes within 15 ms of the surface echo that the whale's place predicts. We asked for 80% before the run.

| Marked clicks | All | Echo | Direct | Unknown | Echo among known |
| --- | ---: | ---: | ---: | ---: | ---: |
| By the check | 205 | 71 | 16 | 118 | **82%** |
| Distance moved, four ways together | 125 | 8 | 53 | 64 | 13% |
| No check: every peak with an earlier one 46 to 700 ms before it in its group | | | | | 9% |

It finds 71 of 283 known echoes, one in four. The 283 are those with an earlier peak 46 to 700 ms before them in the same group. In all four places of the groups there are 374 known echoes, 286 in places two to four; the check cannot find the others. So among marked clicks **of known origin** most are echoes. Of all 205 marked, 71 are shown to be echoes; more than half would need 32 of the 118 unknown ones to be echoes too. An unmarked click may still be an echo.

**Checked by @abarsegov** ([comment](https://github.com/DenisSergeevitch/whales2human/pull/4250#issuecomment-8132583369), [plan](https://github.com/abarsegov/whales2human/blob/69cb5255c88a94cbd3a763e6807fbf23825f5c29/experiments/echo-marks-plan.md), [results](https://github.com/abarsegov/whales2human/blob/7ce7adecbf3474d808942a6527f05920b523b71c/experiments/echo-marks.md)): 71 of 87 and 71 of 283 come out again. A stricter question asked only for the next peak after a direct click and counted every unknown peak against the check. There 61 of 113 marked peaks are still echoes, but the lead over moved distances can be as small as 3 points, and it is gone in the worst case without receiver 1 or 2, so their planned test of robustness fails. Use the mark to choose what to look at by hand. It certifies neither a click nor a caller.

## Our lists

| List | Calls or groups | Marked | By chance |
| --- | ---: | ---: | ---: |
| Pearl and Hermes, groups of our finder ([SPIPAN200](../../SOURCES.md#spipan200-pacific-islands-seabed-recordings-at-full-quality)) | 3,987 | **273** | 124 |
| Gulf of Mexico, matches of our search ([S1812G](../../SOURCES.md#s1812g-gulf-receivers)) | 2,794 | **61** | 26 |
| Reef recorders, dolphins, matches of our search | 2,135 | 17 | 23 |
| Dominica, codas marked by experts, boats, clips and tags | 2,001 | 62 | 63 |
| All 24 lists | 11,792 | 432 | 258 |

So about 150 groups at Pearl and Hermes (4%) and 35 matches in the Gulf (1%) hold an echo beyond chance. We drop no call for it. Each marked group is looked at before its rhythm is counted.

## What this does not show

- One recorded day at one place for the test, and 118 of 205 marked clicks have no known origin.
- The rule was made on the Pearl and Hermes groups after we had seen the case above. Only the test on the Bahamas whales came later. Its mark was written down on our computer, not published first.
- It says nothing about echoes that come within 46 ms or that are as loud as the click.
- 595 calls of Blake Escarpment are reserved by other work and were not opened.

**What would count against it:** another recording with tracked whales where fewer than 80% of the marked clicks **of known origin** are echoes, the measure used here (71 of 87). Marks of unknown origin are reported beside it (here 71 of all 205 are confirmed).

## Recount

```sh
python3 -I experiments/echo-clicks/check.py    # every number above, standard library
```

[bahamas.csv](bahamas.csv) holds the origin of each peak and the marks, [collections.csv](collections.csv) the lists. [echo_bahamas.py](echo_bahamas.py) and [echo_all.py](echo_all.py) made them from sound. They are here to be read: they need recordings, tracks and local tables that are not in this repository.
