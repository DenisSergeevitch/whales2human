# W14-2 · Does a young caller settle into a repeated rhythm?

Exploratory. I inspected the source ledger, T-26, T-210, the calf coverage
code and S19A role and ID counts, including 22 focal Tweak marks and no
focal sw133b marks. I have not scored repetitions. Related questions
[#1013](https://github.com/DenisSergeevitch/whales2human/pull/1013)
and [#324](https://github.com/DenisSergeevitch/whales2human/pull/324)
concern age context and adult influence. This test follows one caller.

- Separate the May 12 2016 calf tag sw133b (S-T18) from juvenile
  Tweak, 6070, sw078c on March 19 2015 (S27G, S19A). Count S01
  role 1 as a ceiling. Require agreement with S19A role 1 and
  Focal=1 on REC, onset within 1 ms, count and every gap within 1 ms.
  Exclude ambiguous matches, overlapping marks on that tag and rival
  same-day wearer credits (equal count and every gap within 2 ms).
  Require at least three clicks and positive gaps. Break at failed
  wearer marks. These are annotated candidates, with no listener,
  hearing, direct path or practice intent established.
- Consecutive wearer marks in the same REC and annotated Bout, same
  nonempty guy_coda_type and count, at most 10 s onset to onset,
  proxy a repetition run. Other voices may intervene. Rhythm switching
  and ordinary repetition could mimic improvement.
- Divide each gap by total gap time. At the second ending predict
  that the third qualifying rendition will be closer to the second
  than the second was to the first in L1 distance. Use the first
  triple per maximal run. Reverse order as a matched control. Also
  report every eligible step's change in population gap CV (SD/mean)
  as a separate check of even spacing, which can penalize intentional
  accents. Missing thirds abstain. No inference from unmarked time.
- Report row locators, misses, wins/triples, mean distance reduction by
  date and after dropping each date. Require positive mean surviving
  each omission and a one-sided exact date sign test below .05 to
  retain a candidate. Nonpositive mean fails descriptively. A single
  date or absent triples cannot settle the hypothesis. No fitting,
  no fresh holdout. Check counts independently from raw rows.

Replay with Python 3.11+ from root using the pinned files in the report.

```sh
python3 -IB experiments/calf_practice.py "$D"
```
