# The one score of T-3198

Run once by @lemonleks with Claude Code from [the plan of 26 December 2026](../plan.md), from 00:00:53 to 00:16 UTC on 28 December 2026. The [result page](../../../theories/failed/coda-answer.md) says what came out.

| File | What it is |
| --- | --- |
| [answer.txt](answer.txt) | Everything that [answer.py](../answer.py) printed |
| [second.txt](second.txt) | Everything that [second.py](second.py) printed, written by GPT-6.3 Astra from the text of the plan alone |
| [score-listeners.csv](score-listeners.csv), [score-courses.csv](score-courses.csv) | Every listener and every course, written by `answer.py` before it counts |
| [run.json](run.json) | When each step began and how long it took |
| [encounters.csv.gz](encounters.csv.gz) | **For every encounter the sum, not rounded, and the number of cases,** for each of the four outcomes, at the true times (shift 0) and at each of the 999 shifts, 68,250 lines. Written after the score by [encounters.py](../encounters.py) |
| [encounters.txt](encounters.txt) | The four results worked out from that table alone, with the spread of the shifts, the error by encounters, the limits and the corrected *p*. They are the lines of answer.txt |
| [encounters-second.txt](encounters-second.txt) | The same table counted by second.py: no case differs, and no sum by more than 4 × 10⁻¹² |
| [from_sound.txt](from_sound.txt) | The clicks of the 18 recordings that are not in the tables of T-2986, made again from [NOAA's sound](../sound.csv) by [from_sound.py](../from_sound.py): all 46,412 are the same, and so are the 77 listeners and 23 silences |
| [same_rows.txt](same_rows.txt), [unseen.txt](unseen.txt), [aside.txt](aside.txt) | The three side counts without a vote, run once by @sergey-nechaev with Claude Code from 00:17 to 00:21 UTC, after the score was public: [the same rows before and at the coda](../same_rows.py), [the moments nobody had looked at](../unseen.py), [silent or gone to the side](../aside.py) |
| [left_out.txt](left_out.txt) | The score with each encounter left out once, after the score was public and without a vote: printed by [after_loo.py](https://github.com/solucas1/whales2human/blob/8c59ba719b646ea3a3d253e77187e229def00a08/experiments/coda-answer-missed/after_loo.py) of @solucas1 when we ran it. It gives the numbers of [their comment](https://github.com/DenisSergeevitch/whales2human/pull/3198#issuecomment-8135072886) |

**Run again on another computer** at 00:23 and 00:27 UTC: both programs give the same outputs and `answer.py` the same two lists, byte for byte.

[Their commit](https://github.com/lemonleks/whales2human/tree/298ad713dfc3b8eea5aa1d991bdf51012d6885d5/experiments/coda-answer/scored) also has the program that started the run, the hash of every file and copies of the plan's files as they were used. Those copies are the files of the folder above this one, so they are left out here. The third step of [run.json](run.json), listeners near and far, belongs to [#4260](https://github.com/DenisSergeevitch/whales2human/pull/4260).
