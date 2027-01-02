# Minimum-gap precision depends on the confirmation screen

With [fixed development thresholds](ball-plan.md), minimum-gap precision drops from 90.9% on confirmed held views to 30.9% across all scorable held views. Confirmation retains 260/670 views, including 217/462 singles, 30/58 sequential views and only 13/150 overlaps.

| Rule | Exact / issued confirmed | Unconfirmed | All | All false issues on single / sequential / overlapping |
|---|---:|---:|---:|---:|
| Minimum gap | 10/11 | 20/86 | 30/97 | 3 / 3 / 61 |
| Timing | 12/17 | 20/108 | 32/125 | 15 / 6 / 72 |
| Pulse | 7/23 | 24/46 | 31/69 | 5 / 16 / 17 |
| Count | 0/4 | 2/27 | 2/31 | 5 / 7 / 17 |

The unconfirmed gap errors persist even on both dates with confirmed overlaps. The [full breakdown](ball.csv) includes unsupported views in the withheld count.

| Unconfirmed date | Views | Gap exact / issued | Timing exact / issued |
|---|---:|---:|---:|
| sw078 | 158 | 3/28 | 4/35 |
| sw091 | 91 | 4/19 | 4/24 |
| sw119 | 26 | 2/6 | 2/6 |
| sw133 | 135 | 11/33 | 10/43 |

Errors here mean disagreement with the local annotation. Exact recovery requires two rows, so any other annotated multiplicity precludes success. Selection, annotation quality and repeated views limit interpretation. These data cannot identify which partition matches the physical sources. Test fresh dates with independently verified partitions before operational use.

Run `python -IB experiments/over-pulse/ball.py /path/to/retagged.csv` using [S19A](../../SOURCES.md#s19a-retagged-deployment) from Assayag, Gero, Paradise and Diamant using Dominica Sperm Whale Project recordings. The optional second argument selects the pinned [blind.py](blind.py). [#3479](../hear-overlap-crossview/run.py) verifies the source digest.
