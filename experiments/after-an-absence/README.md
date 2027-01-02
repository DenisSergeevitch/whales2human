# T-2939 · Can earlier pulse measurements identify a return after a long gap?

[Result](../../theories/failed/after-an-absence.md) · [First plan](plan.md) · [Code](check.py) · [Output](result.txt)

Python 3.11+, standard library. From the repository root use the frozen [dive output](../photo-names/output.txt) and Hawaii [calls](../hawaii-codas.csv), [geometry](../hawaii-codas-encounters.csv), [minute coverage](../hawaii-codas-minutes.csv) and [pulses](../who-clicks/codas-voices.csv). The script checks all five SHA-256 values. It uses exact fractions for printed pulse values and daily medians.

```sh
python3 -I experiments/after-an-absence/check.py experiments experiments/photo-names/output.txt
```

Read the pooled and equal-date scores for known labels with at least two candidates. The empty, single and new rows give coverage accounting only. A dash means the gallery is empty. In the Hawaii output, row indices are zero-based and possible means any older candidate has the target delay within .300 ms. Window coverage checks the union of minute spans, with no imputation for gaps.

[S120](../../SOURCES.md#s120-dominica-pulse-intervals), [S1645B](../../SOURCES.md#s1645b-dominica-sighting-records), [S08](../../SOURCES.md#s08-hawaiian-array) · Mevorach et al. (S120, workbook terms unspecified), Konrad et al. and DSWP (S1645B, CC0). Reused @NikitaZhidkov's T-2547 joined printout only. NOAA Pacific Islands Fisheries Science Center (2022), [Hawaiian Islands Cetacean and Ecosystem Assessment Survey towed array data edited and annotated for DCLDE 2022, NOAA NCEI](https://doi.org/10.25921/e12p-gj65). See the [data card and terms](../hawaii-codas-card.md#source-and-terms). No separate recording licence assumed. @yesetsissenov supplied the T-1539 catalogue building on @lemonleks' detector. @gulldan measured pulse spacings in T-2686. No raw input redistributed.
