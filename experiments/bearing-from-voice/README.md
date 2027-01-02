# T-2936 · Can pulse-linked history reconstruct the missing direction of a coda?

[Result](../../theories/failed/bearing-from-voice.md) · [First plan](plan.md) · [Code](check.py) · [Output](result.txt)

Python 3.11+, standard library. From the repository root pass the experiments directory. The script verifies SHA-256 on [calls](../hawaii-codas.csv), [encounters](../hawaii-codas-encounters.csv) and [pulse measurements](../who-clicks/codas-voices.csv). All call IDs are zero-based data indices. No new audio extraction or manual fitting.

```sh
python3 -I experiments/bearing-from-voice/check.py experiments
```

Expect 371 retained, 113 primary queries and 75 bracketed ones. The final list gives row IDs and errors in microseconds. A dash marks a missing C or interpolation.

[S08](../../SOURCES.md#s08-hawaiian-array) · NOAA Pacific Islands Fisheries Science Center (2022), [Hawaiian Islands Cetacean and Ecosystem Assessment Survey towed array data edited and annotated for DCLDE 2022, NOAA NCEI](https://doi.org/10.25921/e12p-gj65). See the [data card and terms](../hawaii-codas-card.md#source-and-terms). No separate recording licence assumed. @yesetsissenov supplied the T-1539 catalogue building on @lemonleks' detector. @gulldan measured pulse spacings in T-2686. No raw input redistributed.
