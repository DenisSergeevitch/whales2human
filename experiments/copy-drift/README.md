# T-2938 · Does allowing delay drift improve the acoustic copy test?

[Result](../../theories/failed/copy-drift.md) · [First plan](plan.md) · [Code](check.py) · [Output](result.txt)

Tested with Python 3.12, NumPy 2.3.5, SciPy 1.17.0 and FFmpeg 7.1.6 on PATH. From the repository root download the ten original NOAA files in [manifest.csv](manifest.csv) to a separate folder. About 1.8 GB. The script verifies compressed SHA-256, checks [calls](../hawaii-codas.csv) and [geometry](../hawaii-codas-encounters.csv), decodes each 60 s file as six channels at 500 kHz, and uses the first and second receiver of its zero-based pair.

```sh
audio=$(mktemp -d)
tail -n +2 experiments/copy-drift/manifest.csv | cut -d, -f4 | while read -r url
do
    curl -fLsS --retry 3 "$url" -o "$audio/${url##*/}" || exit 1
done
python3 -I experiments/copy-drift/check.py experiments "$audio"
```

Use the detector's integer-second clock. In particular row 1780 starts 1.921 s into the 19:35:27 file, sufficient for the 1.5 s search without stitching. Receiver two uses the same mark centers for both copies. No channel-specific realignment. Lag predictions round to nearest .02 ms before the tolerance search. The code prints flags when flag and tested columns coincide. Expect 13 flags and 12 assignments at each width. Scores are medians across marks, then across runs. The median gain is paired before pooling.

[S08](../../SOURCES.md#s08-hawaiian-array) · NOAA Pacific Islands Fisheries Science Center (2022), [Hawaiian Islands Cetacean and Ecosystem Assessment Survey towed array data edited and annotated for DCLDE 2022, NOAA NCEI](https://doi.org/10.25921/e12p-gj65). See the [data card and terms](../hawaii-codas-card.md#source-and-terms). No separate recording licence assumed. @yesetsissenov supplied the T-1539 catalogue building on @lemonleks' detector. No raw input redistributed.
