# Headings of tagged whales off Norway: table, programs and commands

Page: [Which way did tagged whales off Norway point, minute by minute?](../../../theories/current/norway-heading.md) · [Plan of the test](plan.md) · Outputs: [before the score](blind.txt), [clocks](clocks.txt), [score](score.txt), [second program](second.txt), [after the score](after.txt) · [Table audit plan](table-audit-plan.md) and [results](table-audit-results.txt)

**[headings.csv.gz](headings.csv.gz)** remains the checksum-pinned 37,301-minute input used by earlier replays. The corrected audit copy is **[headings-canonical.csv.gz](headings-canonical.csv.gz)**. The [page](../../../theories/current/norway-heading.md#the-table) explains the columns and which tags can be used.

It is made from `experiment_clean.RData` of Alec Burslem, Patrick Miller and Saana Isojunno, [Body condition predicts foraging strategy and response to sonar exposure in a deep-diving top predator, digital supplementary material](https://doi.org/10.17605/osf.io/g698z), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). We took 42 tags and eight columns, changed radians to degrees (the heading from 0 inclusive to 360 exclusive), rounded heading, pitch and depth to one decimal, wrote the times as text and left out the depth of `sw19_255d`. We joined the two columns with marks of a sonar and the names of the sonar trials into `sonar`, and added `usable`. Please credit them, and the field teams of Andenes 2005 and 3S. No places of whales are in it.

## Commands

Python 3.11 or later with NumPy and SciPy. `drawn.py` and `north.py` also need PyMuPDF, `north.py` ppigrf 2.2.0.

- `RDATA` is [experiment_clean.RData](https://osf.io/download/6ac6e69e73f202a07cf7ce6f/?version=1) of [S2648R](../../../SOURCES.md#s2648r-norwegian-sound-intervals), 320 MB. The program checks its SHA-256.
- `PDF` is Appendix B of [S300F](../../../SOURCES.md#s300f-norwegian-depth-plots).
- `S06` is the folder with the `prh` files of [S06](../../../SOURCES.md#s06-depth-and-posture), version 2.

```sh
python3 table.py RDATA NEW.csv.gz             # makes the canonical table and prints its counts
cmp NEW.csv.gz headings-canonical.csv.gz      # no difference; legacy headings.csv.gz is preserved for old replays
python3 table.py RDATA fine                   # how the mean of a minute is made
python3 table.py RDATA minutes.npz            # the columns that the next programs need
python3 drawn.py PDF minutes.npz TABLE.npz    # adds sw19_241b and sw19_250a from the drawings
python3 north.py PDF TABLE.npz                # true north or not
python3 norway.py compass TABLE.npz           # every compass against the way of its whale
python3 norway.py twins TABLE.npz             # two tags on one whale
python3 norway.py known S06                   # the pairs off Dominica again, from whole minutes
python3 norway.py size TABLE.npz              # minutes, chance and odds of the test
python3 clocks.py RDATA                       # can the clocks of two tags differ by minutes?
python3 second.py TABLE.npz --limits --whole  # minutes and limits by a second program, written from the plan alone
python3 table_audit.py headings-canonical.csv.gz # PASS; corrected table shape, ranges and join keys
```

The test, and what was counted after it. It can be counted from `headings.csv.gz` too, with one thing that is not in it: the 30 minutes after tagging run from the time when the last tag of the day went on (`tagstart_str` plus `tagon` in the source), 14:57:12 UTC on 18 July 2005, 08:34:18 on 12 September and 10:28:47 on 16 September 2019, and not from the first row of its record. Two whales are joined by the start of a row rounded to the whole minute, and the hour after a sonar is counted in these whole minutes.

```sh
python3 norway.py score TABLE.npz             # +.109, needed +.227 -> unclear
python3 second.py TABLE.npz --whole           # the same by a second program
python3 after.py TABLE.npz                    # what likeness is still possible, and wrong clocks
```
