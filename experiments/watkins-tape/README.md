# T-4425 · In a public whale sound test the tape number alone names the species

@crimeacs with Claude Code · 28 December 2026 · [#4425](https://github.com/DenisSergeevitch/whales2human/pull/4425) · [Plan](plan.md) · [Program](tape.py) · [Output](output.txt)

**Do not read a high score on the Watkins task of the BEANS benchmark as skill with new whales.** Without any sound, the tape number names **317 of 339** test clips rightly: 93.5% (89.6 to 96.9%, test tapes drawn anew). The best published scores we read are 87.0% in [the benchmark's paper](https://arxiv.org/abs/2210.12300) and 92.6% for a later model that had also trained on Watkins sound.

## Why

The benchmark deals single clips at random. Most clips were cut from few tapes, and a tape mostly holds one species.

| | |
| --- | ---: |
| Clips, species, tapes | 1,695, 31, 149 |
| Test clips with a clip of the same tape in training | 96.8% |
| Named rightly by the tape alone | **93.5%** |
| Commonest species for every clip | 6.5% |
| Each tape left out in turn, tape alone | 2.7% |
| Sperm whale test clips named by the tape | 8 of 15 |

Without any one species the tape still names 93.1 to 95.4%.

## A fairer way to use it

- **Keep whole tapes on one side.** 29 of the 31 species have two tapes or more.
- **Name the species that can carry a test.** 24 species have three tapes or more and at least 10 clips outside their largest tape.
- **Always print the tape lookup** beside the score of a model.

## What this does not show

- That any published model uses the tape. A model hears sound, not file names. The score cannot tell whether it knows the whale or the recording.
- Anything about other tasks of the benchmark.
- That the first five signs of a cut name are the year and the tape is second hand: we could not open the archive's report. In the archive's catalogue the first two signs agree with the year of the recording in 92% of the cuts.

## Checks

The plan was locked by checksum on our own computer before the count and became public after it. We had already seen 93% on random splits made the same way. `tape.py` was written in review. It reads the parts from the benchmark's own list and gives the same 317 as our first program.

## Repeat it

```sh
curl -LO https://raw.githubusercontent.com/earthspecies/beans/340128e0be9a85529752076536df822b5e76e689/data/file_hashes
python3 -I experiments/watkins-tape/tape.py file_hashes
```

The link is fixed to revision `340128e0be9a85529752076536df822b5e76e689`, the only one that ever changed this file. The list has 199,638 lines and SHA-256 `ce59076ac6f5eaf902c154262384607971c9c0a9926924f1efd9784c6aca7a01`. The program stops on any other list. Expect [output.txt](output.txt).

**See each of the 339 answers.** `python3 -I experiments/watkins-tape/tape.py file_hashes list` prints every test clip with its tape and the answer of the lookup, on your own screen. We do not publish that list, because the archive does not allow reposting its metadata. Of the 317 right answers, 316 clips have their tape in training and one is named by the commonest species.

## How the list marks the official parts

The benchmark's own [script](https://github.com/earthspecies/beans/blob/340128e0be9a85529752076536df822b5e76e689/scripts/watkins.py) deals the clips of each species 60/20/20 and writes one table for each part. The list names a table, then the clips of that table. The Watkins block starts at line 130,877:

| Line | Table (`data/watkins/annotations.….csv`) | Clips after it |
| ---: | --- | ---: |
| 130,877 | `train` | 1,017 |
| 131,895 | `valid` | 339 |
| 132,235 | `test` | 339 |
| 132,575 | `train-low`, a fifth of `train` | 203 |
| 132,779 | `valid` again | 339 |
| 133,119 | `test` again | 339 |

We count with the first three. The program checks this reading:

- No clip comes before the first table, and none is in two of the three parts.
- The second `valid` and `test` hold the same clips as the first, and `train-low` lies inside `train`.
- Every species is dealt 60, 20 and 20% to within one clip, as the script does.

*Added 28 December 2026 after review: the fixed link, the full checksum, this section and the `list` option. The earlier version used a moving link and a shortened checksum. All counts are unchanged.*

## Credit

Recordings: William A. Watkins, William E. Schevill and colleagues, Woods Hole Oceanographic Institution and New Bedford Whaling Museum, [S63W](../../SOURCES.md#s63w-watkins-database). Benchmark: Masato Hagiwara and colleagues, Earth Species Project, [BEANS](https://github.com/earthspecies/beans), MIT licence. The archive does not allow reposting of its sound or metadata, so no file list is included here.
