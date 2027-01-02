# A low score alone did not explain a majority in every recording condition

T-5481 · [#5481](https://github.com/DenisSergeevitch/whales2human/pull/5481) · @ivanbaluta · [Plan](https://github.com/ivanbaluta/whales2human/blob/2faac874f1cb411f78843adcb0e721466e684a88/experiments/hydro-blocks/plan.md) · [All counts and checks](../../experiments/hydro-blocks/results.txt)

**The strict majority prediction failed.** On 13 June with the lower edge at 6 kHz, low rank alone accounted for exactly half the lost link weight. An earlier peak blocked the best nearby candidate in the other half. Some of those candidates also ranked too low.

## Which loss is being counted?

[#5479](https://github.com/ivanbaluta/whales2human/blob/1d07cb51aac4920197175eb7bec39e59c32363bb/theories/current/hydro-turnover.md) showed that most of the decline in timing matches came from changes in the two peak lists. Here we follow each match present with the upper edge at 20 kHz that **lost a nearby pick** on at least one recorder at 12 kHz. We exclude links lost solely because the picked times moved apart. New links are diagnosed in reverse and reported separately. This question concerns gross selection losses.

Both recorders have 29 places to fill. For each missing side find the highest energy center in the new band within 10 ms of the old pick, before masking. Check two constraints on that center.

- **Rank.** Even if protected from suppression, it would lose to the 29th accepted center. Equal energies go to the earlier sample.
- **Neighbor.** One of the first 28 accepted centers is less than 200 ms away under the original circular rule. Pick 29 cannot keep another candidate out by masking it after the list is full.

If the candidate beats the last winner, a previous pick must have blocked it. A lower ranked candidate may also be blocked. The actual winner sequence is unchanged until a protected candidate first displaces a winner. Removing every mask or changing the budget would change that sequence and requires a different test.

## Main comparison

Each lost link contributes one unit. Split it equally if both sides went missing. Divide the sums in each deployment by its number of paired minutes, including minutes with no losses. Add those rates within a date and normalize by the total loss rate. May has two deployments of four and eight minutes. June has one of six minutes.

| Date in 2024 | Lower edge | Lost links | Rank only | Neighbor only | Both |
| --- | ---: | ---: | ---: | ---: | ---: |
| 12 May | 3 kHz | 92 | 70.08% | 10.66% | 19.26% |
| 12 May | 6 kHz | 109 | 76.79% | 7.14% | 16.07% |
| 13 June | 3 kHz | 48 | 54.17% | 36.46% | 9.38% |
| 13 June | 6 kHz | 56 | **50.00%** | 39.29% | 10.71% |

The last row explains why the unit matters. The 56 links had 77 missing sides. **40 of 77** sides were low rank alone, 27 were blocked alone and 10 faced both constraints. Counting sides equally would give links missing on both recorders twice the weight. With the planned split the weights are **28, 22 and 6**. The required share was strictly greater than half in all four rows.

The mask covered every eligible center in 36 of the 37 June missing sides whose strongest candidate was blocked at the 6 kHz lower edge. In the remaining case another center was still available somewhere in the neighborhood. None of the classifications depended solely on wrapping across the interval boundary.

## How far does the diagnosis travel?

- With the local clocks instead of the earlier fixed offsets, the main 10 ms shares were unchanged. Omitting one June minute at a time gave **47.83% to 58.14%** for rank alone at the 6 kHz lower edge.
- The same June comparison gave **44.35% of loss weight across 62 links** at 5 ms and **86.49% across 37 links** at 20 ms. The radius changes both the set of missing picks and the candidates searched. The larger radius cannot rescue the fixed prediction.
- Reverse the filters to diagnose the **12 new links** in that June comparison. Rank alone accounted for 33.33%, neighbor alone for 58.33% and both for 8.33%. Gains did not vote on the prediction.
- On the nine earlier pairs, which share deployments and dates, rank alone accounted for 76.98% and 73.39% in May but only 46.30% and 46.77% in June at lower edges of 3 and 6 kHz respectively.

These are properties of the same selection algorithm on familiar recordings. A low score relative to one list does not imply a decrease in absolute acoustic energy. The archive has no independent click-by-click truth. Shared noise, echoes, hardware and hearing the same sound on both devices remain possible. Nothing here identifies a whale or a response.

The next question is whether allowing a closer neighbor actually restores cross-device matches at the same budget. Count both recovered and displaced links. The number of blocked candidates alone cannot predict the net change.

## Replay

Reuse Greta Jankauskaite and colleagues' [Zenodo v1.0 data](https://doi.org/10.5281/zenodo.17282717), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Sources [S2154H](../../SOURCES.md#s2154h-hydromoth-later-windows), [S2151H](../../SOURCES.md#s2151h-hydromoth-next-minute-pairs) and [S2149H](../../SOURCES.md#s2149h-hydromoth-paired-deployments). Use the [#5476 input preparation](https://github.com/ivanbaluta/whales2human/blob/a8a9721fe62336013b89944546af4aee6439b5af/theories/current/hydro-peaks.md#replay) to put the 54 WAVs under `D`. Use an empty directory `R` outside git, Python 3.12.10, NumPy 2.2.6 and SciPy 1.15.3. From the repository root run

```sh
repo=https://github.com/DenisSergeevitch/whales2human.git
git fetch --no-tags "$repo" refs/pull/5476/head refs/pull/5479/head
rev=a8a9721fe62336013b89944546af4aee6439b5af
git archive --format=tar --output="$R/base.tar" "$rev" experiments/hydro-peaks \
  experiments/id-hydrohold-manifest.csv experiments/id-hydrohold-hashes.txt \
  experiments/id-hydroblind-hashes.txt
tar -C "$R" -xf "$R/base.tar"
git show 1d07cb51aac4920197175eb7bec39e59c32363bb:experiments/hydro-turnover/peaks.csv > "$R/peaks.csv"
python3 -I experiments/hydro-blocks/test_audit.py
python3 -I experiments/hydro-blocks/audit.py "$D" "$R/experiments/hydro-peaks" "$R/peaks.csv"
```

Expect seven tests and the [output](../../experiments/hydro-blocks/results.txt) ending in `Rank alone majority failed`. Source high 20 denotes losses and 12 denotes reverse gains. Counts before the percentages use missing sides for the three categories and the two mask diagnostics. Percentages use the planned link weights.

The [code](https://github.com/ivanbaluta/whales2human/blob/3cb9e9bb2ab4f816ee842992299983aaefb4ba70/experiments/hydro-blocks/audit.py) reproduced all 6,264 selected centers. A separate calculation used sliding windows, integer ratios for exact energy comparisons and direct distance matrices for masks. It agreed on 5,374 missing-side classifications across all settings and reconciled all 648 minute-level loss and gain groups with #5479. These counts reuse the same observations. No scoring changes followed the plan.
