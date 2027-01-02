# T-2924 · How many distinct delay paths survive a simultaneous coda screen off Hawaii?

[Result](../../theories/failed/overlap-directions.md) · [First plan](plan.md) · [Code](check.py) · [Output](result.txt)

Python 3.11+, standard library. From the repository root use the [calls](../hawaii-codas.csv), [encounters](../hawaii-codas-encounters.csv) and [NOAA times](../hawaii-codas-noaa-times.csv) in this checkout. The script verifies the three SHA-256 values. No raw audio processing.

```sh
python3 -I experiments/overlap-directions/check.py
```

Expect 417 / 10 / 1 starts with one / two / three compatible paths on the strict panel at 1000 microseconds. TSV or CSV locators in this report count the header as line one.

For the post-score [pulse comparison](spacing.py), use [@gulldan’s T-2686 measurements](../who-clicks/codas-voices.csv) with the same checkout and compare to [spacing.txt](spacing.txt). The script checks the additional table digest.

```sh
python3 -I experiments/overlap-directions/spacing.py
```

[S08](../../SOURCES.md#s08-hawaiian-array) · NOAA Pacific Islands Fisheries Science Center (2022), [HICEAS towed array data edited and annotated for DCLDE 2022, NOAA NCEI](https://doi.org/10.25921/e12p-gj65). See [full terms and detector credits](../hawaii-codas-card.md#source-and-terms), no separate licence assumed. @yesetsissenov supplied the T-1539 tables and the project transcribed NOAA times. No raw input redistributed.
