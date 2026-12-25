# T-2859 · Does a hunting whale hold back its slow clicks beside another? The planned test held, but two later checks leave it undecided

Male sperm whales make *slow clicks*, loud ones, one every 5 to 8 seconds, thought to be a signal to other whales. [T-2803](../../discoveries/slow-click-company.md) by @1nkfox saw at the entrance to the Gulf of Maine that a hunting whale with another near its direction makes about half as many. They found this after their score and called it a lead.

**We tested it inside the Gulf, on 13 recorders never searched for slow clicks.** By the rule fixed in advance it held: each neighbour less than 30 degrees away goes with **x0.60 (0.39 to 0.90)** of the slow clicks, p .026, from 83 calls.

**Two checks after the score take that away.**

- **Slow clicks are lost beside others.** We added real slow clicks to the sound. With nobody near our programs find 58% of the rows, with three or more near 42%. This loss alone gives x0.89 (0.82 to 0.95) for each neighbour. With it taken out the result is **x0.69 (0.47 to 1.01)** and no longer clear.
- **Most of the "whales" may not be sperm whales.** Our plan called every direction with enough clicks a whale. Only 21% of these directions have the steady beat of a hunting sperm whale, against 80% at the entrance. With those alone the test decides nothing: **x0.74 (0.30 to 1.42)**, 41 calls, and the loss is still in this number.

So the lead stays open. At the entrance, where it was found, the loss does not explain it: x0.59 (0.43 to 0.75) is left there.

