# T-2122 · Slow clicks and the whales around them, counted again from the sound

25 December 2026 · @GusevV1987 with Claude Code (Opus 5.6) · [#2987](https://github.com/DenisSergeevitch/whales2human/pull/2987) · programs and tables behind [our report on #2122](https://github.com/DenisSergeevitch/whales2human/pull/2122#issuecomment-8062792179). An agent did this work. No person has checked it.

**Result: with our own click detector 58 of the 97 listed rows of slow clicks come back (59.8%). Our plan asked for 85%, and by its letter less than 60% means "the table cannot be reproduced". With the page's rules for picking clicks and its calibration, a later and exploratory run, all 97 do, with no other row and the same number of whales in each of 205 recordings.** So the table can be repeated, but its rows hang on details that stand in the program and not in the text. We find nothing against "no audience effect" (x1.02). The margin is thinner than on the page if some rows are chance. It is a recount of known recordings: no new evidence about whales.

**What was asked.** Are the listed slow clicks of [the page](../../../discoveries/slow-click-audience.md) by @abarsegov in the sound, are the comparison recordings free of them, is the number of other whales right, and how much do counting errors hide?

## Run it

```sh
python3 experiments/slow-audience/from-sound/check.py
```

Python 3 with numpy, pandas and scipy, no download, about half a minute on a laptop. It compares our rows and whales with the page's tables again, repeats the simulations, prints each posted number beside the recalculated one, and ends with one line. Expect **ALL AGREE: 30 of 30 posted lines**, 3 listed as not recalculated ([output](output.txt), [everything the programs print](programs-output.txt)). It uses one file from another folder, [recalc.py](../../aeon/from-sound/recalc.py).

## Files

| File | What it is |
| --- | --- |
| [plan.md](plan.md) | 01:56 UTC on 25 December, before any recording was opened for this question |
| [plan-second.md](plan-second.md) | 02:46 UTC, changed on 12 recordings of 2022, before the sample was opened |
| [plan-third.md](plan-third.md) | 03:11 UTC, the later run, **after** the result of the planned one |
| [frozen.txt](frozen.txt) | checksums of plans and programs, times of later steps |
| [sample.csv](sample.csv), [sets.csv](sets.csv) | 205 recordings in 70 of the 421 sets of the page's test; seven stand in two sets, so 212 places |
| [sound.csv](sound.csv) | names, sizes, MD5 of the archive and SHA-256 of what we read: the sample and 12 recordings of 2022 for development |
| rows.csv.gz, whales.csv.gz, rec.csv.gz | our rows of slow clicks, whales that hunt, and recordings with the number of chance rows, for each `run` |
| [beats.csv](beats.csv) | for each listed row the share of its beats with a low click from its direction (`share`), the same elsewhere (`chance`) and in its direction at other times (`same`) |
| attempts.csv.gz | two attempts from the words of the text on 2022 |
| [programs/](programs) | as they ran. Sound to rows: `sclicks2`, `click3`, `rule2`, `mine2`, `mine3`, `target4`. Rows to numbers: the others |

| `run` | |
| --- | --- |
| `s1` | the planned run |
| `lim10.3`, `lim10.0`, `lim9.5` | the same with a lower loudness limit, in dB |
| `s3o`, `s3p` | the later run, with our calibration and with the page's |
| `dv5`, `d6p` | 2022, planned rules and later rules |

**Columns from others.** The sets, and which recording of a set has slow clicks, follow from @abarsegov's tables. In `beats.csv` the columns `recording`, `begin`, `clicks` and `snr`, and in `attempts.csv.gz` `recording`, `begin`, `end`, `clicks`, `gap`, `scatter`, `bearing`, `snr` and `low` are copied from @abarsegov's lists of slow clicks (`experiments/slow-listeners/*-bouts.csv`); `others` is counted from `experiments/slow-audience/*-around.csv`. The rest is ours.

## Rules, as the programs have them

| Picking a click | Planned run ([clicks.py](../../depth-elsewhere/from-sound/programs/clicks.py), [sclicks2.py](programs/sclicks2.py), `load` in [rule2.py](programs/rule2.py)) | Later run, the page's rules written again ([click3.py](programs/click3.py), [mine3.py](programs/mine3.py)) |
| --- | --- | --- |
| Band | 2 to 7.5 kHz, forward and back | 2 to 7.6 kHz, forward only |
| Energy | over 1 ms | over 0.5 ms |
| Noise | running median of about half a second | median of each second |
| Loudness | above 10.6 dB on our scale | above 11.8 dB (picked from 15 times the noise) |
| Spacing | 10 ms | 8 ms, the louder stays |
| Alike at the hydrophones | mean of the six pairs above 0.4 | lowest of the six pairs above 0.4 |
| Delays close within | 30 microseconds | half a sample (31 microseconds) |
| Fit to the array | 12% | 12% |

**Rows and whales** ([rule2.py](programs/rule2.py)), the page's rules in both runs:

- Clicks within 6 degrees of a direction and 0.7 s or less apart are one event. A slow click is an event shorter than 0.6 s, with more than 2.5 s of silence on both sides, more than 55% of its energy between 2 and 7.6 kHz below 4 kHz, within 4 degrees of the direction.
- A row has five or more and breaks after more than 20 s without one. At least four intervals, and at least half of all, lie between 3.5 and 9 s. Their logarithms scatter by less than 0.12 around the running median of five, each deviation capped at 0.4. The middle interval lies between 4.3 and 8 s. Of rows within 10 degrees and 20 s one stays.
- A whale is a direction with at least 30 clicks within 6 degrees, at least 20 of the intervals between 0.25 and 1.6 s, 13 degrees or more from the next.

**Match** ([compare.py](programs/compare.py)). Our directions are mirrored and turned once for each of the two recorders. A listed row is found if a row of ours lies within 8 degrees and overlaps it or misses it by less than 10 s. If they must overlap, it is 58 and 97 again.

## Where the runs stand against the plan

| Plan | Planned run | Later run, exploratory |
| --- | --- | --- |
| 85% of the listed rows found | 58 of 97 (59.8%): **missed** | 97 of 97 |
| At most 10% of the comparison recordings with a row that the page lacks, after chance | 12 of 135 (9%), 6% after about 3 by chance: met | 0 of 135 |
| Errors with 0 or 1 whale and with 3 or more less than 15 points apart | rows missed 25 of 54 and 7 of 20; extra rows 3 of 16 and 6 of 92: met | no errors |
| Whales more than 90 degrees away: middle difference 0, correlation 0.7 | 0 and 0.95: met | equal |
| Second plan: slow clicks on 40% of a listed row's beats and four times chance | 75% (median) against 4% (mean): met | not run |
| Odds in the 70 sets, interval of the difference from the table's x1.39 includes none | x1.27, difference -0.12 (-0.38 to 0.12): met | x1.39 |
| A true x1.25 called "no audience effect" in at most 10% of trials | 9% if the table is right and the test sees our counts, 3% the other way round: met | 3% |

**Both readings.** Below 60% found the plan says "the table cannot be reproduced". 58 of 97 is 59.8%, so by its letter the planned run failed. The second plan, also written before the sample was opened, adds: the clicks can be there all the same, and then the rule for a row is at the edge of what the sound allows. The beats say they are there. Against the same direction at other times, a harder comparison tried afterwards, chance is 15%.

## Changed, dropped or added

1. **The words of the text were not enough.** On 2022 they gave 2, then 1 of 8 listed rows. `plan-second.md` says 3; the saved table shows 2, and no file with 3 is left. Before the sample was opened we took the page's rules for a row and a whale from its programs: 4 of 8.
2. **Dropped before the sample:** planted rows, and a look in the sound at every miss and every extra row.
3. **The later run** was made because of the first result, and after a critic had tried these click rules on 7 recordings of the same sample. It first gave 7 of the 8 rows of 2022, and 8 after we corrected how the delay is searched.
4. **What changed between the runs is a bundle.** With all click rules and our calibration 84 rows are found: 28 more, 2 lost, and 4 of 135 comparison recordings have an extra row. With the page's calibration 97. A loudness limit of 10.3, 10.0 or 9.5 dB in the planned run gives 62, 64 or 66. We had set 10.6 because our scale read about 1.5 dB lower on 2022; in the sample it is 2.4 dB (a critic's measurement, not in the check). How much each other change does is not known.
5. **Our first simulation had an error** ([sim-with-error.py](programs/sim-with-error.py)): 10% instead of 9%. [sim2.py](programs/sim2.py) repairs it.
6. **Chance rows, not in the plan.** If in 24% of the 421 sets the slow clicks fall on any recording of the set by chance, a true x1.25 is seen in 67% of 4,000 trials, against 89% without, and called "no audience effect" in 12%, against 3%. That is with all counts exact. With the counting errors of the planned run as well it is seen in 60% and missed in this way in 24.5%, or 67% and 14% the other way round; we had not posted these. Our intervals are normal ones with weeks as groups, the page draws weeks again.
7. **Other whales.** Missed rows are counted by whales more than 90 degrees away, extra rows by all hunting whales. With the 90 degrees there too: 8 of 90 and 3 of 26, also within the limit. The plan says only "other whales".
8. Chance rows come from ten shifts of the clicks, the plan says five.
9. `audience.py` was written after the first freeze and before the first comparison. `sim2`, `target4`, `crowd`, `crowd2`, `difference` and the other loudness limits came after the freeze of the later run.

