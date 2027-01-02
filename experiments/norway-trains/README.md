# T-5512 · Which results change if the Norwegian click trains are read as their authors read them?

@sergey-nechaev with Claude Code (Claude Opus 5.6) · 1 and 2 January 2027 · [#5512](https://github.com/DenisSergeevitch/whales2human/pull/5512) · [Plan with dated notes](plan.md) · exploratory audit, no result about whales

**Nine published verdicts change when [S299R](../../SOURCES.md#s299r-regular-search-trains) is read the way its authors read it. No page of discoveries rests on this table.** In four of the nine it matters *which* trains are left out. If every fragment stays and as many trains that the authors count go by lot, the new word comes out in none of 20 copies for T-2963, T-2980 and T-4069, and in one for T-4786. We added this check after the results. The pages of T-2963 and T-2980 have shown since 25 December that their results hang on these trains. In the other five the new word also comes out by lot. In T-2982 and T-2981 it does in 9 and 11 of 20 copies in which two other whales have no mark, and in T-4076, T-3121 and T-360 in 11, 11 and 6 of 20 that keep every fragment. That does not show that the two whales or the fragments play no part there.

**What follows a buzz is different.** Nearly half of the regular trains straight after a buzz are fragments that the authors leave out. Without them 19 studies hold a sentence that would read differently. In four of these the change is larger than in any control of either kind: when regular clicks come back (T-956), how the whale's effort changes (T-3121, T-2926) and what the unknown outcomes allow (T-95).

**The main effect of three failed studies came from the fragments.** In T-4139, T-4723 and T-4859 its interval leaves out zero. Without the fragments it takes in zero, and in no control of either kind does the effect get as small. In T-4178 it is the other way round: the fragments hide part of the effect. All four verdicts stay. Decide what a fragment means before you ask how a train begins or what comes next.

The table lists 9,391 click trains of 15 tagged whales off Norway. Four things in it are easy to misread:

1. **`Focal` does not say whose clicks a train holds.** It is `FALSE` for two whales, `sw17_182a` and `sw17_186a`, in all their 1,600 rows, and nowhere else. They were the second whales of their pairs. The ship worked on their partners. [29 studies](#who-uses-focal) keep only the rows with `TRUE` and so lose two whales. Seven more take `FALSE` for a limit on whose clicks these are, which it is not.
2. **One regular train in five is none that the authors would count.** They keep those with more than 5 clicks and at most 5 a second. That leaves out 1,478 of 7,466, and 899 of these stand straight after a buzz.
3. **`BP` does not mean "before any sonar".** 3,018 of the 8,087 rows with this type come after the first sonar of their tag. Most later studies cut each tag there.
4. **37 rows repeat the tag, the start and the label of an earlier row.**

[The plan](plan.md#what-is-misread) gives the sources for each. [copies.py](copies.py) writes a copy of the table for each of the four, one in which the doubtful trains are left out and not only marked, and one with all four together. 278 published commands read the table and run here, and we ran them on all six.

## The words that change

A word is what the study's own rule says, fixed before its score. `trains` calls the doubtful trains `weak`, `gone` leaves them out, `whales` sets `Focal` to `TRUE` everywhere, and `all` takes `whales`, `trains`, `before` and `single` together. The last two columns count the controls, of 20 each, in which the same word comes out. **By lot:** two other whales have no mark, or as many regular trains of each tag are left out, drawn from all of them. So part of the fragments goes there too. **By lot, fragments kept:** as many trains that the authors count. We planned the first kind and added the second after the results ([what each can show](#what-a-control-can-show)).

| Study | Published | Copy | Word there | What decides | By lot | By lot, fragments kept |
| --- | --- | --- | --- | --- | --- | --- |
| [T-2963](../../theories/current/s299r-rc-source-level-vs-pace.md) · Click level and pace | `INCONCLUSIVE` | `trains`, `gone` | **`LEVEL_PACE_COUPLED`** | Below 200 m p .080 → .012, limit .025 | 1 and 1 | 0 and 0 |
| | | `all` | **`LEVEL_PACE_COUPLED`** | the same p → .006 | 4 | 3 |
| [T-2980](../../theories/current/s299r-rc-odba-vs-click-level.md) · Movement and click level | `LOCOMOTOR_COUPLED_LEVEL` | `trains`, `gone` | **`NOT_SUPPORTED`** | −4.42 dB, p .022 → −1.38 dB, p .30 | 0 and 0 | 0 and 0 |
| | | `whales` | `INCONCLUSIVE` | −3.68 dB, p .047, limit .025 | 1, and `NOT_SUPPORTED` in 18 | |
| | | `all` | **`NOT_SUPPORTED`** | −0.69 dB, p .61 | 16 | 15 |
| [T-2982](../../theories/current/s299r-rc-dur-vs-nonbuzz-pause.md) · Length of a train and the pause after it | `INCONCLUSIVE` | `whales` | `RC_DUR_COUPLED_PAUSE` | Slope .0799 → .0803, limit .08 | 9 | |
| [T-2981](../../theories/failed/s299r-post-buzz-pause-vs-buzz-dur.md) · Length of a buzz and the pause after it | `NOT_SUPPORTED` | `whales`, `all` | `INCONCLUSIVE` | Slope −.02, p .92 → −.34, p .016 | 11 and 1 | `all` 3 |
| [T-4786](../../theories/failed/s299r-focal-rc-pitch-first-vs-depth-first.md) · Opening pitch and depth | `NOT_SUPPORTED` | `whales`, `trains`, `gone`, `all` | `SUPPORTED` | One of five checks, p .014 → .004, .005, .005, .002, limit .01 | 11, 6, 6 and 1 | `trains`, `gone`, `all` 1 each |
| [T-4069](../../theories/failed/s299r-post-buzz-rc-duration-vs-pre-buzz.md) · Train before and after a buzz | `NOT_SUPPORTED` | `gone` | `SUPPORTED` | +.17, p .32 → +.42, p .001, limit .01 | 3 | 0 |
| [T-4076](../../theories/failed/s299r-rc-click-count-vs-depth.md) · Clicks in a train and depth | `NOT_SUPPORTED` | `trains`, `gone`, `all` | `SUPPORTED` | One of five checks, p .013 → .008, limit .01 | 13, 13 and 9 | 11, 11 and 6 |
| [T-3121](../../theories/failed/s299r-flanking-effort.md) · Effort around a buzz | `NOT_SUPPORTED` | `gone` | `INCONCLUSIVE` | Gain −0.48% → +1.35% | 8 | 11 |
| [T-360](../../theories/failed/joint-search.md) · An end when the partner buzzes | retire | `gone` | no longer retired, and no lead | 1 July −0.26 → +0.35 points | 6 | 6 |

- **The published word can be lost in the same way.** T-2980 keeps its word in 1 of 20 copies in which two other whales have no mark. With as many trains left out by lot it does in 9 of 20, and in 17 of 20 if the fragments are kept.
- On `all` two words come out in 1 control of 20 only, those of T-2981 and T-4786, and in 3 and 1 with the fragments kept. These controls have two whales fewer than the copy. With `whales` alone the same words come out in 11 of 20.
- T-2980 found in its own review that its result does not stand without the doubtful trains, and T-360 has the numbers of `gone` in its own table of checks. New are the words on `whales` and all the others.
- A second program of the same authors, `check.py`, gives the same new words for T-2980, T-2981 and T-2982.

### What stands behind them

Days, whales and trains that the deciding check uses. [denominators.py](denominators.py) counts them, and [denominators.csv](denominators.csv) has the other checks, the effects and the p values too.

| Study | Published | Copies | By lot | By lot, fragments kept |
| --- | --- | --- | --- | --- |
| T-2963, below 200 m trains | 10 / 11 / 1,320 | `trains`, `gone` 9 / 10 / 1,021; `all` 10 / 12 / 1,536 | `trains`, `gone` 9 / 10 / 998–1,039; `all` 8–10 / 9–12 / 824–1,076 | `trains`, `gone` 9 / 10 / 990–1,036; `all` 8–10 / 9–12 / 815–1,028 |
| T-2980, all trains | 11 / 12 / 2,214 | `whales` 12 / 15 / 2,873; `trains`, `gone` 11 / 12 / 1,802; `all` 12 / 15 / 2,406 | `whales` 10–11 / 13 / 2,275–2,766; `trains` 11 / 12 / 1,676–1,738; `gone` 11 / 12 / 1,677–1,738; `all` 10–11 / 13 / 1,189–1,534 | `trains` 11 / 12 / 1,649–1,705; `gone` 11 / 12 / 1,650–1,705; `all` 10–11 / 13 / 1,202–1,459 |
| T-2982, all trains | 12 / 13 / 1,957 | `whales` 12 / 15 / 2,481 | `whales` 10–11 / 13 / 1,982–2,340 |  |
| T-2981, all buzzes | 7 / 7 / 365 | `whales`, `all` 7 / 9 / 425 | `whales` 5–7 / 7–9 / 264–425; `all` 4–7 / 6–9 / 162–297 | `all` 5–7 / 6–9 / 166–290 |
| T-4786, above 300 m trains | 12 / 13 / 1,584 | `whales` 12 / 15 / 1,756; `trains`, `gone` 12 / 13 / 1,282; `all` 12 / 15 / 1,440 | `whales` 10–11 / 13 / 1,393–1,717; `trains` 12 / 13 / 1,195–1,254; `gone` 12 / 13 / 1,196–1,254; `all` 10–11 / 13 / 619–854 | `trains` 12 / 13 / 1,175–1,236; `gone` 12 / 13 / 1,176–1,236; `all` 10–11 / 12–13 / 634–854 |
| T-4069, all buzzes | 10 / 12 / 495 | `gone` 12 / 15 / 831 | `gone` 10–11 / 12–14 / 385–422 | `gone` 7–10 / 9–12 / 308–358 |
| T-4076, below 200 m trains | 12 / 14 / 2,017 | `trains`, `gone`, `all` 12 / 14 / 2,005 | `trains` 11–12 / 13–14 / 1,615–1,657; `gone` 11–12 / 13–14 / 1,616–1,657; `all` 9–11 / 11–13 / 1,135–1,203 | `trains` 11–12 / 13–14 / 1,518–1,565; `gone` 11–12 / 13–14 / 1,519–1,566; `all` 9–11 / 10–13 / 1,048–1,117 |
| T-3121, all pairs | 12 / 13 / 304 | `gone` 12 / 14 / 260 | `gone` 12 / 14–15 / 232–270 | `gone` 12 / 14–15 / 231–255 |
| T-360, 1 July switches | 1 / 2 / 77 | `gone` 1 / 2 / 74 | `gone` 1 / 2 / 45–63 | `gone` 1 / 2 / 36–59 |
| T-360, 5 July switches | 1 / 2 / 97 | `gone` 1 / 2 / 92 | `gone` 1 / 2 / 49–62 | `gone` 1 / 2 / 38–54 |

### What a control can show

- **By lot.** As many regular trains of each tag are left out as in the copy, drawn from all of them, doubtful or not. So each of these 20 controls loses 319 to 376 of the same 1,478 fragments. If the new word comes out there, a loss of this size can give it. That does not show that the fragments play no part. We had read it so, and [the third review](https://github.com/DenisSergeevitch/whales2human/pull/5512#pullrequestreview-6588101227) showed that it does not follow.
- **By lot, fragments kept.** So we drew 20 more, only from the trains that the authors count. Every fragment stays. If the new word comes out there, a loss of real trains alone can give it. If it never does, which trains go matters and not only how many. T-4069 falls from 3 of 20 to none and T-4786 from 6 to 1. There the planned controls may owe the word to the fragments that they lose too. T-4786 changes with `whales` alone as well, and 11 of 20 controls give that word. This check came after all results.
- **`whales`.** For a study that asks for `TRUE` the copy holds all 15 whales. The published table holds 13, and so does each control: it reads `sw17_182a` and `sw17_186a` like the copy and leaves out two others. So these controls show whether the published word also comes out when another two whales are missing. They cannot tell the number of rows from the choice of whales, nor show that those two play no part.
- **`gone`.** Without a fragment the buzz stands next to the next real train, so the copy often has *more* cases than the published table. In T-4069 these are 831 buzzes in place of 495. A control leaves out real trains and has fewer, 385 to 422, and 308 to 358 with the fragments kept. So where a study asks what comes before or after, its controls are weaker than the copy: T-4069, T-360, T-956, T-3529, T-3952, T-312, T-498 and [#4754](../../theories/failed/s299r-buzz-movement-resumption.md). In T-2963, T-2980, T-3121 and T-4786 the controls of both kinds have 89 to 104% of the copy's cases, in T-4076 76 to 83%. T-4069 differs most: 831 buzzes on the copy, at most 422 in a control. So which trains go matters there, but it can do so through the number of buzzes that remain.
- **`before`** has no changed word. Its controls give as many `BP` rows of each tag another type by lot, and 1,376 to 1,466 of them are rows of the copy. In `all` the trains can be drawn apart from the fragments, the `BP` rows not. Some programs take every type but `BP` for sonar, and so our invented type `after` too: those of T-3227, T-3040 and the five studies of sonar against the time before it, T-4153 to T-4157. What moves there on `before` and `all` is made by us, and we do not count it.

## The sentences that change

We list a sentence if it would have to be written differently: a gain becomes a loss, an order turns, a range begins or stops to include zero, or the verb no longer fits. A number that only moves is not listed. None of these changes a verdict. All but one of the 20 studies change on `gone`. The other, T-2368, keeps the time after a sonar knowingly and changes if only the rows before the first one count. **Bold** marks what lies outside all controls of both kinds.

| Study | Copy | The page | On the copy | By lot | By lot, fragments kept |
| --- | --- | --- | --- | --- | --- |
| [T-360](../../theories/current/listener-summary.md) | `gone` | The guide on hunting: “ended on 14/97 switches vs 11.79%. … On 1 July the comparison went the other way” | 14 of 92 against 13.04%. On 1 July it goes the same way, +0.35 points | 1 July above 0 in 8 | In 11 |
| [T-956](../../theories/failed/tempo-return.md) | `gone` | 5 July: “it helped on one return, hurt on one and tied on 72” | Helped on 37, hurt on 70, **no tie** | 9 to 75 ties | 6 to 59 ties |
|  | `gone` | “an immediate return in **67 of 74** cases” | In none of 107 | In none (1 control) to 75 | In 3 to 59 |
| [T-299](../../theories/failed/first-gap.md) | `trains`, `gone`, `all` | “savings from −1.77 to +2.53 ms on July 1” | −4.59 to −0.98 ms, so a loss whatever block is left out | All a loss in 6, all a saving in 5 | In 5 and in 4 |
| [T-3227](../../theories/failed/pulse-interruption.md) | `gone` | “Active minus silent … −5.78 per hour (−8.25 to −3.43)” | −2.67 (−5.96 to +0.55) | 0 inside the interval in 11 | In 7 |
| [T-3529](../../theories/current/s299r-buzz-vertical-speed-asymmetry.md) | `gone` | The average path “turns from descending into ascending”, −0.139 m/s after the buzz, p .012 | −0.016 m/s, p .69, so it levels out | −0.153 to −0.035 m/s | −0.186 to −0.011 m/s |
| [T-3121](../../theories/failed/s299r-flanking-effort.md) | `trains`, `gone`, `all` | The raw difference in effort, “+0.291 log units (+0.078 to +0.515)” | **`trains` −0.063 (−0.271 to +0.135), `gone` +0.041 (−0.053 to +0.131)**, `all` as `trains` | +0.017 to +0.418, +0.061 to +0.378; on `all` −0.150 to +0.574 | `trains` +0.067 to +0.449, `gone` +0.131 to +0.394, `all` −0.195 to +0.784 |
| [T-3716](../../theories/failed/search-after-chase.md) | `gone` | “This helped slightly on July 1”, +0.246 s² | −0.005 s² | Above 0 in 10 | In 9 |
| [T-3748](../../theories/current/chase-side.md) | `gone` | “Both missed ten”, 4 and 9 grades | 3 and 16 grades | 5 July ten or more in 17 | In 12 |
| [T-350](../../theories/current/search-stop.md) | `gone` | “Moving one clock two seconds later reversed the second difference”, −1.25 points | +0.23 points | Above 0 in 6 | In 5 |
|  | `gone` | “no comparable groups” | Some on both dates | Some on both dates in all 20 | In all 20 |
| [T-385](../buzz-receipt/README.md) | `gone` | 5 July, from the parent's cases: “[−.069368, +.405054]” | [+.053182, +.524863] | The lower end above 0 in 8 | In 4 |
| [T-1162](../../theories/current/coda-1162.md) | `gone` | “No return to the older layer in 132 eligible starts” | One in 151 starts | At least one in 9 | In 5 |
| [T-3952](../../theories/current/buzz-share-next-mode.md) | `gone` | “also worsened, from 0.532202 to 0.532479” | 0.5721 to 0.5706, so it improved | Improved in 1 | Improved in none |
| [T-312](../../theories/failed/zero-pause.md) | `gone` | The raised forecast is “worse on both paired dates” | Better on 1 July | Better on 1 July in 5 | Better on 1 July in none |
|  | `gone` | “81 of 177 outcomes remain unresolved.” Either sign stays possible | 26 of 177. On 5 July only a loss stays possible | Either sign on both dates in all 20 | Either sign on both dates in all 20 |
| [T-498](../search-pause/README.md) | `gone` | “On both Norwegian deployments” the ongoing whale's own history forecasts better than the raised rule | On 1 July only | On 1 July only in 15 | On 1 July only in 9 |
| [T-3818](../../theories/failed/paired-foraging-four.md) | `trains`, `gone`, `all` | “all four increased prediction loss on 1 July and improved it on 5 July” | Three do. H4, the gaps between trains, gains on both, by 0.22% and 0.94%. On `gone` H2 gains on both, by 0.32% and 5.22% | All four do in 1, on `gone` in none | All four do in none, on `gone` in 2 |
| [T-2981](../../theories/failed/s299r-buzz-movement-resumption.md) | `gone` | Adding ODBA “raised mean squared error from 0.225706 to 0.227204” | Lowered it, 0.284 to 0.282, on 623 buzzes in place of 348 | Lowered in 7 | Lowered in 6 |
| [T-2926](../../theories/failed/s299r-post-buzz-kinematic-effort.md) | `trains`, `gone`, `all` | “did not improve out-of-day LODCO forecasts”, −0.20% | **`trains` +1.0%**, `all` the same, **`gone` +2.8%**, and zero stays inside the interval | `trains` −0.6 to +0.5%, `gone` +0.2 to +1.9% | `trains` −0.9 to +0.2%, `gone` −0.4 to +0.9%, `all` −0.8 to +3.2% |
| [T-2368](../../theories/failed/acoustic-compass.md) | `before`, `all` | “All five groups improved, by 0.83° to 5.59°” | **`before`: two of five**, −1.68° to +6.40°. `all`: two of five, −2.20° to +6.31° | Three to five, all five in 8 (`before`) and 6 (`all`) | `all`: two to five, all five in 8 |
| [T-95](../buzz-regular.md) | `gone` | C−F with every unknown label either way: “−.032481 to +.017262” and “−.007359 to +.030495” | **−.0056 to −.0007 and +.0001 to +.0131**: the sign is known, and not the same on both dates | 0 inside on both dates in all 20 | 0 inside on both dates in all 20 |
| [T-1196](../../theories/current/coda-1196.md) | `gone` | The same 90 s for both pairs: “a contrast of −0.22 to +0.21 points” | −1.08 to −0.64 points | 0 inside in 1, above it in 7, below it in 12 | 0 inside in 1, above it in 12, below it in 7 |

**Most of these studies knew the authors' rule.** Twelve of the 20 use it somewhere, all but T-2368 with 5 clicks or more in place of more than 5. Six drop a case if a fragment comes next: T-95, T-312, T-956, T-3529, T-3716 and [#4754](../../theories/failed/s299r-buzz-movement-resumption.md), the follow-up of T-2981. Five repeat their score without fragments as a check: T-299, T-350, T-360, T-498 and T-3818. T-2368 leaves them out. For the six `gone` asks another question. It takes the next real train in place of the fragment and so keeps more cases. Whether a fragment is nothing or something unknown, the table does not say. Both answers can be right, but they differ.

## Failed studies whose main effect moves

The verdict of each stays on every copy. What moves is the size of the main effect: its interval begins or stops to take in zero, or its p value passes the study's own limit of .01. **Bold** marks what lies outside all controls of both kinds.

| Study | What goes together | Published | On the copy | By lot | By lot, fragments kept |
| --- | --- | --- | --- | --- | --- |
| [T-4139](../../theories/failed/s299r-rc-zpeak-vs-rms1-noise.md) | Level of the first click and low-band sound | −.116 (−.170 to −.071) | **`trains`, `gone` −.038 (−.082 to +.008), `all` −.030 (−.101 to +.044)** | −.129 to −.099, `all` −.149 to −.086 | −.137 to −.117, `all` −.168 to −.101 |
| [T-4723](../../theories/failed/s299r-focal-rc-ici-first-vs-depth-first.md) | First interval and depth | −.140 (−.238 to −.034) | **`trains`, `gone` −.055 (−.158 to +.052), `all` −.031 (−.106 to +.057)** | −.154 to −.118, `all` −.208 to −.054 | −.180 to −.144, `all` −.208 to −.088 |
| [T-4859](../../theories/failed/s299r-focal-rc-pausedur-vs-depth-first.md) | Pause after a train and depth | −.168 (−.277 to −.054) | **`trains`, `gone` −.080 (−.242 to +.087), `all` −.081 (−.221 to +.055)** | −.186 to −.139, `all` −.204 to −.094 | −.211 to −.168, `all` −.257 to −.112 |
|  |  | p .020 | `whales` p .006 | Below .01 in 8 |  |
| [T-4178](../../theories/failed/s299r-rc-swell-vs-ici-med.md) | Swell and the click interval | −.069 (−.134 to +.002) | **`trains`, `gone` −.113 (−.169 to −.051)** | −.090 to −.041 | −.073 to −.040 |
| [T-4117](../../theories/failed/s299r-buzz-vspeed-vs-duration.md) | Vertical speed and length of a buzz | +.141 (+.044 to +.233) | **`before`, `all` +.061 (−.040 to +.160)** | +.096 to +.177 | `all` +.111 to +.180 |
| [T-4175](../../theories/failed/s299r-rc-pitch-mean-vs-zpeak.md) | Pitch and level of the first click | +.082 (+.023 to +.140) | **`before` +.052 (−.013 to +.117)**, `all` +.069 (−.003 to +.142) | +.060 to +.096, `all` +.049 to +.112 | `all` +.051 to +.103 |
| [T-3624](../../theories/failed/s299r-rc-fluke-rate-vs-click-pace.md) | Strokes and the click interval | p .012 | `trains`, `gone`, `all` p .007 | Below .01 in 7 | Below .01 in 5 |
| [T-4452](../../theories/failed/s299r-rc-fluke-rate-vs-ici-med.md) | The same quantity | p .012 | `trains`, `gone`, `all` p .007 | Below .01 in 7 | Below .01 in 5 |
| [T-4062](../../theories/failed/s299r-buzz-fluke-rate-vs-rc-fluke-rate.md) | Strokes in a buzz and before it | p .021 | `trains`, `gone`, `all` p .009 | Below .01 in 4 | Below .01 in 4, `all` in 1 |
| [T-2951](../../theories/failed/s299r-buzz-train-duration-preceding.md) | Click interval before a buzz and its length: gain of a forecast | −.0030 (−.0060 to −.0009) | `all` −.0051 (−.0179 to +.0033) | −.0251 to +.0231, 0 inside in 13 | −.0281 to −.0043, 0 inside in 10 |
| [T-2674](../../theories/failed/s299r-post-buzz-recovery.md) | A buzz just before and the first click interval of a train: gain of a forecast | −1.28% (−2.76 to +.02) | **`trains` −3.49% (−6.53 to −.98)**, `all` the same, **`gone` −2.59% (−4.33 to −1.02)** | `trains` −1.97 to −.96, 0 inside in 14; `gone` −.92 to −.32, 0 inside in 6 | `trains` −2.19 to −1.11, 0 inside in 15; `gone` −.75 to −.38, 0 inside in 2 |

- T-4139, T-4723 and T-4859 had each left short trains out in a check of their own, `G4`, and each effect had shrunk there too. In T-4178 it had grown.
- In T-2674 the cue makes the forecast worse on every table, and without the fragments by more than in any control. No sentence of its page changes.
- The pages of T-4117, T-4175 and T-4178 give the number before the first sonar already. Of T-4178 nothing is left there: +0.014, p .87 on `before`.

[changes.csv](changes.csv) has all rows of the three tables with the command behind each. [replay.py](replay.py) repeats any of them with its controls, and with `--apart` those that keep the fragments.

## What the fragments look like

434 of the 1,478 hold a single click. Over all whales together their median length is 0.21 s, and that of the other regular trains 53 s. [fragments.py](fragments.py) compares them with the other regular trains of the same whale. Each number below is the median of 15 medians, one for each whale:

| | Fragments | Other regular trains | Whales in which the fragments have less, more |
| --- | ---: | ---: | --- |
| Length | 0.10 s | 77.5 s | 15, 0 |
| First interval | 0.31 s | 0.81 s | 13, 2 |
| Level of the first click | 161.6 dB | 181.4 dB | 15, 0 |
| Low-band sound | 100.0 dB | 97.1 dB | 0, 15 |
| Movement (ODBA) | 2.12 | 1.35 | 0, 15 |
| Depth at the start | 288 m | 166 m | 5, 10 |
| Pause after it | 6.9 s | 9.2 s | 14, 1 |

So mixing both sorts makes a weaker first click go with more low-band sound (T-4139), and a shorter first interval and a shorter pause with more depth (T-4723, T-4859). These are the signs of the three effects above.

## What stays

- No other verdict changes on any copy.
- `single` changes no word. Most studies had left the repeated rows out already.
- [T-2002](../../theories/current/step-norway.md) stands on every copy.
- Some pages lean on the changed sentences. [ten-forecasts.md](../ten-forecasts.md) says "Worse on both pairs" of T-498, which on `gone` holds for one. The rows of the question guides move with their studies.

## What we expected

| [Written before the runs](plan.md#what-we-expect) | What came out |
| --- | --- |
| `whales` alone changes the word of at most three of the 27 studies | **Wrong.** It changes four: T-2980, T-2981, T-2982 and T-4786 |
| Most changes come from `trains` and `gone`, and in studies of what follows a buzz | **Half right.** Seven of the nine come from there, but only three of these seven ask what follows a buzz |
| `single` changes no word | Right |

## What was run

395 published commands of 293 programs: every command on a page of this repository whose program names the table, one of its columns, its file or its checksum, or imports a program that does. 278 of them read the table and run here, and 257 of these give another output on at least one copy. We read those as the [plan](plan.md#how-we-read-it) says.

| Copy | The same output | Another output | Stops on the copy |
| --- | ---: | ---: | ---: |
| `whales` | 226 | 52 |  |
| `trains` | 77 | 191 | 10 |
| `gone` | 40 | 238 |  |
| `before` | 186 | 91 | 1 |
| `single` | 182 | 95 | 1 |
| `all` | 45 | 221 | 12 |

- **Not the table.** 97 commands end without opening it, and nine more do not start here and name nothing of it.
- **Not run.** Eleven commands need a file or a page that we do not have. The column `why not` of [commands.csv](commands.csv) names it. Five more programs start in a way that the runner does not see. We read them and did not run them: four modules of T-300 take only the buzzes (`buzz_boundary`, `buzz_mean_check`, `buzz_range`, `buzz_slowing`), and [g_slow_clicks.py](../testable-questions/g_slow_clicks.py) takes only positions.
- **Checks left out.** 27 commands compare the table with its checksum or with published counts and stop on a copy. We ran them without these checks, and count them only because the published output still comes out on the published table.
- **By hand.** Three commands need a file beside the table or write there, which the runner does not allow.
- **Missed at first.** 21 commands came to the list on 2 January. Their programs take the table as an argument and name only its columns, so the first search had passed them over. No word changes in them, but three sentences of T-312 and T-498 do.
- **Once more.** [replay.py](replay.py) went through the whole list again on 2 January. After that run we changed it: it leaves a program's own checks out only where the list says so, and it knows more input files. The 37 commands that this can concern ran again with the last version. [commands.csv](commands.csv) has what came out last.

## Who uses Focal

- **They keep only the rows with `TRUE`: 29 studies.** In 27 the page says so: [T-2951](../../theories/failed/s299r-buzz-train-duration-preceding.md), [T-2962](../../theories/failed/s299r-buzz-duration-vs-depth.md), [T-2979](../../theories/failed/s299r-rc-pitch-vs-click-pace.md), [T-2980](../../theories/current/s299r-rc-odba-vs-click-level.md), [T-2981](../../theories/failed/s299r-post-buzz-pause-vs-buzz-dur.md), [T-2982](../../theories/current/s299r-rc-dur-vs-nonbuzz-pause.md), [T-4718](../../theories/failed/s299r-focal-rc-pitch-first-vs-ici-med.md), [T-4719](../../theories/failed/s299r-focal-rc-pitch-mean-vs-odba.md), [T-4720](../../theories/failed/s299r-focal-rc-vspeed-vs-odba.md), [T-4721](../../theories/failed/s299r-focal-rc-rms-band-ratio-vs-ici.md), [T-4722](../../theories/failed/s299r-focal-rc-pausedur-vs-clickn.md), [T-4723](../../theories/failed/s299r-focal-rc-ici-first-vs-depth-first.md), [T-4724](../../theories/failed/s299r-focal-buzz-vspeed-vs-odba.md), [T-4725](../../theories/failed/s299r-focal-buzz-pitch-mean-vs-duration.md), [T-4786](../../theories/failed/s299r-focal-rc-pitch-first-vs-depth-first.md), [T-4788](../../theories/failed/s299r-focal-rc-clickn-vs-depth-first.md), [T-4789](../../theories/failed/s299r-focal-rc-ici-ratio-vs-depth-first.md), [T-4790](../../theories/failed/s299r-focal-buzz-depth-first-vs-duration.md), [T-4856](../../theories/failed/s299r-focal-rc-dur-vs-depth-first.md), [T-4858](../../theories/failed/s299r-focal-rc-ici-ratio-vs-odba.md), [T-4859](../../theories/failed/s299r-focal-rc-pausedur-vs-depth-first.md), [T-4860](../../theories/failed/s299r-focal-buzz-odba-vs-duration.md), [T-4886](../../theories/failed/s299r-focal-rc-pitch-first-vs-odba.md), [T-4887](../../theories/failed/s299r-focal-rc-pitch-mean-vs-ici-med.md), [T-4888](../../theories/failed/s299r-focal-rc-vspeed-vs-ici-med.md), [T-4889](../../theories/failed/s299r-focal-rc-clickn-vs-odba.md), [T-4891](../../theories/failed/s299r-focal-buzz-pitch-first-vs-odba.md). In two only the program does, [T-2963](../../theories/current/s299r-rc-source-level-vs-pace.md) and the [follow-up of T-2981](../../theories/failed/s299r-buzz-movement-resumption.md). We found these two while we wrote this page. The plan says 27.
- **They take `FALSE` for a limit: seven studies.** [T-4451](../../theories/failed/s299r-rc-odba-vs-zpeak.md), [T-4452](../../theories/failed/s299r-rc-fluke-rate-vs-ici-med.md), [T-4454](../../theories/failed/s299r-rc-rms2-noise-vs-ici-med.md), [T-4455](../../theories/failed/s299r-rc-depth-change-vs-ici-med.md), [T-4456](../../theories/failed/s299r-rc-depth-change-vs-zpeak.md), [T-4457](../../theories/current/s299r-rc-click-rate-vs-odba.md), [T-4458](../../theories/failed/s299r-buzz-odba-vs-duration.md). Their pages say that such trains are "sound recorded alongside wearer movement" or limit what can be said of the wearer. These studies hold all 15 whales, and that is right. Each page gets a dated note with this audit.

## Use it

```sh
python3 -I experiments/norway-trains/copies.py Supplement_data.csv OUT                   # the six copies
python3 experiments/norway-trains/replay.py ORIGINALS WORK --row 12                      # one row of changes.csv with its 20 controls, and with --apart those that keep the fragments
python3 experiments/norway-trains/replay.py ORIGINALS WORK --lot 30 --seed 1             # 30 commands by lot against commands.csv
python3 experiments/norway-trains/denominators.py Supplement_data.csv T-2980             # days, whales and trains behind a word
```

`ORIGINALS` is a folder with the published input files under any names, `WORK` a new folder outside the checkout. For a new study on this table:

1. Keep all 15 whales. Do not ask for `Focal == TRUE`.
2. Keep a regular train only if `ClickN > 5` and `ClickN / duration <= 5`. Say before the score what a fragment beside a buzz means. Either it is nothing, then leave it out *before* you look for the next or the previous train. Or it is unknown, then drop the case. Six studies here drop the case, and a sentence of each changes if the fragment is nothing.
3. For a baseline take `BP` rows before the first `CAS`, `HPS` or `MPS` row of the tag.
4. Leave out a row that repeats the tag, the start and the label of an earlier one.
5. Then run your program on the published table too, and say so if the word differs.

## What this cannot show

- Another word on a copy does not show that a whale did anything, and the same word does not make a study right.
- The rule for doubtful trains is the authors' own, made for their way of finding clicks. The sound is not public, so nobody here can say what the fragments are. Some may be real regular clicks. [S2648R](../../SOURCES.md#s2648r-norwegian-sound-intervals) lists intervals of sound from the same recordings. We have not looked whether it holds the same fragments. [Follow-up on 2 January](overlap.md) found all 1,462 distinct fragments there, including 899 of the 1,955 regular trains immediately after buzzes in the RC/BUZZ extract on the shared tags.
- These studies share the same 15 whales and 12 days. Nine changed words are not nine independent observations.
- We had seen all published results before, and we read the outputs ourselves. For the pages in `theories/failed` we compared every number that a page quotes, and the main check of each program, with all six copies. Secondary checks that move are not listed.

## Credit

The table is by Saana Isojunno and the 3S team, with their [R scripts](https://github.com/Saana-I/MaskingIndicators/tree/e45445912aa1e1ed5793fa9ff62fbbcaf1c6232a) ([S299R](../../SOURCES.md#s299r-regular-search-trains)). @TeaOwl's [T-299](../../theories/failed/first-gap.md) was the first page here to use the authors' rule for trains, @kviz781's [T-2980](../../theories/current/s299r-rc-odba-vs-click-level.md) the first whose result fell with it, and [#2002](https://github.com/DenisSergeevitch/whales2human/pull/2002) found the `BP` rows after the sonar. The commands run through the [shared runner](../../tools/rerun.md) by @Danikanik.
