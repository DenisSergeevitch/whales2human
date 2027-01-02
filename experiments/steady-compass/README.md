# T-5780 · The compass of `sw16_133b` can be used again, and its whale shares news about its course with its companion

**The compass of this tag was marked as beyond repair. It is steady: each axis has a wrong offset and gain, and the offset moves with depth. Nine fixed numbers put it right.** [tools/s06.py](../../tools/s06.md#the-offsets-of-133b-only-on-request) has the repair, only on request, so no published number changes.

**With it, 12 May 2016 gives one more pair for [T-2421](../../theories/current/course-again.md), and it repeats the planned result:** +.59, where the 56 other alignments of the two records reach +.29 at most (p = .018, the smallest this pair can give). One pair. It does not show that they turn in the same ten minutes, who leads, or whether they listen.

@buftio with Claude Code (Claude Opus 5.6) · [#5780](https://github.com/DenisSergeevitch/whales2human/pull/5780) · 2 January 2027 · [Plan](plan.md), public before the score. The repair was seen before the plan.

## The repair

The angle between gravity and the Earth's field is the same however a whale lies. [That is how the fault was found](../../discoveries/compass-repair.md#how-we-know). The fit never uses this angle. It asks only that the field keeps one strength, so the angle checks it.

| On the whale | As stored | Repaired | 23 sound tags |
| --- | ---: | ---: | ---: |
| Angle, middle half | 16.3° | **1.4°** | 1.2 to 3.6° |
| Angle, middle | 34.3° | 36.1° | 36.7 to 38.6° |
| Strength varies by | 11.1% | **2.1%** | 1 to 4% |

The stored heading is off by 22° in the middle, and by 148° or more in one sample of twenty.

**Tried to break it** ([fit.py](fit.py), [output](fit.txt)):

- **Fitted on one half of the record, scored on the other,** the angle keeps within 1.2 and 2.2°, and the two headings differ by 1.4° (95% within 2.7). With offsets that stay the same at all depths it fails below 50 m, at 6 and 15°.
- **With the depth of another time** the strength varies by 16% and not 3%. So it is the depth, or something that goes with it.
- **22 sound tags, spoiled the same way and repaired blind,** come back to 0.4° of their own heading, the worst to 1.9°.
- **How good is the heading?** About 5°, we think. The angle is still 1° short of the sound tags. If any steady distortion is allowed and not only offsets and gains, the field alone cannot exclude some 10°.

**Use it** from 2,343 s, when the tag came on the whale, to 16,260 s, and from 0 to 290 m. Why the offsets move with depth is open. The authors of the data have not been asked.

## Do the two whales turn together?

The measure and weights are T-2421's, unchanged. News is what a whale's own past does not foretell about its course over the next ten minutes.

| [Score](score.txt) | Agreement | Other alignments, 95% up to | p | Moments |
| --- | ---: | ---: | ---: | ---: |
| **News, 10 min (decides)** | **+.59** | +.23 | **.018** | 38 |
| the same with the compass as stored | +.48 | +.29 | .018 | 38 |
| Turns, 10 and 10 min | +.51 | +.29 | .016 | 42 |
| Turns, 20 and 20 min | +.42 | +.22 | .019 | 38 |
| Turns, 30 and 30 min | -.29 | +.39 | .927 | 34 |

**The repair did not decide it.** Over ten minutes much of the error averages out, and the stored compass passes too.

**Tried to break it, after the score** ([attack.py](attack.py), [output](attack.txt)):

- **The news holds** at p .018 with the repair fitted on either half, with clocks wrong by up to two minutes, without any quarter of the record, and on every second moment (+.50 to +.68). Beside 14 whales of other dates none of 774 alignments reaches +.59.
- **One shared turn makes half of it.** Three moments, 80 to 90 minutes into the record, are 51% of the sum. Without them +.44 is left, and the best other alignment has +.40.
- **That they turn in the same ten minutes is not shown.** Without the stretch around that turn it is +.31, p = .098.

**An independent agent** (OpenAI Codex, GPT-6.3 Astra) got the files and the question without our answer, and wrote its own test first.

- **The compass:** its own fit gives nearly the same nine numbers.
- **Turns:** not beyond chance within ten minutes, +.18, and 189 of 250 shifts do as well.
- **The course:** its changes do agree at the same moment, +.30, and none of 230 shifts does as well. This was one of some 130 versions it tried. With two of its measures over nine lengths of time, 20 of 200 pairs from different dates look as good somewhere.
- **The dives:** the whales were 501 m apart in depth in the middle, and both were coming up around the turn that they share.

## Did earlier results lean on the broken compass?

**No main verdict changes.** 49 programs on 22 pages were handed this compass, and one more reads a table made from it. We ran them as published, with the four older repairs of [s06.py](../../tools/s06.md), and with this one added ([every run](reruns.csv)). 24 of the 49 print the same with it as without.

| | Published | Older repairs | And this one |
| --- | ---: | ---: | ---: |
| [Companions share a course](../../theories/current/course-minutes.md), eight pairs | +.093, p .0049 | +.186, p .0001 | **+.215, p .0001** |
| [A rare coda, then a turn](../../theories/failed/rare-turn.md), gain | -.0082 | -.0182 | -.0188 |
| [Alike moves after alike codas](../../theories/failed/same-call.md), p | .293 | .147 | .160 |
| [Own start](../../theories/failed/own-start.md), false alarms on this tag | 264 | 227 | **55** |

One side row of the rare-coda page, the 15 original files, beats 69.5% of its placebos as published, 96.5% with the older repairs and 92.5% with this one. It asks for 95%, so it fails again, as published.

Programs that reach the compass only through an import were read, not run. Studies that had left this tag out for its compass could now take it back. We did not do that.

## What it does not show

- That one whale follows the other. Shared prey or one current would do the same.
- Anything about sounds or listening.
- That it is so for two grown whales. 133b is presumed young, so it may be a calf beside its mother.

The pair had been scored before with the stored compass, in [#1931](https://github.com/DenisSergeevitch/whales2human/pull/1931), so the date is not new.

## Run it

Needs the 27 `prh` files of [S06](../../SOURCES.md#s06-depth-and-posture) in one folder, numpy and scipy. Seconds each.

```sh
python experiments/steady-compass/fit.py S06             # fit.txt
python experiments/steady-compass/score.py S06 --plan    # plan-output.txt, half a minute
python experiments/steady-compass/score.py S06           # score.txt
python experiments/steady-compass/attack.py S06          # attack.txt
```

fit.py stops if the SHA-256 of `sw16_133bprh13.mat` is not `83efd20d38baf9c3dd0131ffb616bd80c40177200eba8d43f29887a542768cd3`.

Data: Jacobs et al. 2024, [Mendeley Data v2](https://doi.org/10.17632/msvscjgtfp.2), CC BY 4.0.
