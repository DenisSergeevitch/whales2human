# Notes of the second program

*Tables named here that are not in this folder were for checking and are not published.*

Written from the text of `plan.md` and `recordings.csv.gz` alone. The first program, its history, its results and
the other scripts of the scratch folder were not opened. The published page and tables of T-3654 were read after the
rule was finished: to sort the opened recordings into the groups of the plan (212, 96, 69 and 158 come out exactly),
and for the pitch of the double click (B1).

"Effect" is counted on the 598 opened recordings, pieces with a row in five groups:
double click by T-3654 (212) / day, no slow train (96) / night, no slow train (69) / other places (158) / the rest (63).
My reading gives **206 / 1 / 43 / 1 / 42**. The plan says 205 / 0 / 45 / 1 and does not mention the rest.
Full tables: `readings-opened.csv`, `readings-gate.csv`, `readings-planted.txt`, made by `readings.py`, `compare.py`.

## A. The rule: where the text left a choice

| # | Sentence of the plan | What is open | Mine | Effect of the other reading |
| --- | --- | --- | --- | --- |
| A1 | "the autocorrelation **of the sound** from 10 ms before to 17.5 ms after the peak" | the filtered sound of step 1, or the sound as recorded | filtered | **Decisive.** Unfiltered: 0 / 1 / 0 / 0 / 0, the rule finds nothing. The text should say "of the filtered sound" |
| A2 | "above 0.3 and at least 0.85 of **the highest value** anywhere from 1.5 to 9 ms" | value of the autocorrelation or of its envelope, on each side of the comparison | the autocorrelation with its sign on both sides | envelope on both sides 206 / 3 / 45 / 3 / 43; autocorrelation against envelope 189 / 0 / 35 / 0 / 40 |
| A3 | "at twice the gap, within 3 samples, it is below 0.15" | the same; and highest or mean within the 3 samples | highest, with sign | envelope 204 / 1 / 41 / 0 / 41 |
| A4 | "above 0.3" | share of what | of the value at delay 0, no correction for the shorter overlap | corrected 202 / 1 / 42 / 2 / 42 |
| A5 | "The highest point of its envelope between 27 and 43 samples is the gap" | whole samples or finer | whole samples. "3.6 to 5.2 ms" is then 29 to 41 samples (3.625 to 5.125 ms) | finer: no change. Highest point of the autocorrelation itself: +1 day piece |
| A6 | "edges of 8 and 16 samples smoothed" | shape of the edge | half a cosine, inside the 220 samples | another cosine: none; no smoothing −3 |
| A7 | "brought to 8 kHz" | the method | exact (Fourier), flat to 4 kHz | `resample_poly` +1, `decimate` +3 −1, FIR +1, every second sample −3. The files made at 8 kHz are flat to 3.7 kHz, so the method should be too; `scipy.signal.decimate` is not |
| A8 | "Envelope by Hilbert, running mean" then "the median of the envelope in each second" | held for the second, or a line between seconds; before or after the running mean | after the mean, held for the second | a line +1; one value for the whole piece: none |
| A9 | "20 ms or more from a higher one" | does a peak that itself yields to a higher one still suppress its neighbour | yes, as the words say | the usual greedy way (`find_peaks`): none |
| A10 | "steps of 1.4 to 3.1 s ... One pulse may be missing" | with one missing, is the step the whole distance or half of it | half, and the half must be 1.4 to 3.1 s | not tried |
| A11 | "but not twice running" | no two pulses missing side by side, or no two halved steps one after another | both forbidden | halved steps one after another allowed: +2. No missing pulse at all: 188 / 0 / 29 / 0 / 39 |
| A12 | "each step within 12% of the one before" | 12% of which | of the one before | of the smaller −2, among them my one day piece |
| A13 | "its longest row" | the longest of all rows, or one grown pulse by pulse | the longest of all (table over pairs) | grown by the nearest pulse 203 / 1 / 37 / 0 / 41. **The text should say "of all possible rows"** |
| A14 | "only the loudest 1,500" | over the background, or as recorded | over the background | never used: the most in a piece is 986 |
| A15 | "Background" as a number of a piece | no unit, no definition | 20 log10 of the median of the medians, before the cap, full scale 1 | only differences are used |
| A16 | `interval`, `gap` in the table | not described | medians over the longest row, a halved step counts halved; given for any row of 2 (gap: 1) | told beside only |

