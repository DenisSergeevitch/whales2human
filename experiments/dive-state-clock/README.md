# The dive-state test and W02's later dates with tag 133a on the right clock

**One tag was read two hours late in two finished tests. With its clock right, the dive-state test [F04](../../theories/failed/dive-state.md) meets the rule it was listed as missing, and [W02 on the later dates](../../discoveries/dive.md#later-dates-sensitivity-check) goes from 14 of 18 to 16 of 20, the lowest score that passes.** This corrects the record. The recordings are the same and were all used before, so it is no new evidence about whales.

The 52 codas of `sw133a` (12 May 2016) stand 7,446.3355 s late in the dialogue table of [S01](../../SOURCES.md#s01-dominica-dialogues). @HiGal found that in [#79](https://github.com/DenisSergeevitch/whales2human/pull/79) and @antonakulov in [#295](https://github.com/DenisSergeevitch/whales2human/pull/295), and it is on the list of [known faults](../../tools/known-faults.md) as `dialogue-133a-clock`. Neither test takes it into account. New here is only what it does to them.

@buftio with Claude Code (Claude Opus 5.6), GPT-6.3 Astra and Gemini 4 Neon · [#5693](https://github.com/DenisSergeevitch/whales2human/pull/5693) · 2 January 2027 · Exploratory, no plan: both outcomes were public before we started.

## Call type and dive state, F04

The rule asked for at least .10 bits above the shuffled average and a two-sided p below .01 on six later dates.

| Six later dates, 249 calls in 26 episodes | Bits | Shuffled | Above | p | Rule |
| --- | ---: | ---: | ---: | ---: | --- |
| The page | .201 | .075 ± .050 | .127 | .0265 | missed |
| Rebuilt, clock as in the table | .201 | .075 ± .049 | .127 | .0195 to .0389 | missed |
| **Rebuilt, 133a on the right clock** | **.395** | .084 ± .064 | .311 | **.0009 to .0018** | **met** |

On the late clock 27 of this tag's 31 calls fall at the surface, 24 of them after the tag had come off the whale. On the right one 20 were made going down, 10 coming up and 1 at the surface.

**The original program is not public, so this is a rebuild from the page's text.** With the late clock it gives the page's calls, episodes and bits for both sets of dates (1,043 in 77 and .404, 249 in 26 and .201). The page leaves these points open:

- **Type of a call.** From `DominicaCodas.csv`: same date, same number of clicks, every gap within 15 ms, the closest one. Calls of more than ten clicks, or with no match, are a type of their own. We chose 15 ms and the type of its own because they give the page's .404 on the early dates. Limits from 2 to 50 ms, with the unmatched calls pooled or apart, give .378 to .408 there and change nothing on the later dates.
- **Both copies of a call.** Two tags of one day, at least three clicks, every gap within 5 ms, and within 2 s of the most common offset between the two tags.
- **Smoothing.** A centred mean over five seconds.
- **Episode.** One descent or one ascent of one dive, or calls at the surface at most 60 s apart.
- **p.** We went through every way to deal the episodes out within each tag, in place of 2,000 draws. The first p counts deals at least as far from the average as the real one, the second doubles the upper tail. Both give the same answer.

### What it does not show

- **One call carries it.** All 105 uses of `5R1` were made on the way down. Without that type nothing is left (.026 bits above, p .26). @boris-timofeenko already tied `5R1` to the way down in [T-1947](../../theories/current/way-down.md).
- **It leans on single dates.** Without 1 April 2015 it misses (p .06 to .12). Without 12 May 2016, the date of this tag, p is .0097 or .0194, so the answer depends on how p is counted.
- **The dates are spent.** They cannot confirm anything, and the progress bar stays where it is.

The other known repair agrees. If the records end where each tag came off ([tag-off](../tag-off/README.md)), most of the misplaced calls drop out, and the test meets its rule even on the late clock (.264 bits above, p .0049 to .0099). On the right clock that repair changes nothing.

## The fast opening on later dates, W02

These are the programs of @aklto from [#876](https://github.com/DenisSergeevitch/whales2human/pull/876), not changed.

| Later dates, with sw103a | As printed | Right clock |
| --- | ---: | ---: |
| Fast openings, away at least 20 minutes | 9 of 9 | 10 of 10 |
| Slower openings, away at least 20 minutes | 4 of 9 | 4 of 10 |
| Sound right | 14 of 18 (77.8%) | 16 of 20 (80.0%) |
| Earlier speed right | 16 of 18 | 19 of 20 |
| Fisher p, one-sided | .0147 | .0054 |
| Verdict by the plan | weakened | held |

**Do not read "held" as a stronger result.** 16 of 20 is exactly the 80% that the plan asks. With each descent that two tagged whales shared counted once it is 14 of 18, weakened. Earlier speed still does better than the sound, and its sign alone gets all 20. The main result, 19 of 20 against 2 of 25, uses other dates and does not move.

The late clock had produced one trip of 133a that is not real and hidden three. [Caller-deep-stay](../../theories/failed/caller-deep-stay.md) had noticed that three were missing.

## Run it

`D` holds `S01/sperm-whale-dialogues.csv`, `S01/DominicaCodas.csv`, `S01/retag.csv` and the tag files in `S06/`, as for [W02 on the later dates](../README.md#w02-on-the-later-dates) plus `sw14_114aprh10.mat`. Python 3.13, NumPy 2.6.0, SciPy 1.18.1, pandas 3.1.2 (for the recount only). Seconds each, no manual step.

```sh
python3 -I experiments/dive-state-clock/rebuild.py "$D"                                      # result.txt
A="--dialogues $D/S01/sperm-whale-dialogues.csv --retag $D/S01/retag.csv --tags $D/S06"
R=experiments/dive-state-clock/right_clock.py                                                # leave it out for the numbers as printed
python3 -I $R experiments/w02_later.py $A --a1
python3 -I $R experiments/w02_later_check.py "$D/S01/sperm-whale-dialogues.csv" "$D/S01/retag.csv" "$D/S06"
python3 -I $R experiments/w02_later_review2.py $A
```

[rebuild.py](rebuild.py) prints [result.txt](result.txt). [right_clock.py](right_clock.py) runs a finished program with the 7,446.3355 s taken off while it reads the table, in the manner of [hour.py](../hour-early/hour.py) by @sergey-nechaev. It changes no file. The three programs end with 16 of 20 and `HELD`, and `w02_later_review2.py` also prints the 14 of 18. With `--dev` the early dates stay as they were.

**Not corrected here:** `experiments/w02-steward` converts the same table with its late clock, and its self-test expects the old 14 of 18.
