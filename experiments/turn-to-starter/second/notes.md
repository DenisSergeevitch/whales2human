# The second program

Written on 27 December 2026 by another agent from [`method.md`](../method.md) alone. It had the lists of beginnings, hosts and donors, the cut sound and the click file, and of the shared programs only those that tell the array and read the tables. It did not see
`gate.py`, `train.py`, `beside.py`, `other.py`, `inside.py` or any of their results. [`second.py`](second.py) is the program, [`report.txt`](report.txt) its numbers, [`doubts.py`](doubts.py), [`doubts2.py`](doubts2.py) and [`loudness.py`](loudness.py) its look at weak points, each with its output beside it.
The comparison below was made by the first author.

| | First program, odd and even weeks | Second program |
| --- | --- | --- |
| Beginnings | 431 and 841 | 431 and 841, the same ones |
| A faint train before | 240 and 468 | 240 and 467 |
| The same whale by its rhythm | 89% (75 to 111) and 74% (62 to 91) | 88% (76 to 107) and 74% (60 to 93) |
| The last 10 s with the 50 s before | 96% (73 to 123) and 100% (89 to 119) | 95% (71 to 120) and 98% (88 to 113) |
| Planted trains found at 8.8, 5.8, 2.8 dB and with nothing planted, even weeks | 97, 85, 19 and 9% | 97, 84, 19 and 9% |

## Where the two differ, one by one

- **One beginning of 1,272,** `20190411T054618Z`, starts 0.41 s later in ours. One click, at second 445.05, lies exactly 4 degrees from the first. Ours compares the cosine, the second program the angle, and rounding puts the click on different sides of the line. With it there are ten
  steady intervals from second 423.50 on, without it eight, and only the next click begins something. By either reading there are 431 beginnings in the odd weeks, and before this one no faint train is found from either start.
- **Three of 9,808 searches** are a find in one program only (`20190517T050618Z`, and two turned directions, `20190813T034618Z` and `20191104T070618Z`). The score is the same, the direction of the train is not. Two points of the grid, 4 to 5 and 5 to 6 degrees away, are equally good to within
  four parts in 100,000.
- **Rhythm: 5 of 1,272 scores, 13 of the loud trains cut in two and 14 of the last 10 s.** Two readings of the text explain all of them. Our program cuts the window first and looks for peaks then, the second one the other way round, so near the edge one has a peak that the other lost
  to a higher neighbour outside. And we end the second part of a cut loud train at second 51, the second program 50 s after the cut. With both readings changed our program gives the same score as the second in every single case.
- **Planted trains: 3 of 920** are found in one program only (`20181126T112618Z` and `20190308T030618Z`, `20191028T152618Z` the other way round). The text names the ramps at both ends of a click but not their shape: ours are straight, those of the second program round. And the noise taken off
  the wanted loudness is the median power of the whole minute in ours, the median over its seconds in the second program. With both changed our program gives all 690 planted scores of the second one to 0.01.

## What the text left open

The second program found these gaps in `method.md`. They stay in the text as they were.

- **Planted trains, "the vertical of that date"** is that of the donor's date. With the vertical of the host's date 58% instead of 97% are found at 8.8 dB on the even weeks, as the recorder leaned otherwise.
- **Silence.** Where a recording had not begun or had ended the sound is zero, and the text does not say that nothing counts there. The second program first took the rounding noise of the filter for clicks, left it out and searched those pieces again (`silence.json`). No count above changed.
- **"Not after a noise"** in the output on the rhythm compares these beginnings with the cut trains of all. The second program compares them with their own: 82% instead of 95% on the odd weeks, 70% instead of 77% on the even ones.
- **The clicks before.** The rule allows 3 clicks within 6 degrees of the *first click*, the search looks in the *mean direction* of the minute after it. Round that, 23 and 97 beginnings have more than 3, up to 69. Without them the share without the false finds is 50 and 49%.
- **The weight of the last faint clicks.** The loud trains that stand for the same whale lose clicks, above 30 dB four of five ([output](loudness.txt)), because the rest is loud there too. With the clicks of the tables instead of linked trains the same whale would score 0.68 and 0.72, and the share would be 55 and 54% ([output](doubts2.txt)). We had tried and left this
  ([gate.md](../gate.md)): faint trains are linked trains and miss clicks as well. The check on trains of real whales made faint gives +0.29 and +0.39 for the same whale ([known.py](../known.py)), near the 0.35 of the odd weeks used here and far from 0.68.