None of A2 to A16 moves a group by more than some 15 pieces, and most move it by 0 to 3. With A1 settled the text is
enough to rebuild the rule.

## B. The gate

- **B1. "we put one caller: two beats 4.3 ms apart, the second 1.4 dB weaker"** does not say what a beat looks like.
  **This decides the gate of VAC2018-506.** Callers of 60 clicks at 18 dB found in the 95 opened day pieces without a
  row, the limit being 80%:

  | Beat | 12 dB | 15 dB | 18 dB | 21 dB | 24 dB |
  | --- | ---: | ---: | ---: | ---: | ---: |
  | knock at 2.4 kHz, the middle of the filter, my first choice | 0% | 1% | **31%** | 96% | 100% |
  | knock at 1.9 kHz, the pitch published by T-3654 | 0% | 4% | **86%** | 100% | 100% |
  | one sample | 0% | 1% | **14%** | 81% | 100% |
  | 2.4 kHz, three times as long | 0% | 31% | **34%** | 6% | 0% |
  | the plan | 0% | 25% | **93%** | | |

  To move the verdict to 1.9 kHz after seeing this table would have been tuning towards the plan's 93%. So the first
  choice keeps the verdict and the other pitch is counted beside it.
- **B2. "12 to 24 dB over the background"** does not say what of the click is measured. Mine: the top of the smoothed
  envelope of the double click after the filter, against the background of that second. The top before the smoothing is
  4 to 5 dB higher. 3 dB decide everything here (1%, 31%, 96%).
- **B3. "12 to 24 dB"**: the levels are not listed. Mine: 12, 15, 18, 21, 24.
- **B4. "Into each of its gate pieces without a row we put one caller"**: one caller of one kind in each piece, or one
  after another of every kind. Mine: every kind in every piece, one at a time. The first way would leave some 24
  pieces for the cell that decides.
- **B5. "every 1.75 s with 4% of scatter"**: scatter of the steps or of the moments. Mine: of the steps. Of the
  moments: 21% instead of 31% (18 dB). "2 dB of scatter" and "4%" are taken as standard deviations of a normal law.
- **B6. "upper end of the 95% interval"**: two-sided (97.5%). One-sided would be lower.
- **B7. "the four other places together, whichever is larger"**: I compare the upper ends, not the shares.
- **B8.** The planted callers bind VAC2018-506 only. A "no" at VAC2019-510 has no check that faint callers would be
  found in the sound of that recorder, though the plan names this as the strongest other explanation of a "no".

### The gate, all 820 files

No piece of the gate has a row of 12. The longest rows are 8 (twice, BLE2018-508) and 7. The most double pulses in a
piece are 75. None of the other readings of part A gives a row either (`readings-gate.csv`).

| Recorder | Pieces with a row | False share | Needed in a night of 25 to 30 |
| --- | ---: | ---: | ---: |
| VAC2018-506 | 0 of 240 | 1.53% | 5 |
| VAC2019-510 | 0 of 180, without the lifted pieces 0 of 177 | 2.03%, 2.06% | 5 |
| four other places | 0 of 400 | 0.92% | |

Planted callers with 60 clicks at 18 dB, 240 pieces of VAC2018-506, the limit being 80%:

| Beat | Found | Gate |
| --- | ---: | --- |
| 2.4 kHz, my first choice, from the text without amendments (`gate-before-amendment.txt`) | 84 (35%) | no verdict |
| 1.9 kHz, pitch published by T-3654 (same file) | 237 (99%) | passes |
| **1.8 kHz, amendment 1** (`gate.txt`) | **235 (98%)** | **passes** |
| 1.8 kHz with an exponential fall (`exponential.py`) | 237 (99%) | passes |

