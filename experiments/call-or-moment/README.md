# Replay: does the call tell more than the moment?

[Page](../../discoveries/call-or-moment.md) · [Plan](plan.md) · Output, both faults mended: [blind gates](mended/blind.txt), [trials](mended/trial.txt), [made-up whales](gate1.txt), [first count](mended/count.txt), [fresh calls](mended/fresh.txt), [attempts to break it](mended/attack.txt), [what the independent check asked for](mended/extra.txt), [dates scored before, narrower windows](mended/dates.txt), [without one recorder](mended/site.txt), [each mend alone](mended/alone.txt), [which blocks are out](screen.csv)

**Two readings.** The review of #5746 found two faults ([third part of the plan](plan.md#third-part-two-faults-found-in-the-review)). The programs now run mended, and the page quotes [mended/](mended). The outputs beside this page ([count](count.txt), [fresh](fresh.txt), [attack](attack.txt) and so on) are the first ones, as they were. `AS_FIRST=1` in the environment makes them again.

**Without sound**, in a few seconds, by a program written apart from [score.py](score.py) from the tables on. The tables themselves come from score.py:

```sh
python3 experiments/call-or-moment/replay.py
```

Expect +.094 for the first count, +.100 for the fresh calls and +.080 for all. It starts from two tables: [pool-moments-mended.csv.gz](pool-moments-mended.csv.gz), 13,694 moments of 334 blocks, and [call-moments-mended.csv.gz](call-moments-mended.csv.gz), 160 old and 52 fresh calls. With the word `first` it reads the [first](pool-moments.csv.gz) [tables](call-moments.csv.gz), 431 blocks and 66 fresh calls, and gives +.100, +.098 and +.079. Columns: net way after the moment (`after`), number of ridges (`lines`), a heard ascent, a mark of a call near (`marked`) and the eight numbers from before.

**Every printed number but the made-up whales**, without sound, in about five minutes on four cores. Needs NumPy, SciPy, Numba and SoundFile. [tables/](tables) (3.3 MB, made by [bundle.py](bundle.py), which says what the columns are) holds every echo line with a score of 7 or more, forward and turned round, the clicks and the noise of every half minute and every mark:

```sh
sh experiments/call-or-moment/again.sh
```

Expect sixteen lines that end in "is the same", seven for the first outputs and nine for [mended/](mended). Only [gate1.txt](gate1.txt) cannot be had this way, its made-up whales are added to the sound.

**Do the tables come from the sound?** [sample.csv](sample.csv) names 18 recordings of six units drawn by lot, with SHA-256: one with a mark that both readers took, one with a mark that both struck out, two without a mark of a call, an old call known before T-4386 and a new one. This fetches them again (23 GB, four minutes on four cores, nothing kept), makes lines and marks anew and compares all of them. [We got](sample.txt) "all the same" six times:

```sh
python3 experiments/call-or-moment/sample.py check FOLDER     # an empty folder outside the repository
```

[recordings.csv.gz](recordings.csv.gz) lists every recording with size and MD5 as read, equal to the archive's own list. 19 more were read to try the programs.

**From the sound**, 1,831 hourly recordings, 2.33 TB, some six hours on four cores. Nothing of it is kept. Needs NumPy, SciPy, Numba, SoundFile and Matplotlib. DATA is a folder outside the repository.

```sh
cd experiments/call-or-moment
python3 inventory.py DATA/all.csv              # the archive's list
python3 cases.py DATA && python3 draw.py DATA  # pool.csv, as here
python3 front.py DATA/case-files.csv DATA/env && python3 front.py DATA/pool-files.csv DATA/env
python3 tables.py case DATA && python3 tables.py pool DATA
python3 score.py blind DATA && python3 score.py trial DATA && python3 score.py open DATA
python3 cards.py DATA                          # pictures for the look, answers in words_A.csv and words_B.csv
python3 fresh.py open DATA words_A.csv words_B.csv && python3 attack.py DATA words_A.csv words_B.csv && python3 extra.py DATA words_A.csv words_B.csv
```

**One fault of score.py, found after the counts and left in:** a like moment had to have another date, not another day's distance, so across midnight UTC a few lie within hours of the call. With a day between them the counts give +.083 (+.019 to +.150) and +.100 (+.025 to +.175) ([mended/extra.txt](mended/extra.txt)). The first outputs gave +.095 and +.096 ([extra.txt](extra.txt)).

The recordings are read from NOAA's public bucket by its file names. [cards-key.csv](cards-key.csv) says which mark is on which card.
