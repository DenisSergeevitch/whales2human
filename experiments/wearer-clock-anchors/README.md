# T-3054 · Can new wearer clocks supply anchors for a second tag on a labelled coda?

[Report](../../theories/failed/wearer-clock-anchors.md) · [Plan](plan.md) · [Code](check.py) · [Output](result.txt)

Python 3.11+ standard library. From the repository root, place authorised local copies as `S19A.csv` and `clall.txt` in a temporary directory. The programs verify all three digests in [the plan](plan.md) before analysis.

```sh
d=/path/to/local/inputs
p=experiments/wearer-clock-anchors
python3 -I "$p/check.py" "$d/S19A.csv" "$d/clall.txt" experiments/behaviour-labels/deployments.csv > "$d/out"
diff -u "$p/result.txt" "$d/out"
mkdir -p "$d/experiments/behaviour-labels"
cp experiments/behaviour-labels/deployments.csv "$d/experiments/behaviour-labels/"
python3 -I "$p/verify/independent.py" "$d" > "$d/other"
diff -u "$p/verify/results.txt" "$d/other"
python3 -I "$p/verify/controls.py"
```

Expect no differences and a passing synthetic check. The primary control list counts unique hits, the independent output includes any hit as well. No change to the frozen test. Rows with zero duration do not affect either count.

- [S19A](../../SOURCES.md#s19a-retagged-deployment). Maor Assayag, Shane Gero, Orr Paradise and Roee Diamant (2026), Dominica Sperm Whale Project (DSWP), [retagged CSV](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv). Separate dataset terms unverified.
- [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales). Tiago A. Marques and the tag teams including DSWP. Use clall.txt under Related Files in the [2024 supplement](https://github.com/TiagoAMarques/SpermWhaleCueRates/blob/f35af43d1978877a95bf832dc5c2b2725512b377/SpermWhaleCueRatesSuppPub1.Rmd). Separate licence unverified. No source rows redistributed.
- [S06](../../SOURCES.md#s06-depth-and-posture). Ellen Jacobs and colleagues, DSWP, [v2, CC BY 4.0](https://doi.org/10.17632/msvscjgtfp.2). Use only @yesetsissenov's [T-1632 bounds](../behaviour-labels/deployments.csv) and the [published offsets](https://github.com/vectorvp/whales2human/blob/4a51452e326f5fcc747bb27c4c67ab9172916b7b/theories/current/tag-names.md) of @vectorvp, including the camera correction. No photo refit or new acoustics.