"A knock that falls to 1/e in 0.6 ms to either side" can be a Gaussian or an exponential. I took the Gaussian, and
it makes no difference.

## C. The reading

- **C1. "at least a sixth of its pieces have a row"**: all pieces of the night or the usable ones. Mine: usable ones,
  for the count, for the share and for the binomial. Differs only on noisy nights.
- **C2. "the share of day pieces with a row is at most a fifth of that by night"**: which pieces. Mine: usable day
  pieces against the usable pieces of usable nights.
- **C3. "No: it sounds on fewer than half of the nights"**: of the usable nights, as in "yes".
- **C4. "the middle one of the gate pieces"**: the median of the day pieces of the gate, also for the nights.
- **C5.** Month of a night = the day on which it begins. "By hour" = hour UTC of the start, night and day sets together.
- **C6.** No reading is fixed for: "yes" in 2020, "no" in 2018 alone, "between" other than alike by night and day.
- **C7.** `score` needs the result of the planted callers, which is in none of the four tables. I keep it in `planted.csv`.

The list agrees with the text: every set has the size, hours and nights that the plan gives, sun over 6° or under −6°
in every piece (my own formula), no recording twice. "UTC less 17 hours" gives 21, 62 and 30 nights.

## D. What seems wrong or misleading

- **D1. "For 24 pieces that is 4", and the shares under "How rare a caller may be", are for a night that does not
  occur.** The nights have 25 to 30 pieces. A sixth of 25 to 30 is 5, not 4. So the real shares are lower:

  | Row in this share of the pieces | plan, 24 pieces | VAC2019-510 (25, twice 27) | VAC2018-506 (25 to 30) |
  | --- | ---: | ---: | ---: |
  | 10% | 21% | 10% | 13% |
  | 20% | 74% | **59%** | **65%** |
  | 30% | 96% | 91% | 94% |

  A steady 20% gives "between", 25% mostly "between" too, 15% gives "no". "Yes" needs about 30% or more.
- **D2. "Here the steady row does the work"** is not so in the busy pieces, and most pieces with a row are busy.
  Moments drawn at random give a row of 12 in 3% of pieces with 150 double pulses, 34% with 200, 100% with 300. Of the 293
  opened pieces with a row 199 hold more than 200. If I shift every double pulse by a random time of up to 2 s, 239
  of the 293 keep a row. So for them "has a row" means "has some 200 double pulses in five minutes". That is still
  good evidence for the double click, because other sound gives few of them. But it is the double pulse that does the
  work, not the pace, and the pace of the rows in such pieces says little.
- **D3. The gate cannot see that case.** The most double pulses in any gate piece is 75. The gate shows that sound with
  few double pulses gives no rows. It does not show what happens if something at night makes 200 of them. A line in the
  result with the double pulses per piece, and with the shifted moments, would cost nothing.
- **D4. "nothing by day"** holds for the 96 day pieces chosen for having no slow train in the tables. Of all 117 opened
  day pieces at Virginia 16 have a row. 11 day pieces hold the double click by the rule of T-3654. The sun stood 7 to 43° high. The day set
  starts at 12 UTC (sun 18 to 27°), so real callers after sunrise can cost a "yes".
- **D5. The table under "How it was chosen" covers 535 of the 598 recordings.** The other 63 (Virginia, slow train that
  is not double by T-3654, or twilight) are not mentioned. 42 of them have a row.
- **D6. "No in 2020 ... means that the calling at that spot ended in June 2020"** says more than "no" does. "No" is
  fewer than half of the nights, so 10 sounding nights of 21 are a "no". The plan itself says "a 'no' means no steady
  calling, not silence". The same for "No in both: a sound of spring and early summer": 30 nights of July 2018 with calls
  are a "no".
