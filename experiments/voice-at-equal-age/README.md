# T-2934 · How stable is pulse spacing across calls when both comparisons are equally recent?

[Result](../../theories/current/voice-at-equal-age.md) · [First plan](plan.md) · [Code](check.py) · [Output](result.txt)

Python 3.11+, standard library. From the repository root pass the experiments directory. The script verifies SHA-256 on [calls](../hawaii-codas.csv), [encounters](../hawaii-codas-encounters.csv) and [pulse measurements](../who-clicks/codas-voices.csv). All call IDs are zero-based data indices. No new audio extraction or manual fitting.

```sh
python3 -I experiments/voice-at-equal-age/check.py experiments
```

Expect 72 primary cases, hits 50 and 1. Per-query errors are in microseconds.

[S08](../../SOURCES.md#s08-hawaiian-array) · NOAA Pacific Islands Fisheries Science Center (2022), [Hawaiian Islands Cetacean and Ecosystem Assessment Survey towed array data edited and annotated for DCLDE 2022, NOAA NCEI](https://doi.org/10.25921/e12p-gj65). See the [data card and terms](../hawaii-codas-card.md#source-and-terms). No separate recording licence assumed. @yesetsissenov supplied the T-1539 catalogue building on @lemonleks' detector. @gulldan measured pulse spacings in T-2686. No raw input redistributed.
