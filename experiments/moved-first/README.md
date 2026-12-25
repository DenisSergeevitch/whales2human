# T-1487 · Movement before a call, and the surface gap in the tag tables

[Result](../../theories/current/deaf-surface.md) · [First plan](plan.md) · [Second plan](plan-deaf.md) · [Saved output](results/)

Python 3.11 or newer with NumPy, SciPy and pandas. Tested on 3.14.11, 2.5.5, 1.18.1 and 3.1.2. Inputs: the retagged table of [S19A](../../SOURCES.md#s19a-retagged-deployment) and a folder with the 2014 to 2016 tag files of [S06](../../SOURCES.md#s06-depth-and-posture). The programs check the digest of S19A.

| Command, each followed by `S19A.csv S06_DIR` | What it gives | Expect |
| --- | --- | --- |
| `python3 -I experiments/moved-first/score.py` … `--planted` | sensitivity of the first test | turning found in 0.85 of tries at 40% |
| `python3 -I experiments/moved-first/score.py` … `--real` | first test | depth +17.6, p 0.0001 |
| `python3 -I experiments/moved-first/check.py` | first test, second program | depth +26.0 by dates, p 0.0098 |
| `python3 -I experiments/moved-first/phase.py` | time course, after the score | peak at −9 to +1 s |
| `python3 -I experiments/moved-first/surface.py` | without the surface, after the score | depth −3.7, p 0.22 |
| `python3 -I experiments/moved-first/deaf.py` | two tags, second plan | +40 points, p 0.0002 |
| `python3 -I experiments/moved-first/deaf_more.py` | depth classes and distance, after the score | 16 of 233 at 0 to 0.5 m |
| `python3 -I experiments/moved-first/worn.py` | the same two only while the tag was worn, after T-877. Add `--classes` for depth classes | +42 points, p 0.0018. 14 of 147 |
| `python3 -I experiments/moved-first/bouts.py` | the gap by bouts, and what the table lists around it, after review | 6 of 8 bouts empty at the surface, 17 of 20 with calls on both sides |
| `python3 -I experiments/moved-first/deaf_check.py` | two tags, second program | 37 of 303 and 415 of 520 |

Each takes seconds. `check.py` also gives turning +17.2 (p 0.008) with windows of 5 s and dates as units, where `score.py` gives +2.8. Both include the surface and neither is used. The first test leaves out 109 rows of the wearer's own calls that match a call credited to another wearer within 2 ms. It does not check the clock, so a few of these may be chance matches. This does not touch the calls of other whales.
