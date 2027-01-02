# Has the whale finished, or only the row? Programs and tables

[The plan](plan.md) says what we ask and how the answer is found. It was public before we looked at which rows follow the rows of the test recorders.

| File | What it does |
| --- | --- |
| [wanted.py](wanted.py), [stretches.csv](stretches.csv) | the 672 stretches of four minutes that have to be read |
| [hear.py](hear.py), [voice.py](voice.py) | reads them with the program of T-3250 and keeps when the clicks of each row come and how the row sounds |
| [near.py](near.py) | which rows come before and after each row, and how alike they sound |
| [score.py](score.py) | the four checks, the count and the answer |
| [laid.py](laid.py) | lays rows with a known answer into the sound, for check 3 |
| [chance.py](chance.py), [chance.txt](chance.txt) | what the test would say if we knew the truth |
| [practice-rows.csv](practice-rows.csv), [practice-pairs.csv](practice-pairs.csv), [practice-laid.csv](practice-laid.csv), [practice.txt](practice.txt) | the same on the two practice recorders |

**The counts need no sound,** only Python 3.10 or later and NumPy. From this folder:

```sh
D=$(mktemp -d); { cat ../own-clicks/calls-1.csv; tail -n +2 ../own-clicks/calls-2.csv; } > "$D/calls.csv"
python3 score.py practice-rows.csv practice-pairs.csv practice-laid.csv      # the first part of practice.txt, some seconds
python3 chance.py practice-rows.csv practice-pairs.csv "$D/calls.csv"        # chance.txt, about a minute
python3 wanted.py "$D/calls.csv" | cmp - stretches.csv
```

**From the sound,** with SciPy, Numba and soundfile as well. `KEEP` is an empty folder of your own. Nothing is kept there but what the programs need, no sound but the average click of each row.

```sh
python3 ../own-clicks/donors.py "$KEEP"                                      # the clicks for laid.py
python3 hear.py ../own-clicks/practice.csv "$KEEP/practice" 6
python3 near.py "$KEEP/practice" ../own-clicks/practice.csv ../own-clicks/practice/calls.csv practice-rows.csv practice-pairs.csv
grep -v phr_a_04 ../own-clicks/practice.csv > "$D/gulf.csv"
python3 laid.py "$D/gulf.csv" "$KEEP/practice" "$KEEP/donors.pkl" 0 600 6 > practice-laid.csv
```

With the word `3086` at its end near.py takes the voices of T-3086 instead of ours.

The rows and their reader are from T-3250 by @Tenischev, the idea of two voices for each row from T-3086, also by @Tenischev, the rule for the arms of the range from T-2716 by @cheack. The sound was recorded by BOEM, Cornell University and WHOI, and in the Pacific by NOAA's Pacific Islands Fisheries Science Center.

## The test

[The page with the answer](../../theories/current/full-stop.md). All that stands above was public with the plan. Nothing in the plan, its programs or the practice has been changed since. This second part was added with the result.

| File | What it holds |
| --- | --- |
| **[result.txt](result.txt)** | the four checks, the answer, and what the plan shows beside it |
| [rows-1.csv](rows-1.csv), [rows-2.csv](rows-2.csv) | the 3,238 rows of T-3250 in these stretches, with the rows near by: one table in two halves |
| [pairs.csv](pairs.csv), [laid.csv](laid.csv) | the pairs of rows that set the low marks, and the laid rows of check 3 |
| [check/recount.py](check/recount.py), [check/recount.txt](check/recount.txt), [check/recount-other.txt](check/recount-other.txt) | the count by an AI agent that had seen only the plan and the tables, and the same wherever the plan can be read in two ways |
| [rows-3086-1.csv](rows-3086-1.csv), [rows-3086-2.csv](rows-3086-2.csv), [pairs-3086.csv](pairs-3086.csv), [result-3086.txt](result-3086.txt) | the same with the voices of T-3086 |
| [chance-test.txt](chance-test.txt) | what the test could have said, made up from the real rows by chance.py |
| [after.py](after.py), [after.txt](after.txt) | counted after the answer: why the two marks differ, how firm the numbers are, and what stands around the rows |
| [together.csv](together.csv), [parts.csv](parts.csv), [clean.py](clean.py), [clean.csv](clean.csv), [ends.py](ends.py), [ends.csv](ends.csv) | for it: rows that sound at the same time, the parts of our voice, voices without the clicks of the other row, and laid rows with the kind of end that was read |
| [figure.py](figure.py), [full-stop.png](full-stop.png) | the picture |

