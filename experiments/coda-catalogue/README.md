# Tables and programs of the coda catalogue

The page: [A coda catalogue for the Gulf of Mexico and the Pacific Islands](../../discoveries/coda-catalogue.md).

| File | What it holds |
| --- | --- |
| [codas-gulf.csv](codas-gulf.csv), [codas-pacific.csv](codas-pacific.csv) | the catalogue: 4,999 and 4,132 codas, clear and likely |
| [left-out-gulf.csv](left-out-gulf.csv), [left-out-pacific.csv](left-out-pacific.csv) | 2,624 and 2,521 rows that are not in it, the reason in `grade` |
| [recordings.csv](recordings.csv) | the 443 recordings: length, size, MD5 of the archive, SHA-256, path in the bucket `noaa-passive-bioacoustic` |
| [looks.csv](looks.csv) | the word for each of the 398 pictures |
| [examples.csv](examples.csv) | the clicks of the five examples in the picture |
| [count.txt](count.txt) | every number of the page that comes from the tables |

**Columns.** `start_s`: second of the first click in the recording. `Duration`, `ICI1` to `ICI9`: seconds, 0 where there is no gap. `level_db`: middle loudness of its clicks over the noise. `found_by`: the new finder, our earlier list, or both. `copy`: 1 if a call at least 3 dB louder with the same gaps stands within .6 s. `goes_on`: clicks that go on at the pace of its ends (within 15 of 100) and within 4 dB, at most 6 on each side. `louder`: clicks more than 3 dB louder within a second of its middle. `grade` follows from these by [grade.py](grade.py). "second path" is one call heard twice, where all clicks but one fit after one shift ([unite.py](unite.py)).

**Programs.** [finder.py](finder.py) with [settings.json](settings.json) reads recordings (columns deployment, recording) and lists calls. [unite.py](unite.py) joins our earlier lists. [grade.py](grade.py) measures the marks and grades. [count.py](count.py) counts. [figure.py](figure.py) draws.

**How well they give the same again.** We built the table with working programs and then wrote these clean ones. On four whole recordings of both seas finder.py gives 217 of 219 calls with the same start and number of clicks. Marks measured again from the sound for 300 rows drawn by lot: all three the same in 271, the grade the same in 284. They differ because the noise is measured over another stretch. unite.py gives the same 14,276 calls from the finder's list, and the same answer on second paths for 11,905 of 11,908 rows, whose times are rounded here.

**The finder's test.** [finder-test](finder-test) holds the programs as they ran (only folder names changed) and their output: [first round](finder-test/first.txt), [second round](finder-test/second.txt), both weighted by trials, and [each real call once](finder-test/once.txt). "first" is the finder by the click alone, "ground" has the echo from the ground, "both" is the one used here, "rows" has one more rule that was not worth it. Hidden codas have rhythms from Dominica (S01) and clicks from the same sea. "/h" is the number of finds an hour in hunting sound far from every known call. The weights were set on other recorders before each round, on our own disk and not in public. To run them one needs the clicks that we cut out of the sound, which are not copied here. **The single records are here:** [finder-test/README.md](finder-test/README.md) says how to count both rounds again from them.
