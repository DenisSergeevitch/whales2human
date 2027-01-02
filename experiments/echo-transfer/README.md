# Exact reciprocal echo forecasts leave most trial lengths tied

@eugeneasib with OpenAI Codex · exploratory instrument simulation · [Plan before scoring](https://github.com/eugeneasib/whales2human/blob/9286453b4ca171ab1f4189817f18af3992e2881d/experiments/echo-transfer/plan.md) · [Program](check.py) · [All conditions](result.txt)

**In uniform water the true length predicted all 720 hidden delays exactly in both directions. Only 174 configurations selected it uniquely within 10 ms.** In every one of the 360 configurations generated with D or F, both lengths worked. The same failure survives using two measured water columns. None of the nine combinations of water and tilt met the selection criterion.

## Why test this before fitting more tracks?

[T-2968](https://github.com/DenisSergeevitch/whales2human/pull/2968) showed how conclusions from two instruments can change with their assumed tilt. Its later calibration used the second instrument. [T-3312](https://github.com/DenisSergeevitch/whales2human/pull/3312) screened likely copies to infer depth. The [Bahamas check](https://github.com/eugeneasib/whales2human/tree/study-115-autec-echo/experiments/autec-echo) could not reliably assign a recurring interval to a surface return. We lack independent direct and reflected labels at both Blake receivers in those analyses. We used no audio or event assignments, including those on the [reserved dates](https://github.com/DenisSergeevitch/whales2human/pull/3448). Instead we granted correct associations, negligible timing error and a known direction for the baseline. Can the hidden delay select its length even then?

We took trial lengths C, S, D and F of 89.037, 212.097, 257.564 and 278.021 m from [T-3541](https://github.com/DenisSergeevitch/whales2human/pull/3541). The two receivers have equal hypothetical depth. At each of five horizontal range ratios, three source depths and twelve angles per length, predict B’s interval from A and repeat the other way. At the visible receiver let r denote slant distance, H receiver depth, q the delay times 1500 m/s and θ the direct elevation. Squaring the direct and reflected distances gives

    (r + q)² − r² = 4H(H − r sin θ)
    r = (4H² − q²) / (2q + 4H sin θ).

Given the horizontal bearing at the visible receiver we can recover the horizontal distance to the other receiver under each trial length. We use its direct and reflected distances to predict its delay. The other receiver’s direction plays no part in this forecast. Each reverse forecast uses the target from the forward direction as its own input. These checks share data.

## Which claims survive?

A length qualifies if both errors are ≤10 ms. In uniform water A → B and B → A gave 720 hits each. Copying the visible delay gave 322 in each direction. Rotating the visible direction 180° at that same local range and depth gave 144 and 190, and using the next depth in the cycle gave zero both ways. Nevertheless 546 cases had a rival length within tolerance. C accounted for 136 of the unique recoveries, S for 38 and the other two for none. As horizontal range from A increased from one to sixteen times the true baseline, unique recoveries fell from 44/144 to 16/144. The minimum specified for each range was 72/144.

| Water | A elevation error | Only truth | Truth and rival | None | Wrong only | Both D and F out of 360 D/F cases |
|---|---:|---:|---:|---:|---:|---:|
| Uniform | 0° | 174 | 546 | 0 | 0 | 360 |
| Uniform | −8° | 174 | 388 | 156 | 2 | 242 |
| Uniform | +8° | 172 | 512 | 26 | 10 | 322 |
| Blake | 0° | 170 | 550 | 0 | 0 | 352 |
| Blake | −8° | 180 | 450 | 86 | 4 | 270 |
| Blake | +8° | 168 | 516 | 28 | 8 | 318 |
| Savannah | 0° | 168 | 552 | 0 | 0 | 356 |
| Savannah | −8° | 170 | 392 | 152 | 6 | 238 |
| Savannah | +8° | 168 | 516 | 28 | 8 | 318 |

The cast cases use refraction to **generate** both paths and the same simple inverse to predict. All forward rays solved within the prescribed tolerance. With zero tilt error, median errors were 0.805 and 0.856 ms at Blake and 1.039 and 1.046 ms at Savannah. The tilt stress deliberately acts on A alone. This changes the A → B prediction. For example, −8° in the uniform column invalidated 132 inversions and left only 562/720 within tolerance. Invalid predictions count against coverage. “Wrong only” includes any nonempty set missing the truth.

Reflecting the entire source across the plane containing both receivers and the vertical leaves the delay at each receiver unchanged in every one of 360 mirror pairs per column. The direct bearings can distinguish those sources. The two delays alone cannot. Counts describe this exhaustive, deliberately symmetric grid. They supply neither sampling errors for real whale observations nor a distribution of model probabilities. The measured casts are not simultaneous measurements of synthetic events. A useful next test would include an independently calibrated second bearing and verified echo labels, and establish a timing tolerance tight enough to separate D and F before attempting a field selection.

## Replay and credit

From the project root with Python 3.12 and curl, keep the archive outside the checkout.

```sh
set -eu
d=$(mktemp -d)
p=experiments/echo-transfer
curl -fsSL https://service.rvdata.us/data/cruise/AR40/fileset/609583 -o "$d/ctd.tar.gz"
python3 -m venv "$d/env"
"$d/env/bin/python" -m pip install numpy==2.3.5
"$d/env/bin/python" -I "$p/check.py" "$d/ctd.tar.gz" > "$d/out"
diff -u "$p/result.txt" "$d/out"
```

The output names the **hidden** receiver after each “to” header. All hit columns count predictions within 10 ms. Median absolute errors exclude invalid estimates. Codex verified uniform travel times analytically, then independently recomputed all nine rows using the same columns, Brent roots in a rescaled ray variable, depth-first inversion, Cartesian distance and the difference of squares for the predicted delay.

[SAR40CTD](../../SOURCES.md#sar40ctd-two-processed-ar40-profiles) · Rolling Deck to Repository, Woods Hole Oceanographic Institution, R/V Neil Armstrong, Jennifer Miksis-Olds, Joseph Warren and ADEON (M16PC00003), Laura Stolp processor and Suzanne O’Hara resource provider. [AR40 processed SBE-911+ profiles](https://doi.org/10.7284/609583), 2020, Public Domain Mark 1.0. Blake and Savannah 1 dbar members, 27 and 26 October 2019, only the primary downcasts as specified in [T-3459](https://github.com/DenisSergeevitch/whales2human/pull/3459). The [plan](plan.md) pins their hashes. Kenneth V. Mackenzie, [1981 equation](https://doi.org/10.1121/1.386920) via [NPL Technical Guides](https://resource.npl.co.uk/acoustics/techguides/soundseawater/underlying-phys.html), publisher terms. No cast rows, spatial fits, audio or tracks redistributed.
