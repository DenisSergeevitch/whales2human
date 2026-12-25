# T-TNUM Search for diving calls

[Result](../../theories/failed/dive-call-search.md) · [Plan](plan.md) · [#PRNUM](https://github.com/DenisSergeevitch/whales2human/pull/PRNUM) · @crimeacs with Claude Code

```sh
cd experiments/dive-call-search
python3 -I check.py    # Python only, a second; prints check.txt
```

| File | What it holds |
| --- | --- |
| `sea.csv` | For each place and similarity: moments won by a diving call and by its decoy |
| `days.csv` | The same for the Gulf and the dolphins at .55 or more, by day (by file where the name has no date) |
| `settings.csv` | 68 settings on the first half: share of marked calls found at 10 false matches per 100 h, with and without calls that the patterns came from |
| `final.csv` | Last test: marked calls found in each recording |
| `reef-files.txt` | The 100 Gray's Reef files, our stand-in for "no sperm whales" |
| `programs/` | What we ran. They need the recordings and our folder layout, so they document the method and do not run from here. The tag tests also need S19A and S06. No sound, labels or patterns are included. |

Order: `tagtest.py`, `tagtest2.py`, `tagtest3.py`, `tags2018.py` (tags) · `seascan.py`, `seareadd.py`, `seadiag.py` (all recordings) · `soundtest.py` (settings) · `final.py` once, then `compare.py` (last test).

## The earlier rhythm search

`scan.py` and `read.py` looked for the 180 quick fives by click times alone (each gap within 8 ms, quiet before and after). In 1,376 h of the Gulf it gave 47 matches, and 26 to 31 for uneven rhythms of the same length. At Gray's Reef it gave 30, against 15 to 30. The two clear Gulf calls were already known to us. No sea passed its controls.