The columns are explained at the top of near.py, laid.py, after.py, clean.py and ends.py.

**Count again,** from this folder, without sound. It takes about two minutes. figure.py needs Pillow.

```sh
D=$(mktemp -d); for t in rows rows-3086; do { cat $t-1.csv; tail -n +2 $t-2.csv; } > "$D/$t.csv"; done
python3 score.py "$D/rows.csv" pairs.csv laid.csv | cmp - result.txt
python3 score.py "$D/rows-3086.csv" pairs-3086.csv laid.csv | cmp - result-3086.txt
python3 after.py "$D/rows.csv" pairs.csv "$D/rows-3086.csv" pairs-3086.csv together.csv parts.csv ends.csv clean.csv | cmp - after.txt
{ cat ../own-clicks/calls-1.csv; tail -n +2 ../own-clicks/calls-2.csv; } > "$D/calls.csv"; python3 chance.py "$D/rows.csv" pairs.csv "$D/calls.csv" | cmp - chance-test.txt
python3 figure.py "$D/rows.csv" pairs.csv "$D/full-stop.png"
cp pairs.csv ../day-intervals/cover.py check/recount.py "$D"
python3 "$D/recount.py" | cmp - check/recount.txt; python3 "$D/recount.py" --other | cmp - check/recount-other.txt
```

**From the sound,** after the commands above. `KEEP` is the same folder as there. Our computer needed about an hour for it, and more hours to fetch the 54 GB of sound.

```sh
python3 hear.py stretches.csv "$KEEP/test" 7
python3 laid.py stretches.csv "$KEEP/practice" "$KEEP/donors.pkl" 0 1800 7 > laid.csv
python3 near.py "$KEEP/test" stretches.csv "$D/calls.csv" "$D/rows.csv" pairs.csv
python3 near.py "$KEEP/test" stretches.csv "$D/calls.csv" "$D/rows-3086.csv" pairs-3086.csv 3086
python3 after.py together "$KEEP/test" > together.csv; python3 after.py parts "$KEEP/test" > parts.csv
python3 clean.py stretches.csv "$KEEP/test" 7 > clean.csv; python3 ends.py stretches.csv "$KEEP/practice" "$KEEP/donors.pkl" 0 1800 7 > ends.csv
```

Notes:

- **Where the rows went.** T-3250 has 3,243 rows in the Gulf. Five of them lie in recordings without any row of the kinds that we needed, so those recordings were not read. 21 lie in stretches that were not read, and 35 at an edge of the sound. One counts as different, because a row of five clicks begins at the same moment and near.py took that one. Of the 1,800 laid rows 43 had no sound to lie in, because their stretch holds only the last seconds of a recording.
- **How the work went.** The sound came slowly. So we read the stretches in another order, those first that lay on our disk from T-5015, and laid rows while the rest arrived. Each stretch and each laid row is counted by itself, so the order changes nothing. The answer was counted when all was there. Before that we had looked at two things only, in the part that was done by then: if the rows came out as in the table of T-3250 (check 1), and how often we found the second of two laid rows (check 3).
- **The second check** compares likenesses, and the plan does not say in words how they are averaged, as the agent of the recount found. Our program divides the sum of the likenesses by the sum of the clearnesses, for the low marks and for the halves of a row alike. The practice table of the plan (.69, .14, .14) was made in this way; plain means would have given .51, .10 and .08. In this way the check holds, .69 against .35. Plain means give .53 against .25. Then the distance is .28, the plan asks for .3, and there would be no answer.
- **The second mark** leaves so little that about 45 of 100 draws had to be left out, because one of the four numbers was not above 0. So its range of .05 to 1.90 says hardly anything.
- **The recount** gives the same numbers, but for one: 10 to 20 s after the row, with the second mark. There the own rows after both kinds of end lie below 0. Our program then gives no number, as the plan leaves out such draws. The recount divides, and gets .13. It means nothing.
- **The voices of T-3086** show no verdict in result-3086.txt. Check 2 needs the first and the last clicks of long rows, and we had not made these voices for them. after.txt gives what is left with both of their marks.
