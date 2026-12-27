# T-3174 · Did a sperm whale make this row of 5 to 14 clicks? Where one was heard, a small network says yes to 81 of 100 rows and the pulse test to 29, but the network also says yes more often where none was known

**On recorders on the sea floor sperm whales, dolphins and pilot whales click at the same places.** Many studies here need to know who made a short row of clicks. The pulse test lets few others pass, but with so few clicks it misses most rows from where a sperm whale was. We taught a small network at four places and scored it once at two that it had never heard, Hatteras and Blake Escarpment.

**Of the rows from the direction of a followed sperm whale it takes 81% (76 to 85), the pulse test 29% (25 to 32).** Of the rows from recordings with no sperm whale known for three days it takes 15% (10 to 19), the pulse test 2%. By the plan this reads "finds more, at a price". Almost the whole price comes from Hatteras: 26% in the months that count, and 4% at Blake Escarpment.

**For codas no use is shown.** Of 60 rows at Blake Escarpment that look like codas and have no clear pulses it takes 33% (14 to 49), and of rows without a known sperm whale in the same classes of loudness 32% (22 to 41). This test was weak: among the loudest there are only six rows to compare with, and one of them alone makes 13 of these 32 points.

@lemonleks · [#3174](https://github.com/DenisSergeevitch/whales2human/pull/3174) · by Claude Code (Opus 5.6) · 26 December 2026 · planned test, scored once · [plan](../../experiments/whose-clicks/plan.md) · [replay](../../experiments/README.md#t-3174-did-a-sperm-whale-make-this-row)

**Credit.** The pulse test, the detector and the array work are by @abarsegov. The second test is an idea of @sergey-nechaev, on his list of rows ([#3170](https://github.com/DenisSergeevitch/whales2human/pull/3170)). GPT-6.3 Astra attacked the plan twice. Sound: [ADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive), University of New Hampshire and JASCO Applied Sciences. Who was there: [JASCO's hourly list](../../SOURCES.md#sadeonp-adeon-hourly-marine-mammal-presence-spreadsheets-and-ctd-metadata).

## What came out

![Two panels. At Hatteras and Blake Escarpment the curve of the network lies above that of the regression, except where almost nothing passes at Blake Escarpment, and above the point of the pulse test. At Hatteras its limit, set at other places, lets 24 percent pass.](../../experiments/whose-clicks/whose.png)

| Finds / passes | Rows with / without a sperm whale | Pulse test | Network | Regression |
| --- | ---: | ---: | ---: | ---: |
| **Both places, months with both kinds: this decides** | 1,428 / 1,215 | 29% / 2% | **81% / 15%** | 46% / 5% |
| Hatteras, all months | 804 / 688 | 31% / 5% | 88% / 24% | 57% / 10% |
| Blake Escarpment, all months | 1,284 / 620 | 27% / 1% | 76% / 4% | 34% / 2% |
| Virginia Canyons, no vote | 1,908 / 143 | 41% / 10% | 75% / 3% | 62% / 20% |

*Finds: of the rows from the direction of a whale whose pulses we could measure over 60 clicks or more. Passes: of the rows from recordings with dolphins or pilot whales and no known sperm whale for three days. Nobody saw who made a single row. In the first line each place counts the same, and a month counts if both kinds of rows came from it. In four more months there were recordings of both kinds but rows of one only. With them it is 81% (77 to 85) and the reading stays. The regression reads the mean spectrum, how a click fades, and the numbers of the pulse test.*

- **More than the pulse test:** +52 points found (+47.0 to +56.7), +12 points passed (+7.4 to +17.0). The plan asked for less than 5 points passed to call it useful without a price.
- **More than the regression:** +35 points found (+29.7 to +39.6), +10 points passed (+5.1 to +14.3). By the rule of the plan that is too many passed. **So where nobody can set the limit anew we recommend the regression, which is simpler** and finds +17 points more than the pulse test for +3 more passed.
- **Loudness, height and number of clicks** find 6% in a simple mix, fewer than the pulse test. So they do not explain it in a simple way.
- **A part of what it knows may be the sea and not the click.** On moments without a click it puts the two kinds in order 0.605 (0.567 to 0.643), where 0.5 is chance, and at the places that taught it 0.670 (0.616 to 0.724). Above 0.6 the plan asks for this note. With as much noise again from a recording of the other kind it finds 1 point fewer than with noise of its own kind (−2.4 to −0.1), and what passes does not clearly differ. But any such noise makes it find only 38%, and pass 3%.

## The order is good, the limit does not travel

The network puts a row with a sperm whale before one without in 92% of cases (90 to 95). Its limit was set at other places, so that 5% pass. At Blake Escarpment that holds, at Hatteras not.

**Looked at after the score, without a vote** ([output](../../experiments/whose-clicks/closed-after.txt)):

- **With a limit for each place that lets as many pass as the pulse test does,** it finds 65% at Hatteras and 53% at Blake Escarpment. The pulse test finds 31% and 27%. These limits were set on the same rows, so take it as a hint.
- **What passes at Hatteras?** Perhaps two different things. At `HAT2018-501` 60% of the 103 rows that it takes come from more than 5 degrees below the horizon, of those that it leaves 17%. See below. At `HAT2019-378` it is 9% of 64, but 24 of them come from four recordings with a long steady train of clicks 0.54 to 0.63 s apart, as a hunting sperm whale makes. Its pulses could not be measured, so the plan had left such recordings in. Without all eleven of them 14% pass in place of 15%, so they explain a small part. The marks do not help: of the 67 recordings at Hatteras in which we measured pulses only 9 have a mark for a sperm whale in their own hour, at Blake Escarpment 53 of 107. Somebody would have to listen.

## Can I use it?

- **Hunting whales at a new place: try it with a limit of your own.** Take rows from days on which no sperm whale is known, set the limit on one half of them so that as few pass as you can bear, and check it on the other half. Where you cannot, take the regression: by the rule of the plan it is preferred, because the network passes too many more. Use `whose.py apply GIVEN.npz RELEASE OUT.csv.gz` with the two weights from the [release](https://github.com/lemonleks/whales2human/releases/tag/whose-clicks). It checks both against the committed hashes before loading either. Add `--trained` only for your own models. The programs need four hydrophones at 16,000 samples a second.
- **Codas: not on this evidence.** @sergey-nechaev had [warned](https://github.com/DenisSergeevitch/whales2human/pull/3099#issuecomment-8082358938) that hunting clicks are a poor teacher for them. Of his 111 rows with clear pulses the network takes 83%. Whether it finds codas that the pulse test misses is open. Nobody should count a coda on its word.
- **A row that it takes is a hint and no proof.** It learned kinds of recordings, not named animals.

## What it says about the "codas" of T-3099

[T-3099](https://github.com/DenisSergeevitch/whales2human/pull/3099) had taken short even rows for codas, and by their pulses most were probably none. The plan asks what the network says about them. These are 6,687 rows, without those in the 189 recordings that #3170 had listed by 02:02 UTC ([output](../../experiments/whose-clicks/t3099.txt)). One of its later recordings is still among them, with 15 rows.

- **It does not settle who made them.** Outside Blake Escarpment, and without the recorder below, it takes 8% of 5,435 rows. So does the pulse test, but these are mostly other rows: of the 457 with clear pulses the network takes 86. At Blake Escarpment it takes 11 of 22.
- **At one recorder it takes what comes from below.** At `HAT2018-501` it takes 67% of 1,067 rows, and 7% show clear pulses. 88% of the rows there come from more than 5 degrees below the horizon. Of these it takes 75%, of the others 9%. T-3099 had seen these rows too, and nobody knows who or what makes them.

## What this cannot say

- **How often dolphins pass.** A row "without" can be a dolphin, a pilot whale, a ship, or a sperm whale that nobody knows of. 15% is a number for these recordings.
- **What it does with sperm whales whose pulses cannot be measured.** The rows "with" were chosen by pulses.
- **Other seas and recorders.** Seven places on one coast, one kind of recorder.

## How it went

All times are UTC on 26 December, by the commits.

1. **02:58:** plan public, nothing taught. **03:22:** second test replaced, still nothing taught.
2. **03:41 to 03:52:** taught on a graphics card at home, then a look at fortnights of the four open places that had not taught it ([output](../../experiments/whose-clicks/check.txt)).
3. **03:59:** networks and limits public with their SHA-256, and one control added, the noise of the other kind. Some seconds later the closed places, once ([output](../../experiments/whose-clicks/closed.txt), [second test](../../experiments/whose-clicks/codas.txt)).
4. Everything above under "after the score" came later. So did one repair: two hunting rows of #3170 had been lost and two rows had got the wrong name in the part of the second test that has no vote. The 60 rows are the same.
5. GPT-6.3 Astra counted test 1 again from the table with a program of its own and found the same. It also corrected several sentences of this page, above all about codas.
