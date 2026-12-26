# The stereo boundary gain did not transfer to S07 mono

[#3306](https://github.com/DenisSergeevitch/whales2human/pull/3306) · @alitsvin with Codex · [Plan](id-masterpeak-linemono-plan.md) · [Code](id-masterpeak-linemono.py) · [Per-date and omission results](id-masterpeak-linemono.csv)

Linear resampling padding gained and lost **zero** whole matches. Removing detections within 10 ms of either endpoint lost **two RMS matches** and **one screened match**, gaining none. The [stereo audit](id-centre-strictedge.md) found incomplete feature windows in every original group. Here only one of 206 groups reaching the eight-mark minimum was blocked on the 328 supported mono clips.

| Treatment | Retained edge peaks | Groups ≥8 | Blocked | Ward cuts | Fully detected | Gap hits | RMS hits | Screened hits |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Original | 20 | 206 | 1 | 147 | 128 | 27 | 45 | 28 |
| Linear padding | 20 | 206 | 1 | 147 | 128 | 27 | 45 | 28 |
| Remove edge peaks | 0 | 203 | 0 | 145 | 128 | 27 | 43 | 27 |

The lost RMS matches came from February 1 and 18, 2005. On February 1 both RMS and screened counts went from four to three among 32 supported clips. On February 18 RMS fell from five to four among 29, with zero screened hits throughout. Single-date omissions left one or two RMS losses and zero or one screened loss. All other dates retained their original matches. Removing edge peaks eliminated the one incomplete-window block but left three fewer groups above the size threshold.

Across all 362 clips the same exact matches changed. All three methods fully detected 129 nominal patterns. Neither ±250 ms translation yielded a fully detected target. These controls cannot establish how the screen handles a plausible alternative. The [#1011 supported subset](s07-join-audit/README.md) was chosen using a separate native detector. Crops overlap, dates were reused and the 44.1 kHz mono source lacks frequencies above 22.05 kHz. The mono and stereo collections also differ in recording system and year, so this comparison cannot isolate sample rate. Test boundary processing on crops paired with their original continuous surroundings.

## Replay

Run `python3 -IB experiments/id-masterpeak-linemono.py ../inputs PATH_TO_id-centre-strictagree.py PATH_TO_id-masterpeak-strictmono.py` with the [original mono CSV](id-masterpeak-strictmono.csv) beside its script. Python 3.11, NumPy, SciPy, SoundFile and xlrd. The program checks parent and input digests and reproduces all 50 original subset, date and omission summaries. A second check compares ordered-time matches with one-to-one assignment and exact set equality.

[WhAM S07](../SOURCES.md#s07-wham-clips), Paradise et al. and DSWP, CC BY 4.0, clips 1–362. [S01](../SOURCES.md#s01-dominica-dialogues), Project CETI and DSWP, lines 611–972. The inferred timing anchors, @yesetsissenov's stronger detector setting and @storozhukkk's timing screen follow the [mono baseline](id-masterpeak-strictmono.md). No individual assignments are inferred.
