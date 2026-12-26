# T-2908 · Can three acoustic cues correct the last caller without losing more stays?

[Result](../../theories/failed/voice-vote.md) · [First plan](plan.md) · [Code](check.py) · [Output](result.txt)

From the repository root use Python 3.11+ with NumPy (tested with 2.3.5). The script checks the three local Hawaii tables and the stored voices by SHA-256, then imports the selection routines from [who-clicks](../who-clicks/codas.py). No audio extraction.

```sh
python3 -I experiments/voice-vote/check.py
```

Expect 142 before quality, 46 selected, primary hits 24, 20, 13, 15, 21, 18, 22. Rows are zero-based data indices. Signs +1, 0 and −1 mean correct, tied and wrong. All rows with a tie or error on any rule are listed.

[S08](../../SOURCES.md#s08-hawaiian-array) · NOAA Pacific Islands Fisheries Science Center (2022), [HICEAS towed array data, edited and annotated for DCLDE 2022, NOAA NCEI](https://doi.org/10.25921/e12p-gj65). See the [full citation, earlier detector credits and terms](../hawaii-codas-card.md#source-and-terms), no separate audio licence assumed. @yesetsissenov #1539 v1.3 and @gulldan #2686 supplied the derived tables. No raw input redistributed.
