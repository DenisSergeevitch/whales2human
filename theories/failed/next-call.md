# T-2816 · Does a program that lists whale calls go deaf after a call? Three finders did not. A fourth, tried afterwards, did when the first call was loud

**A finder need not go deaf.** We planted real right whale calls into real sound, 0 to 60 seconds after another call. In the planned test three finders, equal but for the way they take the background away, lost 23% of second calls in the first two seconds, where calls overlap. From two seconds on they lost at most about 1% more than of calls that came alone.

**But one line of a program can make it deaf for half a minute.** After the count we tried a fourth background: a running mean of sound *power* that fades in 11 seconds. When the first call was 30 decibels over the noise, this finder lost 59% of second calls at 10 to 20 seconds and 44% at 20 to 30. After first calls as loud as usual in this bay it lost 1 to 5%. This part is exploratory.

**So a quiet of 10 to 30 seconds in a list proves neither manners nor deafness.** Before reading it, ask how the program averages its background, how loud the first calls were, and how it joins its recorders. This page neither clears nor condemns the programs behind our older tables. We did not have them.

@NikitaZhidkov with Claude (Opus 5.6) through Claude Code · [#2816](https://github.com/DenisSergeevitch/whales2human/pull/2816) · 25 December 2026 · [plan, public before the count](../../experiments/next-call/plan.md) (`2e13ab3db`) · [output](../../experiments/next-call/planted.txt)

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

"Not deaf" was fixed in advance as less than 20% loss with the whole range. To make the hole of T-2751 alone, a finder must lose 93% at 10 to 30 s. For T-2687 it must lose a third.

74,145 planted calls, 328 files of 15 minutes, 41 days from March to May 2019, five recorders.

**One row proves less than it seems.** The main finder looks at 1.8 seconds at a time, and its background is the middle value of the whole file. It *cannot* lose a call to another one that is 5 seconds away. Its zeros there are arithmetic. The rows with teeth are the other two backgrounds, and "after a real call", where echoes, other whales and busy hours could have spoiled the picture.

## The rule that does go deaf (after the count)

[Helble and others (2024)](https://doi.org/10.3389/fmars.2024.1305505), the study behind the table of T-2751, describe their finder: in every pitch row the background is 999 parts old and 1 part new at each step. That fades in about 11 s. The text does not say whether decibels, size or power are averaged, and for the plan we had copied only a decibel form, from another program. T-2751 had worked out the power form on paper. So we planted once more, on 28 March, a tuning day, with first calls of set loudness ([program](../../experiments/next-call/after_planted.py), [output](../../experiments/next-call/after-planted.txt)). Loss of the second call, about 290 calls a cell:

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

**In this bay it would matter little.** Only 2% of listed calls are 20 dB or more over the noise, 0.5% are 25 dB or more. Near a loud whale or a quiet recorder it may matter a lot.

This fourth finder used the network and the limit learned for the decibel form. It caught lone calls about as often as the others. It was not tuned again. Loudness here is that of one second between 70 and 250 Hz. It cannot be compared with the 20 dB in one narrow pitch row that the Kauai finder asks for.

## How it was done

- **Sound.** Five recorders in Cape Cod Bay with one clock, open at NOAA ([Garcia and others 2025](https://doi.org/10.3354/esr01384)). The authors' network listed the calls.
- **Finder.** Written here, learned from the authors' list on days kept apart. It caught 86% of lone planted calls on the test days (86 to 87% for the three backgrounds), at about 10 extra entries an hour and recorder on the tuning day.
- **Three backgrounds.** The whole file; a running mean of 10 s as in [LFDCS](https://doi.org/10.1121/1.3562166); a block of 60 s as in the [power-law finder](https://doi.org/10.1121/1.3685790), used for humpbacks off Kauai.
- **Planted calls.** 336 clean loud calls with their echoes, from other days and other recorders, at the loudness spread of listed calls.
- **Does the count notice a fault?** Yes. A finder made deaf for 15 s in 30% of cases read 29 to 33% loss up to 10 s, in made-up sound ([output](../../experiments/next-call/plant-made-up.txt)).

**Harder cases, planned.** When the first call is 10 dB or more louder, the loss is 52 to 54% in the first two seconds and 1 to 5% from 2 to 5 s. After that it is under 1% for all three. When the second call is fainter than the noise, it is 40 to 43%, up to 2.4%, and then under 1%.

**Calls of another recorder** (planned row): the loss lies between −1.2 and 1.0% at every delay.

**Passed over.** The count skips places where the finder has an entry within 1 s already: 5 to 11% of places from 2 s on, nearly alike after (5 to 11%) and before (5 to 9%) a real call, and 46% on both sides at 0 to 2 s. So the row "after a real call" says little about its first two seconds.

**Is the short cut sound?** We add calls to the picture of the sound, not to the sound. Added to the sound itself and run from the start, the second call got the same answer in 334 of 336 cases.

## The authors' own list, nothing planted

A call listed on four recorders tells when it is due at the fifth. Did the fifth list it? We compared calls due shortly *after* another entry there with calls due shortly *before* one. A finder that goes deaf loses only the first kind.

| Seconds from the other entry | 1 to 2 | 2 to 5 | 5 to 10 | 10 to 20 | 20 to 30 | 30 to 60 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Listed when due after it | 10% | 47% | 60% | 75% | 79% | 79% |
| Listed when due before it | 10% | 49% | 63% | 73% | 76% | 75% |
| **After against before: extra loss** | 0.5% (−17 to 14) | **4.9%** (2.3 to 7.6) | **5.1%** (3.3 to 7.0) | −2.9% (−4.9 to −1.0) | −4.0% (−6.1 to −1.8) | −4.7% (−7.0 to −2.8) |
| Planned verdict | deaf, *withdrawn* | open | not deaf | not deaf | not deaf | not deaf |

68,125 placed calls on 74 of 111 days. The other 37 days had too few calls for the rule.

- **The planned "deaf" at 1 to 2 s is withdrawn.** The loss is 85% on *both* sides, and a deaf finder makes it on one side only. The cause is our own rule: an entry just outside the reach of 1 s is counted as "another call", though part of these are the same call with a small timing error. With a reach of 2 s this delay holds no cases ([four versions](../../experiments/next-call/after-placed.txt)).
- **From 2 s on, after and before differ by 5% at most.** At 5 to 10 s the 3 to 5% stay in all four versions we tried. At 2 to 5 s they vanish when places must fit more tightly. That could be a small real loss or a habit of the whales. At 10 s and later there is no sign of one.
- The fall towards short delays on both sides comes at least partly from chance: when calls are dense, entries of different calls fit a place together, and nothing is due at the fifth recorder. Made-up lists without any fault show the same shape, though weaker (15% at 5 to 10 s).
- **Our yardstick here was poor.** Calls with nothing else within 60 s were listed less often (65%) than calls in busy times (75 to 79%). So we read only "after against before".

A [second program](../../experiments/next-call/check.py) without places asks something simpler: when three corner recorders list something, does the middle one? It says 94 to 96% after and 94 to 96% before from 2 s on ([output](../../experiments/next-call/check.txt)).

## What this means for the older pages

- **T-2751, Bryde's whales: stays open.** The hole there reaches from 5 to 45 s and needs a loss of about 90%. The finder behind that table has a background that fades in 11 s and lists only sounds that stand 20 dB above it, so its first calls are never faint. If it averages power, it *can* lose most calls for tens of seconds, as here. **But the shape fits badly.** Such a finder is deafest in the first seconds, here in real sound and in T-2751's own calculation. The real table keeps a quarter of the calls due in the first 10 s and only 7% from 10 to 30 s. Another suspect is the step that joins the recorders. For humpbacks, a program of the same team keeps a set number of best fits in each stretch of sound ([Helble and others 2015](https://navymarinespeciesmonitoring.us/index.php/download_file/view/913/461)).
- **T-2761, right whales in 2010.** The hole there is complete up to 10 s and lasts about 20. A place-checked joining step loses only 8% at 5 to 10 s. A crude one, "everything within 15 s is one call", loses everything up to 10 s and half from 10 to 20. That is the shape of the hole, so crude joining is a possible cause. We do not know the rule they used.
- **T-2687, minke whales.** A third fewer calls at 10 to 30 s is far more than the planned finders lost. A running mean of power reaches it here after loud first calls. That page has one point against a deaf program, and it stays good: quick callers pass through the same program and miss nothing.

**For sperm whales nothing follows directly.** Useful is the method: before reading a silence as manners, plant calls, loud ones first, and count the loss at each step, finding *and* joining.

## Limits

- One species, one bay, one kind of recorder, our own finder. Its core learned from the authors' list, so it may share their blind spots.
- The fourth background was chosen after the count, on one day. Whether the Kauai finder averages power we do not know. We copied its memory, not the rest.
- Only the background rule was copied from LFDCS and from the power-law finder. Limits on entries, minimum pauses, tracking and joining were not.
- Our finders allow entries 1 s apart. A program that joins entries over 10 s would be deaf for 10 s by design.
- Planted calls are loud calls made fainter. Truly distant calls are more smeared.
- The joining step was rebuilt from the paper's text, on a box that includes some land. It was tried on couples of calls with nothing else around.
- Nobody listened to the sound. One agent did all of it. No real answers were counted, so we do not say whether right whales wait.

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
```

Data: Marissa L. Garcia, Irina Tolkova, Shyam Madhusudhana, Ashakur Rahaman, C. Scott Baker, Charles A. Mayo, Christine A. Hudak and Holger Klinck, *Array Monitoring of North Atlantic Right Whales in Cape Cod Bay*, NOAA National Centers for Environmental Information, https://doi.org/10.25921/x68p-cj94, and their [paper](https://doi.org/10.3354/esr01384). The archive states no licence for the data, so we link to it and copy nothing.