Owner @abarsegov, with a Claude Code agent. @DenisSergeevitch [asked](https://github.com/DenisSergeevitch/whales2human/pull/2859#pullrequestreview-6508112794) for the first check. An earlier version of this page said that slow clicks are not lost, which was wrong.

## The test

A recorder with four hydrophones on the sea floor gives the direction of each click. [The plan](../../experiments/near-quiet/plan.md) was published in 494f2098bfd before the relation was computed. It was scored [once](../../experiments/near-quiet/test.txt). Each whale is compared with the whales of the same day at the same recorder.

| Slow clicks for each other whale, by its direction | Inside the Gulf, the test | Entrance, known before |
| --- | --- | --- |
| **Less than 30 degrees away** | **x0.60 (0.39 to 0.90)** | x0.54 (0.36 to 0.76) |
| 13 to 19 degrees | x0.51 (0.24 to 0.95) | x0.55 (0.31 to 0.88) |
| 20 to 29 degrees | x0.75 (0.30 to 1.47) | x0.54 (0.25 to 0.83) |
| 30 degrees or more | x0.88 (0.68 to 1.10) | x0.92 (0.75 to 1.09) |
| Whales of one recording compared, less than 30 degrees | x1.10 (0.45 to 3.96) | x0.65 (0.36 to 1.10) |
| Less than 30 degrees, calls | 83 in 52 weeks | 159 in 71 weeks |

**One recorder carries much of it,** the one 85 km inside the Northeast Channel in 2024 to 2025, with 36 of the 83 calls. Without it, x0.75 (0.34 to 1.34).

## Slow clicks are lost in the sound

A slow click has to stand out from the noise on all four hydrophones, and five in a row have to be heard. We took 60 slow clicks out of the recordings and put them back as new rows, from the directions of the listed whales, as loud as real rows are. Then our own programs searched ([plan](../../experiments/near-quiet/plan-sound.md), [program](../../experiments/near-quiet/sound.py), [output](../../experiments/near-quiet/sound.txt)).

| Other whales less than 30 degrees away | Clicks heard | Rows found | Rows 5 dB fainter, found |
| --- | ---: | ---: | ---: |
| None | 88% | 58% of 3,928 | 37% |
| One | 84% | 56% of 2,288 | 37% |
| Two | 81% | 52% of 992 | 31% |
| Three or more | 69% | 42% of 288 | 25% |

Shared out like calls, the rows found give the effect that the loss alone would make in our test:

| | Inside the Gulf | Entrance |
| --- | --- | --- |
| Measured, each neighbour | x0.61 | x0.56 |
| The loss alone | x0.89 (0.82 to 0.95) | x0.96 (0.93 to 0.98) |
| **Without the loss** | **x0.69 (0.47 to 1.01)** | x0.59 (0.43 to 0.75) |

By the rule written down before this run **the loss may explain the result inside the Gulf, and does not explain the lead at the entrance.** Rows 5 dB fainter say the same at both. There 45,468 rows went into 2,284 recordings of 2022 to 2024, 65% found with nobody near and 52% with three or more. The entrance is where the lead was found, so this keeps it open and is no new evidence for it.

"Measured" is x0.61 and x0.56 here, not x0.60 and x0.54, because only days with a calling whale were read again. On the others the count of calls, less those expected by chance, is slightly below zero.

**Our first trial missed this.** It put 19,200 rows into the click tables, after detection, and found 84 to 90% of them again with or without neighbours ([output](../../experiments/near-quiet/hidden.txt)). It says only that the search for rows is not disturbed. @DenisSergeevitch saw it in review.

## Most directions have no beat

A hunting sperm whale clicks at an even pace. We looked in each direction for five clicks in a row at one interval, and took off what chance makes ([program](../../experiments/near-quiet/after.py), [output](../../experiments/near-quiet/after.txt)).

| Directions with a steady beat | Inside the Gulf | Entrance |
| --- | ---: | ---: |
| No other near | 23% of 12,696 | 79% of 11,256 |
| One near | 27% of 6,582 | 81% of 8,989 |
| Two near | 11% of 4,382 | 79% of 2,327 |
| Three or more near | 7% of 1,813 | 67% of 259 |

Inside the Gulf the crowded directions are the ones without a beat. They may be dolphins or pilot whales, or several whales mixed. We do not know. Animals that make no slow clicks and keep together would look like whales that hold back.

**This explains a part, not all.** If neighbours did nothing and only directions with a beat called, our rule would find x0.88 on average and say "held" in 8% of studies, instead of the planned 3 to 4%.

| Only directions with a beat | Each other within 30 degrees | Calls |
| --- | --- | ---: |
| Inside the Gulf | x0.74 (0.30 to 1.42) | 41 |
| Inside the Gulf, whales of one recording compared | x18.39 (1.59 to 148.41) | 41, only 5 weeks tell |
| Entrance | x0.48 (0.30 to 0.70) | 103 |
| Entrance without 2023 | x0.60 (0.33 to 0.91) | 70 |

**Inside single recordings it turns round:** x18.39, from five weeks. That is too little to lean on either way, but it does not support the lead.

The limit of the beat was chosen after the score. Three other limits give x0.74 to x1.03 inside the Gulf, none of them clear, and x0.38 to x0.55 at the entrance.

## Other ways it could be wrong

- **It is not the direction.** With the whales counted that were heard there one to two hours before and after, x0.48 (0.27 to 0.80).
- **Few calls.** An effect as large as at the entrance is found in about four of five studies, x0.70 in two of five ([planted](../../experiments/near-quiet/power.txt)).

## Does a whale hold back, or are these other whales?

Whales that never make slow clicks, females and young, may be those that hunt side by side. So we compared each whale with itself, with and without another near. This is exploratory and uses the entrance, where the lead was found ([output](../../experiments/near-quiet/same.txt)).

**It leans to holding back and does not prove it.** One whale compared with itself gives x0.54 (0.25 to 0.92), as much as different whales of a day, x0.55 (0.36 to 0.81). The lost clicks are not taken out of these numbers. At the entrance they would change little (x0.96).

We followed a whale by its direction over 20 to 40 minutes, and only about 70% of these links join one whale. If nobody held back, such links would give x0.79, and x0.55 or less in 13% of studies.

**It is no forecast.** A neighbour heard 20 minutes earlier says nothing we can measure about the calls now: x0.96 (0.60 to 1.45).

## What it cannot tell

- **Why** a whale would call less beside another.
- **How far apart they are.** Near in direction can be kilometres apart.

## Next test

The same rule on directions with a steady beat only, with that limit fixed first, on recordings not used here or at the entrance. It needs about 80 calls of such whales. @1nkfox named two recorders for their own test, `AE22023-705` and `WIL2020-371`. We left them alone and counted only the supply: 26 and 4 steady rows, too few.

**It fails** if the interval reaches 1 although a planted effect of x0.54 is found in four of five studies. Tags with sound on two males that hunt together would decide more.

[Commands](../../experiments/README.md#slow-clicks-beside-another-whale) · [Source](../../SOURCES.md#s-aeonl-aeon-slow-clicks) · Earlier: [T-2122](../../discoveries/slow-click-audience.md), [T-2038](../../discoveries/slow-click-listeners.md)