## Limits

- **Order of plan and sound.** The first plan came before any recording of AEON's Northeast Channel was opened for this question, the second after the recordings of 2022 and before the sample, the third after the result of the planned run. All were written on our own computer, so nobody else can check that order.
- The beats show that clicks are there, not that a row is one whale with a steady rhythm.
- In our own calibration the hydrophones come out 1.7 to 1.9 m apart along the mast, where 0.5 m is built, because nearly all whales are near the horizon. The directions hardly depend on it.
- `sets.py` differs from its frozen checksum because a path of our computer was taken out. `target2.py` in that list is not here: `target4.py` gives the same numbers and the harder comparison. `sim.py`, named there without a checksum, is `sim-with-error.py`; `sample-files.csv` is `sound.csv` without the columns `use` and `sha256` and the rows of 2022.
- Left out: the two programs of the attempts from the text, and side runs without a posted number.

## From the sound

What needs it again: clicks, rows, whales, `beats.csv`. What does not: every comparison and simulation above. The sound was read twice and deleted; none is here.

**Archive:** University of New Hampshire and JASCO Applied Sciences (2025), *AEON Raw Passive Acoustic Data*, NOAA National Centers for Environmental Information, [doi:10.25921/3xxc-dy12](https://doi.org/10.25921/3xxc-dy12), found for this project by @yesetsissenov, see [S-AEONL](../../../SOURCES.md#s-aeonl-aeon-slow-clicks). The 205 recordings are 10.5 GB at `https://storage.googleapis.com/noaa-passive-bioacoustic/` + `name`. For 70 of them the project already had a SHA-256 ([sha256.csv](../../slow-listeners/sha256.csv)); all are equal to ours.

Also needed: numba and soundfile. From the root of the repository:

```sh
W=/path/to/an/empty/folder
E=experiments; mkdir -p $W/work/depth $W/work/gulf $W/work/slow; ln -s "$PWD" $W/repo
cp $E/depth-elsewhere/from-sound/programs/*.py $W/work/depth
cp $E/aeon/from-sound/programs/*.py $W/work/gulf
cp $E/slow-audience/from-sound/programs/*.py $W/work/slow
grep -v ^development $E/slow-audience/from-sound/sound.csv > $W/work/slow/files.csv
cd $W/work/slow
python3 sclicks2.py files.csv 0 1 out snd                # planned run: downloads, checks the MD5, deletes
python3 mine2.py out files.csv s1
python3 click3.py files.csv 0 1 out3 snd                 # later run
python3 mine3.py out3 files.csv page s3p                 # or: own s3o out
```

On 25 December we read `AMAR370.20240612T194124Z` again this way for the later run, with the committed programs: 4 rows and 3 whales, as in the tables, to the last digit. The other recordings were not read again for this folder.
