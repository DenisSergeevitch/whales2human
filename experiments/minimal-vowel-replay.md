# Replay the within-wearer a/i screen

[T02 · #1312](../theories/current/minimal-vowels.md) · [Plan](minimal-vowel-plan.md)
· [Overlap checks](minimal-vowel-audit.md)

Run from the root with Python 3.12. Keep D outside the checkout.
The four tables and seven tag files are checked against the pinned
digests in [#58](spectral_entry.py), [#215](spectral_change.py) and
[inputs.sha256](inputs.sha256). The second program reads the first
program's candidate list and reopens the original tables and sensors.
No manual reclassification. The output CSV includes candidate comparisons
before the label-agreement, timing and posture cuts.

```sh
D=$(mktemp -d)
mkdir "$D/S06"
python3 -m venv "$D/env"
. "$D/env/bin/activate"
python3 -m pip install numpy==2.5.5 scipy==1.18.1
f=dswp-2014-2016-retagged-maor-2025.csv
curl -fLsS "https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/$f" -o "$D/$f"
for f in codamd.csv codasp.csv; do
  curl -fLsS "https://raw.githubusercontent.com/Project-CETI/coda-vowel-phonology/be751b8761c87813754dba10ad7068a9e71367c0/$f" -o "$D/$f"
done
curl -fLsS https://osf.io/download/eqvt5/ -o "$D/clickspec.csv"
while read -r tag id; do
  curl -fLsS "https://elsevier.digitalcommonsdata.com/public-files/datasets/msvscjgtfp/files/$id/file_downloaded" -o "$D/S06/sw${tag}prh10.mat"
done <<'TAGS'
14_106a 2c31b89a-60b6-49cf-8d41-097e9b534d3e
14_114b 389922a9-6923-407e-8d69-f834061e4108
14_119b aee25f53-1201-420d-abaf-8125b012f5c8
15_061b 85d44da1-2cd0-4687-88bf-d35bede7abf4
15_078a db5224fd-a9de-4309-a43d-734e19d1a3d3
15_085a 20d25476-9dbb-46b5-bffc-28552848707f
15_090a b3458fd3-b4bd-416a-ac1f-814f1c34def1
TAGS
python3 -I experiments/minimal_vowels.py "$D" "$D/pairs.csv"
python3 -I experiments/minimal_vowel_check.py "$D" "$D/pairs.csv"
```

Expect 572 agreed calls, `primary 6 2 [0, 0, 0, 0, 0, 2, 0]`,
`follow-up 0`, `wide 21 5`, five wider comparisons without
marked overlap yielding three disjoint pairs, then `both isolated 0`,
`both in time 0` and `disjoint choices 8` on the primary comparisons.
The identifiers count the header as row one of the pinned S19A CSV.
