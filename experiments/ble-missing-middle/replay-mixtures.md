# Replay the known-input controls

[Results](mixtures.md) · [First plan](mixture-plan.md) · [Cancellation plan](cancel-plan.md) · [Natural examples](../../theories/current/ble-missing-middle.md)

## Read the published decisions

Run at repository root with Python 3.9 or later. No downloads or extra packages needed. Every line printed below is computed from paired trial decisions. Percentages give each nonempty file pair equal weight.

```sh
p=experiments/ble-missing-middle
for dir in "$p" "$p/test"
do
    python3 -I "$p/summarize.py" "$dir/mix.csv"
    python3 -I "$p/summarize.py" --cancel "$dir/mix.csv"
done
```

- `mix.csv` in this folder holds the original 2023/24 test of a hidden hydrophone and development data for cancellation. `test/mix.csv` holds the 2022 and Virginia Canyons tests. `year` means deployment ID. The [first](donors.csv) and [second](test-files.csv) file lists supply the block's two recordings in A/B order. `selection.csv` in each folder gives non-echo marks of the listed track, fully eligible centres and ranks selected per file. Pair only equal one-based ranks, with directions at least 20° apart.
- `a,b` are zero-based centre sample indices. `ms` gives absolute spacing (A earlier on odd ranks), `db` the relative level of B after normalization. Read all flags as strings to preserve leading zeroes. A decision is 1 for both, 0 otherwise, −1 for abstention (miss), `-` for unscored. At 32 ms only peak picking was run.
- `dual,Aonly,Bonly,noise,copy,reverse` are held-out hydrophone decisions in the six [conditions](mixture-plan.md#mix-and-control). `tests` gives two bits for the mixture meeting the relative and absolute error limits, respectively. `both,onlyA,onlyB,background,delayed,conjugate` are the corresponding cancellation decisions. `decoy` substitutes the response of the later-file donor at `otherblock,othercentre` for the B template, leaving the mixture untouched.
- `peaks,A,B,N,C` are the five peak-picker results (mixture, A only, B only, backgrounds only, delayed copy). The first two bits indicate both expected directions found at 8 and 2 ms peak spacing. For A and B the last two bits indicate multiple nearby peaks at 8 and 2 ms regardless of direction. These solo counts pool two opportunities per setting. The `multi8,multi2,pair2` columns in the summaries count multiple peaks at 8 and 2 ms, then both expected directions at 2 ms in the solo controls.
- `mix-result.txt` and `cancel-result.txt` give block, level and spacing breakdowns. `model` denotes the named method, `rev` the reversed B control, `skip` abstentions on the mixtures. For descriptive uncertainty on cancellation resample the observed blocks with replacement at their original count, 20,000 times per deployment (Python `Random(3326).choices`), and show the middle 95%. This post hoc measure describes sensitivity to the available blocks. It does not capture uncertainty about deployment selection, repeated whales or acoustics elsewhere.

## Rebuild from source

Use [Set up](README.md#set-up) first and stay in the same shell. These reads total about 4.9 GB from the public [T-2986 release](https://github.com/lemonleks/whales2human/releases/tag/whale-minutes) and the [NOAA archive](https://www.ncei.noaa.gov/products/passive-acoustic-data). The script checks table SHA-256 values, reselects the exact list from the summaries and verifies byte count and base64 MD5 for every recording before processing. Check the [credits and use terms](#sources).

```sh
release=https://github.com/lemonleks/whales2human/releases/download/whale-minutes
base=https://storage.googleapis.com/noaa-passive-bioacoustic
for setname in development test
do
    if [ "$setname" = development ]; then
        list="$p/donors.csv"
        ref="$p"
    else
        list="$p/test-files.csv"
        ref="$p/test"
    fi
    raw="$d/$setname"
    out="$d/$setname-out"
    mkdir -p "$raw"
    tail -n +2 "$list" | cut -d, -f1 | sort -u | while read -r id
    do
        curl -fsSL --retry 3 "$release/$id.parquet" -o "$raw/$id.parquet"
    done
    tail -n +2 "$list" | while IFS=, read -r deployment block file size digest
    do
        id=$(printf '%s' "$file" | cut -c5-7)
        case "$deployment" in
            2023|2024) folder="aeon/audio/aeon1-nec/aeon_aeon1-nec_amar$id.1-2-3-4.16000" ;;
            2022) folder=aeon/audio/aeon1/aeon_aeon1_amar511.1-2-3-4.16000 ;;
            VAC2019-510) folder=adeon/audio/vac/adeon_vac_amar510.1-2-3-4.16 ;;
            *) exit 1 ;;
        esac
        curl -fsSL --retry 3 "$base/$folder/audio/$file" -o "$raw/$file"
    done
    "$py" -IB "$p/mixtures.py" "$raw" "$out" "$setname"
    "$py" -IB "$p/summarize.py" "$out/mix.csv" > "$out/mix-result.txt"
    "$py" -IB "$p/summarize.py" --cancel "$out/mix.csv" > "$out/cancel-result.txt"
    for result in selection.csv mix.csv mix-result.txt cancel-result.txt
    do
        diff -u "$ref/$result" "$out/$result"
    done
done
```

Expect empty diffs. The [predictor](predict.py) uses the leave-one-out residual identity and the two singular values from the three-channel Gram matrix to avoid repeated small fits. [Cancellation](cancel.py) uses the leading eigenvector of the locally averaged four-channel correlation matrix. [Mixture construction](mixtures.py) runs the original detector at both spacings on the same samples. No manual annotation.

The [post hoc checks](stress.md) use the same files. In [stress.txt](stress.txt) the first three percentages are the average pass rate for unrelated templates, the rate with at least one passing rival, and the rate with the original B strictly highest. The next four compare the original to the single nearest rival. The last five give recovery with the indicated midpoint timing errors, averaging both signs.

```sh
"$py" -IB "$p/stress.py" "$d/development" "$d/test" > "$d/stress.txt"
diff -u "$p/stress.txt" "$d/stress.txt"
```

To check the old Blake cases as well, run the [two Blake download steps](README.md#rebuild-the-cases-from-clicks) including the FLACs first. The output shows both models' decisions per pair, the lag margins and gap masks, and the shifted comparisons sharing the original strata. The last table gives four flank placements in order, first train's earlier and later flank then the second train's.

```sh
"$py" -IB "$p/blake.py" "$d" "$d/flac" > "$d/blake.txt"
diff -u "$p/blake.txt" "$d/blake.txt"
```

## Sources

University of New Hampshire and JASCO Applied Sciences, [S-AEON](../../SOURCES.md#s-aeon-aeon-recordings), [AEON Raw Passive Acoustic Data](https://doi.org/10.25921/3xxc-dy12) (2025), and ADEON team, [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive), [ADEON Raw Passive Acoustic Data](https://doi.org/10.25921/0ysj-0c90) (2020). NOAA NCEI, accessed 26 December 2026. See the ledger for terms including the conflicting AEON catalogue flags. No source recordings included. [@lemonleks's tables](../../tools/whale-minutes.md) supply the donor locators, eligibility and array calibration from [@abarsegov's detector](../adeon/lander.py) and subsequent work. We used the click-based day flag only. See [additional Blake credits](README.md#provenance). The two-channel cancellation identity is related to [Tong & Perreau (1998), Fig. 5](https://doi.org/10.1109/5.720247).
