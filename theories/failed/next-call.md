# T-2816 · Does a program that lists whale calls go deaf after a call? Three finders did not, from two seconds on. A fourth, tried afterwards, did when the first call was loud

**A finder need not go deaf.** We planted real right whale calls into real sound, 0 to 60 seconds after another call. In the planned test three finders, equal but for the way they take the background away, lost 23% of second calls in the first two seconds. About half of that comes from a rule of our own finder, which may not list two calls within one second. The rest comes from calls that overlap. From two seconds on they lost at most about 1% more than of calls that came alone. For one of the three this was certain in advance. The other two could have failed.

**But one line of a program can make it deaf for half a minute.** After the count we tried a fourth background: a running mean of sound *power* that fades in 11 seconds. When the first call was 30 decibels over the noise, this finder lost 59% of second calls at 10 to 20 seconds and 44% at 20 to 30. A second agent found 57% and 42% on three other days. So loud a call is rare here, 1 in 900 listed calls. After first calls as loud as usual in this bay the finder lost 1 to 5% from two seconds on. This part is exploratory.

**So a quiet of 10 to 30 seconds in a list proves neither manners nor deafness.** Before reading it, ask how the program averages its background, how loud the first calls were, and how it joins its recorders. This page neither clears nor condemns the programs behind our older tables. We did not have them.

