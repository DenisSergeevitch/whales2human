# T-2949 · Does an Ali-only reference separate his clicks from Daren’s on another recording?

[Report](../../theories/failed/ali-one-reference.md) · [Plan](plan.md) · [Code](check.py) · [Output](result.txt)

## Permission check

On 25 December 2026 I checked the [CIAN dataset index](https://cian.lis-lab.fr/pub/CIANSCAPE/JASA_Physeter_VocalSparring/), its [audio directory](https://cian.lis-lab.fr/pub/CIANSCAPE/JASA_Physeter_VocalSparring/01_data/raw_audio/) and the [notebooks README](https://cian.lis-lab.fr/pub/CIANSCAPE/JASA_Physeter_VocalSparring/02_notebooks/README.md) (SHA-256 `31a48e8dae7ef014235cf332838d78a0148a38f900e3eec57c8bbfde652cc183`). I found no explicit recording licence there. The authors' [Data Availability, p. 34](https://arxiv.org/pdf/2609.12593v1#page=34) identifies the raw audio for both sessions and describes public access. The [Zenodo DOI given there](https://doi.org/10.5281/zenodo.21891186) and [DataCite lookup](https://api.datacite.org/dois/10.5281/zenodo.21891186) returned 404 during this check. Direct Zenodo access was restricted on this network. This leaves reuse terms **unverified**. The preprint's own licence does not settle the audio question.

The exact scope to confirm with CIAN/LIS is local download and analysis of `20230504_081356UTC_V12.wav` and `20230504_085452UTC_V12.wav` for scientific verification and publication of aggregate metrics only. Match both hashes in [inputs.sha256](inputs.sha256). The reference windows cover scenes 1 and 2 of 081356 and scene 7 of 085452. Checking the test windows alone cannot verify the spectral result. Coordinate through the [existing Toulon contact](https://github.com/DenisSergeevitch/whales2human/issues/1062#issuecomment-7970625842) before any request. The [earlier inquiry](https://github.com/DenisSergeevitch/whales2human/pull/26#issuecomment-7888118210) concerned another paper and supplies no permission here. No new request sent.

## Replay with authorised inputs

Use only if you have permission to obtain and analyse the inputs. Keep all source files local.

Python 3.12, NumPy 2.3.5. From the repository root use [the CIAN release](https://cian.lis-lab.fr/pub/CIANSCAPE/JASA_Physeter_VocalSparring/), [data dictionary](https://cian.lis-lab.fr/pub/CIANSCAPE/JASA_Physeter_VocalSparring/02_notebooks/README.md) and [manifest](inputs.sha256). The program verifies all input SHA-256 digests.

```sh
d=$(mktemp -d)
base=https://cian.lis-lab.fr/pub/CIANSCAPE/JASA_Physeter_VocalSparring/
tr -d '\r' < experiments/ali-one-reference/inputs.sha256 | while read -r digest file
do
    mkdir -p "$d/$(dirname "$file")" || exit 1
    curl -fsSL --retry 3 "$base$file" -o "$d/$file" || exit 1
done || exit 1
python3 -I experiments/ali-one-reference/check.py "$d"
```

The two original 256 kHz WAVs total about 494 MB. The script reads four-millisecond windows from the original PCM. It reports primary H1 (column 1), H2 (column 4) and H0 (column 0). Reference medians and RMS distances use the same scale within each comparison. The 3 dB subset is taken after pairing. Expect 73 primary pairs and equal-scene accuracy .52597. Scenes with no pairs contribute no score.

[S130](../../SOURCES.md#s130-mauritius-sparring) · Lara Berkenbaum, Hervé Glotin, François Sarano, Walter M. X. Zimmer, Véronique Sarano, Olivier Adam and Pascale Giraudet, [2026 preprint v1](https://arxiv.org/abs/2609.12593v1). Fieldwork and video credited to Longitude 181, Un Océan De Vie and Label Bleu Productions. The authors supplied the tracks and audiovisual validation. @Shalimov04 pinned the tables in T-2545. No separate reuse terms identified. No raw inputs redistributed.
