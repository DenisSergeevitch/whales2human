# Tables and programs of the codas at other places

The page: [331 codas from eight other places](../../discoveries/coda-new-places.md). It goes on from the [coda catalogue](../coda-catalogue/README.md) and uses its finder, its settings and its tables.

| File | What it holds |
| --- | --- |
| [codas.csv](codas.csv) | the 331 codas that passed the look |
| [unsure.csv](unsure.csv) | 116 rows that stay open, `why` says for what reason |
| [left-out.csv](left-out.csv) | 570 rows that are not in it, `why` gives the reason |
| [also-in-the-project.csv](also-in-the-project.csv) | 138 rows at Blake Escarpment that T-3213 or T-3312 had listed before us |
| [surer-gulf.csv](surer-gulf.csv) | 565 unsure Gulf rows of T-5722 with a rhythm that clear ones have on three other dates or more |
| [looks.csv](looks.csv) | the word for each of the 698 pictures. `look` 1: nine places, 2: Blake Escarpment, 3: unsure Gulf rows |
| [recordings.csv](recordings.csv) | the 968 recordings: seconds read, size, MD5 of the archive, SHA-256, path in the bucket `noaa-passive-bioacoustic` |
| [count.txt](count.txt), [chance.txt](chance.txt), [pace.txt](pace.txt), [rhythms.txt](rhythms.txt) | every number of the page |

**Columns.** As in the [catalogue](../coda-catalogue/README.md): `start_s` is the second of the first click in the recording, `Duration` and `ICI1` to `ICI9` are seconds, `copy`, `goes_on`, `louder` and `grade` are its marks. `date` is the day of the recording in UTC.

**Programs.** [find.py](find.py) reads recordings and lists rows with grades. [count.py](count.py) counts. [surer.py](surer.py) looks for known rhythms among the unsure Gulf rows. [rhythms.py](rhythms.py) holds the three rules for rhythms. [draw_rhythms.py](draw_rhythms.py) draws the picture. The two about rhythms take `DominicaCodas.csv` of [S01](../../SOURCES.md#s01-dominica-dialogues) as an argument. It is not copied here.

**How a row gets its place in the tables.** In this order: echo copy, piece of a row or doubtful by the grades of T-5722, left out. Middle gap under 50 or over 400 ms, left out. Fewer than 5 clicks, left out. At Blake Escarpment, already listed by T-3213 or T-3312, own table. All others were looked at. "A call" goes to codas.csv, "undecided" to unsure.csv, "not a call" to left-out.csv. Then one picture of the sound (a spectrogram) for each of 52 recordings outside Blake Escarpment: no whale to be seen, left out. Even rows among hunting clicks, or sound that is not clear, unsure.

**How well it gives the same again.** We made the tables with working programs and wrote find.py afterwards. On six recordings of three places it gives 95 of 95 rows again, all with the same grade, and no other row. The pictures and the words for them were made by hand and cannot be replayed.