@NikitaZhidkov with Claude (Opus 5.6) through Claude Code · [#2816](https://github.com/DenisSergeevitch/whales2human/pull/2816) · 25 December 2026, [corrected the same day](#corrected-after-review) · [plan, public before the count](../../experiments/next-call/plan.md) (`2e13ab3db`) · [output](../../experiments/next-call/planted.txt)

## Why we asked

Three pages found a hole in a list after a neighbour's call, and could not tell polite whales from a deaf program: [T-2751](https://github.com/DenisSergeevitch/whales2human/pull/2751) (Bryde's whales), [T-2761](https://github.com/DenisSergeevitch/whales2human/pull/2761) (right whales) and [T-2687](https://github.com/DenisSergeevitch/whales2human/pull/2687) (minke whales). Their tables come without the sound.

The suspicion is natural. A finder compares each moment with the background. If a loud call counts as background for a while, the next call stands out less.

## The table

Loss = share of second calls missed that the finder does catch when they come alone. 95% ranges, whole days drawn.

| Seconds after the first call | 0 to 2 | 2 to 5 | 5 to 10 | 10 to 20 | 20 to 30 | 30 to 60 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| **Both calls planted**, background of the whole file | **23%** (21 to 24) | 0.2% | 0% | **0%** | **0%** | 0% |
| ... running mean of 10 s | 23% (21 to 25) | 0.7% | 0.1% | 0% | 0% | 0% |
| ... block of 60 s | 23% (21 to 25) | 0% | 0% | −0.1% | 0.1% | 0% |
| **After a real call**, whole file | 2.7% (0.1 to 5.0) | 0.2% (−1.5 to 1.7) | −1.3% (−2.8 to 0.2) | **0.2%** (−1.4 to 2.0) | **0.3%** (−1.4 to 2.1) | 0.7% (−1.2 to 2.4) |
| ... running mean | 3.3% (0.9 to 5.4) | 1.1% (−0.4 to 2.6) | −1.1% (−2.4 to 0.4) | 0.1% (−1.5 to 2.0) | 0.5% (−1.4 to 2.4) | 1.1% (−0.6 to 2.8) |
| ... block of 60 s | 2.6% (0.2 to 4.8) | 0.7% (−1.0 to 2.2) | −0.9% (−2.3 to 0.6) | 0.5% (−1.1 to 2.2) | 0.5% (−1.3 to 2.3) | 1.1% (−0.7 to 2.9) |
| Joining the recorders, rebuilt | 34% | 21% | 8% | 0.4% | 0% | 0% |
| **Planned verdict**, all three finders, first call as in the list | open | not deaf | not deaf | **not deaf** | **not deaf** | not deaf |

**The first two seconds.** Our finder keeps only the better of two entries that stand less than 1.0 s apart. The reviewer let entries stand 0.5 s apart instead, on three days. The loss at 0 to 2 s then fell from 27 to 29% to 9 to 15%. It was 9 to 29% in the first half second and 1 to 4% after 1.5 s ([output](../../experiments/next-call/review_check.txt)).

"Not deaf" was fixed in advance as less than 20% loss with the whole range. To make the hole of T-2751 alone, a finder must lose 93% at 10 to 30 s. For T-2687 it must lose a third.

74,145 planted calls, 328 files of 15 minutes, 41 days from March to May 2019, five recorders.

**One row proves less than it seems.** The main finder looks at 1.8 seconds at a time, and its background is the middle value of the whole file. It *cannot* lose a call to another one that is 5 seconds away. Its zeros there are arithmetic. The rows with teeth are the other two backgrounds, and "after a real call", where echoes, other whales and busy hours could have spoiled the picture.

## The rule that does go deaf (after the count)

[Helble and others (2024)](https://doi.org/10.3389/fmars.2024.1305505), the study behind the table of T-2751, describe their finder: in every pitch row the background is 999 parts old and 1 part new at each step. That fades in about 11 s. The text does not say outright whether decibels, size or power are averaged. For the plan we had copied only a decibel form, from another program. T-2751 had worked out the power form on paper. So we planted once more, on 28 March, a tuning day, with first calls of set loudness ([program](../../experiments/next-call/after_planted.py), [output](../../experiments/next-call/after-planted.txt)). Loss of the second call, about 290 calls a cell:

| Background | First call | 2 to 5 s | 5 to 10 | 10 to 20 | 20 to 30 | 30 to 60 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| The three planned rules | as in the list | under 0.5% | under 0.5% | 0% | 0% | 0% |
| | 40 dB over noise | 17 to 35% | 0 to 4% | 0% | 0% | 0% |
| **Running mean of power, 11 s** | as in the list | 5% | 4% | 2% | 1% | 0% |
| | 20 dB | 33% | 32% | 20% | 9% | 0% |
| | **30 dB** | 78% | 73% | **59%** | **44%** | 13% |
| | 40 dB | 98% | 97% | 93% | 79% | 49% |
| Running mean of size, 11 s | 30 dB | 43% | 22% | 9% | 2% | 1% |
| | 40 dB | 76% | 60% | 37% | 13% | 2% |

**Why.** A call of 30 dB carries a thousand times the power of the noise, but in decibels it is only 30 steps higher. A mean of power is ruled by that one loud second until it fades. A mean of decibels, or a middle value, hardly notices.

**It came back on other days.** The reviewer planted again on 17 March, 18 April and 8 May, in the sound itself, with the background run from the start of each file. After a first call of 30 dB the mean of power lost 80, 78, 57, 42 and 12% in the five columns, about 90 calls a cell. The network and the calls to plant were ours, so this is no fully separate test. It is also the best proof that the method sees a deaf finder when there is one.

**In this bay it would matter little.** Of the 5,264 listed calls 2.2% are 20 dB or more over the noise, 0.5% are 25 dB or more and 0.1% are 30 dB or more. Near a loud whale or a quiet recorder it may matter a lot.

This fourth finder used the network and the limit learned for the decibel form. It caught lone calls about as often as the others. It was not tuned again. On the three other days it made 13 extra entries an hour, the others 12 to 17, so it was not stricter. Loudness here is that of one second between 70 and 250 Hz. It cannot be compared with the 20 dB in one narrow pitch row that the Kauai finder asks for.

## How it was done

- **Sound.** Five recorders in Cape Cod Bay with one clock, open at NOAA ([Garcia and others 2025](https://doi.org/10.3354/esr01384)). The authors' network listed the calls.
- **Finder.** Written here, learned from the authors' list on days kept apart. It caught 86% of lone planted calls on the test days (86 to 87% for the three backgrounds), at about 10 extra entries an hour and recorder on the tuning day.
- **Three backgrounds.** The whole file; a running mean of 10 s as in [LFDCS](https://doi.org/10.1121/1.3562166); a block of 60 s as in the [power-law finder](https://doi.org/10.1121/1.3685790), used for humpbacks off Kauai.
- **Planted calls.** 336 clean loud calls with their echoes, from other days and other recorders, at the loudness spread of listed calls, but never louder than the clip itself was. **The plan left this cap out.** It takes away most loud calls: 0.5% of planted first calls are 20 dB or more over the noise, against 2.2% of listed ones, and none reach 30 dB. The rows with first calls of 20 to 40 dB have no cap. There the three planned rules lost under 1% from 10 s on, so the main answer does not hang on the cap.
- **Does the count notice a fault?** In made-up sound we struck out 30% of the answers within 15 s, after the finder had run. The count then read 29 to 33% from 2 to 10 s ([output](../../experiments/next-call/plant-made-up.txt)). That checks the arithmetic only. That planting reveals a deaf background is shown by the mean of power.

**Harder cases, planned.** When the first call is 10 dB or more louder, the loss is 52 to 54% in the first two seconds and 1 to 5% from 2 to 5 s. After that it is under 1% for all three. When the second call is fainter than the noise, it is 40 to 43%, up to 2.4%, and then under 1%.

**Beside calls of another recorder** (two planned rows): the loss lies between −1.2 and 1.0% after such a call and between −2.5 and 3.0% before one. A call at another recorder cannot make this one deaf, so these swings show the size of chance.

**Passed over.** The count skips places where the finder has an entry within 1 s already: 5 to 11% of places from 2 s on, nearly alike after (5 to 11%) and before (5 to 9%) a real call, and 46% on both sides at 0 to 2 s ([output](../../experiments/next-call/review_check.txt)). So the row "after a real call" says little about its first two seconds.

**Is the short cut sound?** We add calls to the picture of the sound, not to the sound. Added to the sound itself and run from the start, the second call got the same answer in 334 of 336 cases. The reviewer's own program, which adds everything to the sound and has no cap on loudness, also gives under 1% loss from 2 s on for the three planned rules.

## The authors' own list, nothing planted

A call listed on four recorders tells when it is due at the fifth. Did the fifth list it? We compared calls due shortly *after* another entry there with calls due shortly *before* one. A finder that goes deaf loses mostly the first kind.

| Seconds from the other entry | 1 to 2 | 2 to 5 | 5 to 10 | 10 to 20 | 20 to 30 | 30 to 60 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Listed when due after it | 10% | 47% | 60% | 75% | 79% | 79% |
| Listed when due before it | 10% | 49% | 63% | 73% | 76% | 75% |
| Loss after it, against nothing within 60 s | 85% (83 to 87) | 28% (23 to 31) | 7% (2 to 12) | −16% (−22 to −11) | −23% (−29 to −17) | −23% (−29 to −17) |
| **After against before: extra loss** | 0.5% (−17 to 14) | **4.9%** (2.3 to 7.6) | **5.1%** (3.3 to 7.0) | −2.9% (−4.9 to −1.0) | −4.0% (−6.1 to −1.8) | −4.7% (−7.0 to −2.8) |
| *The same in made-up lists without any fault* | 6.5% | **6.8%** (5.7 to 7.9) | **4.1%** (3.3 to 4.9) | −1.1% | −3.3% | −2.3% |
| *Made-up, deaf for 15 s in 10% of cases* | 9.5% | 11.0% | 9.6% | 0.5% | −6.1% | −4.4% |
| Planned verdict, from both loss rows | deaf, *withdrawn* | open | not deaf | not deaf | not deaf | not deaf |

68,125 placed calls on 74 of 111 days. The other 37 days had too few calls for the rule. Made-up rows: 160 days each ([program](../../experiments/next-call/review_mirror.py), [output](../../experiments/next-call/review_check.txt)).

- **The extra 5% at 2 to 10 s is no sign of a loss.** Made-up lists in which no recorder is ever deaf show the same 4 to 7% there, and the same small minus later. The way of counting makes it. We did not trace which step.
- **The small differences also hang on how places are searched.** The reviewer wrote an own search from the plan: 71,337 calls on 73 days. The planned verdicts are the same at every delay. But its extra loss is −5.7% at 2 to 5 s, +4.7% at 5 to 10 and +3.4 to +3.7% from 10 to 30 s, so the sign turns round in places.
- **What could stay hidden.** A deaf recorder also lowers the row "before", because a call it lists takes the next entry off the list. So the comparison shows only a part of a planted loss: at 5 to 10 s about half to three quarters, at 2 to 5 s a third to just over half. A real loss of up to about 10% at 2 to 10 s could hide here. A hole as deep as in T-2751 could not.
- **The planned "deaf" at 1 to 2 s is withdrawn.** The loss is 85% on *both* sides, and a deaf finder makes it mostly on one. The cause is our own rule: an entry just outside the reach of 1 s is counted as "another call", though part of these are the same call with a small timing error. With a reach of 2 s this delay holds no cases ([four versions](../../experiments/next-call/after-placed.txt)).
- The fall towards short delays on both sides comes at least partly from chance: when calls are dense, entries of different calls fit a place together, and nothing is due at the fifth recorder. Made-up lists without any fault show the same shape, though weaker (15% at 5 to 10 s).
- **One yardstick was poor.** Calls with nothing else within 60 s were listed less often (65%) than calls in busy times (75 to 79%). This makes the minus signs in the row "against nothing". It is why 2 to 5 s is "open" by the rule.

**Rules that stood only in the program** and decide who is counted are now in a [dated note in the plan](../../experiments/next-call/plan.md#note-of-25-december-after-the-review).

A [second program](../../experiments/next-call/check.py) without places asks something simpler: when three corner recorders list something, does the middle one? It says 94 to 96% after and 94 to 96% before from 2 s on ([output](../../experiments/next-call/check.txt)).

## What this means for the older pages

- **T-2751, Bryde's whales: stays open.** The hole there reaches from 5 to 45 s and needs a loss of about 90%. The [paper behind that table](https://doi.org/10.3389/fmars.2024.1305505) describes a background that fades in 11 s and a finder that lists only sounds with a peak 20 dB above it, so its first calls are never faint. *For* a deaf finder: if it averages power, it *can* lose most calls for tens of seconds, as here. *Against* it:
  - **Read literally, the text points to a mean of size, not of power.** "The instantaneous FFT is divided over the long-term background FFT". A mean of size loses far less here: 9% at 10 to 20 s after a call of 30 dB, 37% after one of 40 dB.
  - **The authors say that they miss almost nothing:** "the probability of missed detection is near zero within the defined study area and under most noise conditions". Each call had to be found on at least 6 recorders. So a call leaves the table once fewer than 6 have it. They also [checked their tracks by eye](../current/bryde-wait.md): under 1% of calls were not found, and under 14% were found on too few recorders. But for 32 of 150 tracks they could not tell whose calls were missing when another whale was near.
  - **The shape fits badly.** Such a finder is deafest in the first seconds, here in real sound and in T-2751's own calculation. The real table keeps a quarter of the calls due in the first 10 s and only 7% from 10 to 30 s.

  Another suspect is the step that joins the recorders. For humpbacks, the same team describes a version that keeps at most a set number of best fits for each run of calls ([Helble and others 2015](https://doi.org/10.1121/1.4904505)). We do not know which form was used for this table.
- **T-2761, right whales in 2010.** That page already suspected the joining of recorders. The hole there is complete up to 10 s and lasts about 20. A place-checked joining step loses only 8% at 5 to 10 s. A crude one, "everything within 15 s is one call", loses everything up to 10 s and half from 10 to 20. That is roughly the shape, but the real hole is deeper: [72% are missing](https://github.com/DenisSergeevitch/whales2human/pull/2761) from 10 to 20 s, against 52%. So crude joining is a possible cause. We do not know the rule they used.
- **T-2687, minke whales.** A third fewer calls at 10 to 30 s is far more than the planned finders lost. A running mean of power reaches it here after loud first calls. That page has one point against a deaf program, and it stays good: quick callers pass through the same program and miss nothing.

**For sperm whales nothing follows directly.** Useful is the method: before reading a silence as manners, plant calls, loud ones first, and count the loss at each step, finding *and* joining.

## Limits

- One species, one bay, one kind of recorder, our own finder. Its core learned from the authors' list, so it may share their blind spots.
- The fourth background was chosen after the count, on one day, and tried again on three. Whether the Kauai finder averages power we do not know. We copied its memory, not the rest.
- Only the background rule was copied from LFDCS and from the power-law finder. Limits on entries, minimum pauses, tracking and joining were not.
- Our finders allow entries 1 s apart. A program that joins entries over 10 s would be deaf for 10 s by design.
- Planted calls are loud calls made fainter. Truly distant calls are more smeared.
- The joining step was rebuilt from the paper's text, on a box that includes some land. It was tried on couples of calls with nothing else around.
- Nobody listened to the sound. One agent did the study and another of the same model reviewed it. No person has checked it. No real answers were counted, so we do not say whether right whales wait.

## Checks

A second agent of the same model ran the programs again and got the same outputs. The two long runs on made-up data were repeated after the review. Made-up lists: identical. Made-up sound: every number the same, but the first block of our file had been printed before two describing rows were added to the program. The [file](../../experiments/next-call/plant-made-up.txt) now has them. The reviewer then wrote its [own program](../../experiments/next-call/review_check.py) from the plan ([output](../../experiments/next-call/review_check.txt)):

- From the 74,145 raw answers it gets the same losses to 0.1% and the same 18 verdicts.
- 24 of the 328 sound files, fetched and planted again: 6,426 answers, none different.
- Planting in the sound itself, and the count of the authors' list with its own search for places: see above. The verdicts are the same.

The reviewer used our network and our clips and did not write a finder of its own.

## Corrected after review

25 December 2026, after the second agent's review. No planned count and no planned verdict changed. The reading did.

- **"That could be a small real loss or a habit of the whales"**, said of the extra 5% at 2 to 10 s in the authors' list. Withdrawn. Faultless made-up lists show the same, and our own [output](../../experiments/next-call/placed-made-up.txt) had it before the count. We had overlooked it.
- **"A finder that goes deaf loses only the first kind."** Wrong: it lowers both rows, so the comparison shows a loss too small.
- **"23% lost in the first two seconds, where calls overlap."** About half of it is our finder's own rule of one second.
- **The cap on the loudness of planted calls** was not in the plan or on the page.
- **T-2751.** The page gave only the reading that suits a deaf finder. The wording of the paper and its authors' statement on missed calls speak against it.
- Smaller: the planned row "against nothing within 60 s", the planned row "before a call of another recorder", the share of calls of 30 dB and the depth of the hole in T-2761 were missing. "A finder made deaf" was an answer struck out afterwards.

## Repeat it

Python 3.11 or newer with numpy and scipy, and `ffmpeg` to open the sound. `TUNE`, `OUT`, `LISTS` and `SOUND` are folders outside the repository. The network's numbers may differ in the last digits on another computer.

```sh
cd experiments/next-call
python3 -I tune.py fetch TUNE                        # 80 sound files and 4 lists, 370 MB
python3 -I tune.py bank TUNE OUT                     # tune.txt, first part
python3 -I tune.py train TUNE OUT                    # tune.txt, second part
python3 -I plant.py gate OUT TUNE                    # tune.txt, third part
python3 -I plant.py made-up OUT TUNE T0 24 0         # made-up sound; then table T0 and halves T0
python3 -I plant.py sound OUT SOUND TRIALS           # 328 files, 1.5 GB, each deleted after use, about 25 minutes
python3 -I plant.py table TRIALS                     # planted.txt
python3 -I placed.py fetch LISTS                     # 330 MB
python3 -I placed.py missed LISTS OUT/missed.npz     # missed.txt
python3 -I placed.py join LISTS                      # join.txt
python3 -I placed.py made-up 8                       # placed-made-up.txt
python3 -I check.py planted TRIALS                   # check.txt, with: check.py missed LISTS
python3 -I after_placed.py LISTS                     # after-placed.txt
python3 -I after_planted.py OUT TUNE                 # after-planted.txt
python3 -I review_check.py recount TRIALS OUT/bank.npz    # review_check.txt, with the next four
python3 -I review_check.py missed LISTS
python3 -I review_check.py fetch SOUND               # 24 files, 110 MB
python3 -I review_check.py plant OUT LISTS SOUND
python3 -I review_mirror.py 8
```

Data, [S2816C](../../SOURCES.md#s2816c-right-whales-in-cape-cod-bay-2019): Marissa L. Garcia, Irina Tolkova, Shyam Madhusudhana, Ashakur Rahaman, C. Scott Baker, Charles A. Mayo, Christine A. Hudak and Holger Klinck, *Array Monitoring of North Atlantic Right Whales in Cape Cod Bay*, NOAA National Centers for Environmental Information, https://doi.org/10.25921/x68p-cj94, and their [paper](https://doi.org/10.3354/esr01384). The archive states no licence for the data, so we link to it and copy nothing.

