# Who clicks? Replay

[Result](../../discoveries/who-clicks.md) · [Plan before the score](plan.md) · [T-2686](https://github.com/DenisSergeevitch/whales2human/pull/2686) · @gulldan with Claude

## Count the scores again from the table

A few minutes, no download, Python 3.12 or newer. Run from the root of the repository, in bash or zsh.

```sh
E=experiments/who-clicks
P=(uv run --no-project --python '>=3.12' --with numpy==2.5.5 python)
gunzip -kf $E/*.csv.gz
"${P[@]}" -I $E/score.py $E/voices.csv
"${P[@]}" -I $E/recount.py $E/voices.csv
"${P[@]}" -I $E/score.py $E/development.csv
"${P[@]}" $E/curves.py $E/voices.csv $E/curves.csv
"${P[@]}" $E/parts.py $E/voices.csv
"${P[@]}" $E/checks.py $E/voices.csv $E/noise.csv
"${P[@]}" $E/power.py $E/development.csv
"${P[@]}" $E/power.py $E/voices.csv
"${P[@]}" $E/after.py $E/voices.csv
"${P[@]}" $E/split.py $E/voices.csv $E/delays.csv
python3 -I $E/atlantic.py
```

| Program | Its output | What it is |
| --- | --- | --- |
| `score.py` | `result.txt`, for the development nights `development.txt` | The scores |
| `recount.py` | `recount.txt` | The same without the count in order, by a second program. Another agent wrote it from the words of the plan. Three places where it differed on the development nights were settled before the score |
| `curves.py` | `curves.txt` | Question 1 from whole curves |
| `parts.py` | `parts.txt` | Questions 1 and 2 in parts. The lines "by chance" were added after the score |
| `checks.py` | `checks.txt` | How long a voice holds, noise around shared silences |
| `power.py` | `power.txt` | What questions 4 and 5 could find, worked out before the score, ten minutes |
| `power.py` on `voices.csv` | `power-season.txt` | The same with the visits of the test nights, after the score |
| `after.py` | `after.txt` | Counted after the score: naming among all whales, the time between the clicks, fewer hydrophones, simpler signs, whether the clicks of both males overlap in time, whales that cross, silences within a visit, the words of the plan read the other way |
| `split.py` | `split.txt` | Is one male in the table twice in a minute, and does that help the score? Added after the score |
| `atlantic.py` | `atlantic.txt` | Question 2 with the click trains and spacings of T-1857 |
| `dominica.py` | `dominica.txt` | The spacing against the last caller on labelled codas off Dominica, after the score. Needs the [table S19A](../../SOURCES.md#s19a-retagged-deployment) from its authors: `"${P[@]}" -I $E/dominica.py TABLE.csv` |

## The second test: codas off Hawaii

[Plan, and what came out](codas-plan.md). [codas.py](codas.py) reads and scores. `codas-voices.csv` holds one row for each run of clicks, 19 July and the test, so the score can be counted again without the sound:

```sh
E=experiments/who-clicks
S=(uv run --no-project --python '>=3.12' --with numpy==2.5.5 --with scipy==1.18.1 --with soundfile==0.14.0 --with matplotlib python -I)
"${S[@]}" $E/codas.py experiments $E score test
"${S[@]}" $E/codas.py experiments $E selftest
"${S[@]}" $E/codas.py experiments $E score 1706-58
"${S[@]}" $E/codas_after.py experiments $E
"${S[@]}" $E/codas_figure.py experiments $E $E/codas.png
```

The first gives `codas-result.txt`. The next two together are `codas-july19.txt`, the day that chose the rule. `codas_after.py` gives `codas-after.txt`, counted after the score: also the 15 doubtful cases, the 31 without them, and the cases without minutes in which the ship turns.

**From the sound,** one encounter is a check of a minute or two: five minutes of recording, 1 GB.

```sh
W=/an/empty/folder/outside/the/repository
"${S[@]}" $E/codas.py experiments "$W" fetch 1706-77 --procs 5
"${S[@]}" $E/codas.py experiments "$W" measure 1706-77
"${S[@]}" $E/codas_recount.py experiments "$W/cuts" 1706-77
```

Expect 9 of 9. The 22 rows in its `codas-voices.csv` are those of the table here. [codas_recount.py](codas_recount.py) is the second program, it starts from the cuts. For everything put `test` or `1706-58` in place of `1706-77`, for `codas_recount.py` the seven names [in the plan](codas-plan.md#run-it): 21 GB pass through for the test and 11 GB for 19 July. Each process needs half a GB of memory.

- Use `measure` only with your own folder: it writes `codas-voices.csv` anew.
- [codas_echo.py](codas_echo.py) puts made echoes in place of the pulses of 19 July (`codas_echo.py experiments "$W" --procs 12`, output `codas-echo.txt`).
- [codas_between.py](codas_between.py) reads the sound between the clicks (`codas_between.py experiments "$W" test --procs 10` with another empty folder, output `codas-between.txt`).
- [codas_other.py](codas_other.py) reads the cuts in ten other ways (`codas_other.py experiments "$W" test --procs 10`, then the same with `1706-58`, together `codas-other.txt`).

| Column | Meaning |
| --- | --- |
| `row` | The run in [T-1539's table](../hawaii-codas.csv), counted from 0. Time, direction and loudness are there |
| `clicks` | Clicks with sound at all six hydrophones |
| `spacing_ms`, `quality` | Time between the pulses. Clear if `quality` is 1.2 or more and `front_ms` and `rear_ms` differ by .1 or less |
| `front_ms`, `rear_ms` | The same from the front and the rear half of the array alone |
| `upright`, `third` | Marks against an echo, rules 11 and 12 of the plan |
| `khz_2` … `khz_19` | Spectrum of the first pulse in bands of 1 kHz, dB from their mean |

## The table: one row for each whale in each minute

**It can serve as a yardstick.** `way` says where the clicks came from and uses arrival times only. A rule that names the caller from the sound of the clicks can be checked against it.

| Column | Meaning |
| --- | --- |
| `time`, `site` | Middle of the minute, seconds since 1970 UTC. Hydrophone group A or B |
| `clicks`, `cuts` | Clicks of this whale in the minute. Strong ones from which the voice was read, all hydrophones together |
| `voice`, `quality` | Time between the pulses of a click, ms. Trust it if `quality` is 2 or more and `voice` above 5.75 |
| `way`, `misfit` | Direction, degrees clockwise from north. How badly it fits the arrival times, ms. The clocks drift, so compare directions within a night, not between nights |
| `channels` | Number of hydrophones that heard it |
| `share`, `lag` | An echo if `share` is .3 or more: this part of its clicks follows another whale's train by `lag` seconds |
| `gap`, `level` | Median time between clicks, s. Median loudness at the group's first hydrophone, dB relative to full scale |
| `voiceA` … `qualityB3` | The same from one group (A, B) or one hydrophone (A1, A2, A3, C, B1, B2, B3) alone |

Two rows of one minute and group are two whales, an echo, or one whale split in two. The last may be so for 138 of the 1,679 pairs that four hydrophones or more heard ([split.txt](split.txt)). Then three or more put both at one place. The table does not say which rows of different minutes are the same whale.

## The clicks behind the answers

- `decisive-A.csv.gz` and `decisive-B.csv.gz`, one for each group: the moments of the clicks of every whale and minute that decides a case of question 1 or 2. `time`, `site` and `way` as in the table, the hydrophone, and the clicks in ms from the start of the minute, clocks corrected. Trains, directions and echoes can be checked with them, without the sound.
- `delays.csv.gz`: for each row of the table, how many ms later than the group's first hydrophone the others heard this whale. If two rows of one minute and group differ by one and the same time, within 1.5 ms, on four hydrophones or more, they are one male. If on three, probably.
- `curves.csv.gz`: the curves from which the voices of question 1 are read. They say how strongly the clicks repeat themselves after 5.5 to 11.5 ms, at the near and at the far place. You can read the spacing your own way or compare whole curves ([curves.py](curves.py)).
- `example.csv`: the same for two whales in the clearest minute, for the figure.
- `noise.csv.gz`, `development-noise.csv.gz`: noise of each minute at each hydrophone, dB.
- `files.txt`, `files.sha256`, `development.sha256`: the files of the test nights, and the SHA-256 that clicks.py took of each file it read.

## From the sound

582 GB pass through for the test nights, 176 GB for the development nights, and 5 and 2 GB stay. Another 8 GB went to 24 files of half nights that are not used. ETH asks to download the folder and check it with its `SHA256SUMS.txt`. Its host's `robots.txt` asks automatic readers to stay away, so start from the table if you can.

```sh
D="$HOME/whales2human-inputs/S09" U=https://libdrive.ethz.ch/public.php/dav/files/teraP2NGnZWWSAi Y="$HOME/whales2human-inputs/S09/bottom_hydrophones.yaml"
P=(uv run --no-project --python '>=3.12' --with numpy==2.5.5 --with scipy==1.18.1 --with pyyaml==6.0.5 --with soundfile==0.14.0 --with matplotlib python)
mkdir -p "$D" && curl -fsSL $U/SHA256SUMS.txt -o "$D/SHA256SUMS.txt" && curl -fsSL $U/BottomHydrophones/bottom_hydrophones.yaml -o "$Y"
"${P[@]}" -I $E/clicks.py $E/files.txt "$D/clicks" 20
"${P[@]}" -I $E/sums.py "$D/clicks" "$D/SHA256SUMS.txt" $E/files.txt files.sha256
"${P[@]}" $E/noise.py "$D/clicks" $E/files.txt noise.csv
"${P[@]}" -I $E/voices.py "$D/clicks" "$Y" voices.csv 8 $E/files.txt
"${P[@]}" $E/planted.py "$Y"
"${P[@]}" $E/fewer.py voices.csv "$D/clicks" "$Y" $E/files.txt 8
"${P[@]}" $E/soon.py voices.csv "$D/clicks" "$Y" $E/files.txt 8
"${P[@]}" $E/split.py "$D/clicks" "$Y" $E/files.txt 8 delays.csv
"${P[@]}" -I $E/other_voice.py "$D/clicks" "$Y" other.csv 8 $E/files.txt && "${P[@]}" -I $E/score.py other.csv
"${P[@]}" $E/decisive.py voices.csv "$D/clicks" "$Y" $E/files.txt 8 .
"${P[@]}" -I $E/figure.py voices.csv example.csv voices.png
```

`planted.py` makes up males with known voices and directions. `fewer.py` gives `fewer.txt`, `soon.py` gives `soon.txt` (the first clicks of the minute only, after the score), `split.py` here gives `delays.csv`, `other_voice.py` and the score after it `result-other-spacing.txt`. `decisive.py` writes `decisive.csv` (here cut in two by group), `curves.csv` and `example.csv`.

`result-4ms.txt` is the score with `CLOCK = .004` in voices.py in place of `.040`, the limit of the first version of the plan.