- **D7. The case the plan expects sits on the edge.** "For the summer of 2018 we expect 'yes' in July and do not know
  about August." Every night of July and none of August is 31 of 62: "between", and one night less is "no".
- **D8. The binomial takes the pieces of a night as independent.** False rows from one ship or one group of whales come
  in runs. With no false row in the gate this has no weight now.
- **D9. "VAC2018-506 has no double click that we know of from its sound"** stands beside a night recording of 25 June
  2018 with two slow trains, and the gate takes day pieces of that same week. None of them has a row here.

## E. Changes after the first version, all before any file of night, day or june was opened

- **Amendment 1.** The planted beat is a knock of 1.8 kHz. `hear` also writes SET-moved.csv: the longest row after every
  double pulse has been moved by a random time of up to 2 s to either side (one draw for each piece, evenly spread).
  The odds of a night are told for nights of 25 to 30 pieces. The rule is untouched, `gate.csv` came out the same byte
  for byte. The gate with real clicks is not counted here.
- **Amendment 2.** All recordings of VAC2019-510 that start at 16:40 UTC on 30 June 2020 or later are left out of the
  gate, the limits and June, and told as a control. VAC2019-510 gets no verdict.
- **The gap** is not written for the sets night, day and june: no column, no line in `score.txt`. The rule uses it inside.
  The gaps in the test tables are made up.
- `hear` opens nothing of these three sets unless every file of the set is there and older than 30 seconds.
- `score` was tested on 17 made-up cases, `test_score.txt`: each gives the verdict due.

Open after the amendments:

- **E1.** Amendment 1 says "The old gate stays beside it". I read: it still binds, fewer than 80% of the planted knocks
  gives no verdict. It passes, so nothing hangs on it now.
- **E2.** Amendment 2 says of the files after the lifting "from 2 July on an even 17 to 20 MB a day". In the files of the
  list the daily middle is 29.5 MB on 1 July, 30.1 MB on 2 July and 17.2 MB on 3 July. The thermometer dates the
  lifting, the sizes alone would put a step two days later.
- **E3.** The last step of June now holds four nights, 26 to 29 June.

## F. The three sets, heard once on 27 December 2026

`recount.py` was not changed after the version noted in E (md5 in `recount-at-hearing.md5`). Two starts stopped before
any sound was opened, because the last files of june were younger than 30 seconds. The third heard june, day and night.
No gap was written, printed or looked at. Output: `score.txt`.

**VAC2018-506: between.** The double click sounds on 15 of 24 usable nights. Rows in 125 of 492 pieces by night, 0 of 224 by day.

Seen after the score (`beside.py`, `beside.txt`), without a verdict:

- **F1. The noise limit takes away 38 of the 62 nights, 29 of the 31 in July.** The limit is 10 dB over the middle of the
  gate, and the gate is made of day pieces. The nights are louder: the middle night piece is 11.6 dB over the gate, and in each
  part of the summer the nights are some 10 to 12 dB over the days of the same weeks. 1,097 of 1,682 night pieces are over the limit. C4 above
  names the reading, but I did not see what it would do.
- **F2. The pieces that are left out hold more rows, not fewer:** 27% at 5 to 10 dB over the gate, 34% at 10 to 15 dB, 54%
  at 15 to 20 dB. So the limit does not take away pieces where callers cannot be found. What makes the nights loud I cannot
  tell from these tables.
- **F3. With all pieces the nights are 48 of 62 (77%): July 28 of 31, August 20 of 31.** That is "between" as well. At every
  limit from 9.5 dB up the verdict is "between", at 9 dB and below fewer than 15 nights are left. No limit gives "yes".
- **F4.** The share of night pieces with a row falls through the summer: 61%, 60%, 44%, 31%, 21%, 15% in the thirds of the two months.
- **F5.** By day there is no row in any of the 248 pieces, noisy ones included.
- **F6.** Of the 626 night pieces with a row 131 keep one when the double pulses are moved, 21 hold more than 200. So here,
  unlike in the opened recordings, the pace does speak.
