# T-2940 · Do the other receivers recover both paths of the July 19 overlap?

[Result](../../theories/current/hawaii-twelve-marks.md) · [First plan](plan.md) · [Code](check.py) · [Output](result.txt)

Tested with Python 3.12, NumPy 2.3.5, SciPy 1.17.0 and FFmpeg 7.1.6 on PATH. From the repository root fetch the [original NOAA minute](https://storage.googleapis.com/noaa-pifsc-bioacoustic/1706_FLAC/1706_20170719_013446_862.flac) (~170 MB). The script verifies its compressed SHA-256 from [the original manifest](../far-groups.sha256). It checks the [catalogue](../hawaii-codas.csv), [array](../hawaii-codas-encounters.csv), [earlier timings](../far-groups-codas.csv), [reliability](../hawaii-within-group-ipis.csv) and [pulse table](../who-clicks/codas-voices.csv) before calculation.

```sh
audio=$(mktemp -d)
file=1706_20170719_013446_862.flac
curl -fLsS --retry 3 "https://storage.googleapis.com/noaa-pifsc-bioacoustic/1706_FLAC/$file" -o "$audio/$file"
python3 -I experiments/hawaii-twelve-marks/check.py experiments "$audio"
```

IDs 803/804 are zero-based in hawaii-codas.csv. Times in the output are ms from file start. Positive receiver lag means later arrival than on 5. Correlation uses absolute cosine at each offset with no mean subtraction after filtering. No interpolation of peaks. A 2 ms template has 500 samples before and 500 starting at the center. For the partial-copy check the code intersects exact feasible rate intervals on every chronological matching. Rates preserve order. Expect 5 and 6 joint hits in the primary test and two failed pulse stability checks.

[S08](../../SOURCES.md#s08-hawaiian-array) · NOAA Pacific Islands Fisheries Science Center (2022), [Hawaiian Islands Cetacean and Ecosystem Assessment Survey towed array data edited and annotated for DCLDE 2022, NOAA NCEI](https://doi.org/10.25921/e12p-gj65). See the [data card and terms](../hawaii-codas-card.md#source-and-terms). No separate recording licence assumed. @yesetsissenov supplied the T-1539 catalogue building on @lemonleks' detector. @gulldan measured pulse spacings in T-2686. @lemonleks supplied far-groups timing and @svetamorag published the reliability screen in #1475. No raw input redistributed.
