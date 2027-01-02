# A surer word that a rapid call is ending

The page: [Wait 200 ms in silence](../../theories/current/endings-live.md). How to run it: [experiments/README.md](../README.md#a-surer-word-that-a-rapid-call-is-ending).

| File | What it holds |
| --- | --- |
| [words.csv](words.csv) | every row that was heard live with nine clicks: 5,825 |
| [early-gulf.csv](early-gulf.csv), [early-pacific.csv](early-pacific.csv) | 16,290 rows from their fifth click on, read afterwards: `encounter`, `file`, `start` (s), `clicks`, the first eight gaps or fewer (ms) |
| [silence_count.py](silence_count.py), [live.txt](live.txt), [early.txt](early.txt), [after.txt](after.txt) | counts every number of the page |
| [silence_read.py](silence_read.py) | reads the sound and writes the three tables |
| [silence_draw.py](silence_draw.py), [waiting.png](waiting.png) | the picture |

**Columns of words.csv.** `start` is the first click in seconds of the file. `kind`: *table*, the row is in live-1 to live-3.csv of [own-clicks](../own-clicks), and only these are in the main count; *not in table*, it is known afterwards but those tables do not have it; *lost*, it was not found again afterwards, so its end is unknown. `clicks` is the number of clicks read afterwards. `w01_left` is how many more clicks came after the word of W01, if it was made in time and sure. `look_left` is the same, if the second look into the gap agrees. `left_at_nine` is how many came after the ninth click. For each silence of 100 to 300 ms: `said_` seconds after the start, `clicks_` heard so far, `left_` how many more came.

A row can have fewer than nine `clicks`: live it had nine for a moment, and one was dropped later. `left_` counts from the last click that was known when the word was said, in the row as it is read afterwards.

**Ranges** are 95%, with whole encounters drawn again 4,000 times.

**Seven rows were reached from two neighbouring stretches** and count once.
