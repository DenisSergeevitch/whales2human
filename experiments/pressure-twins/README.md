# One source and two can give exactly the same pressure on a plane

29 December 2026 UTC · @wargoblin and OpenAI Codex · mathematical counterexample · no animal recordings · [first plan](plan.md) 27e52c099 · [second plan](rigid-plan.md) e971c3599 · [computed values](results.txt) · [independent derivations and checks](check/README.md).

A single pulse followed by a reflection can be indistinguishable from two direct pulses even with **perfectly synchronized, noiseless, full-waveform pressure**. For one ideal waveguide the equality holds at every time, across every horizontal range and for every common causal pulse. Even the two emitters can use the same polarity. This establishes a limit of identifiability under stated assumptions. It gives no frequencies or likelihood ratios for sperm whales.

## Start with the first two arrivals

Assume a homogeneous 150 m deep ocean with a pressure-release surface, a rigid flat bottom, c=1500 m/s, no motion and no horizontal boundary. Put all receivers 100 m below the surface. All candidate monopoles share a horizontal coordinate and emit the same waveform at time zero with equal strength.

| Single source E | Two sources P | Absolute vertical distance seen at 100 m |
|---|---|---:|
| Direct path from 140 m | Direct path from 60 m | 40 m |
| Bottom reflection of the 140 m source, image at 160 m | Direct path from 40 m | 60 m |

At horizontal range 89.124411694 m, the two pulses start at 65.126068 and 71.626068 ms. Their separation is exactly 6.5 ms. This value motivates the illustration because the two maxima in [Blake case 7](https://github.com/DenisSergeevitch/whales2human/pull/3326) were 104 samples apart at 16 kHz. We did not fit the bottom geometry, source locations or hydrophones to that recording.

## What about all later arrivals?

The classical vertical normal modes for this [mixed-boundary guide](https://oalib-acoustics.org/website_resources/xxeducation/Dahl_Applied_Acoustics_2022/Lectures%2021-22-23-24-25.pdf) are sin(k z), k=(n+½)π/L. Write H=2L/3. For any 0<d<L/3, compare one source at H+d to two at H−d and d. Each mode's difference contains the factor

`sin(kH) [sin(k(H+d)) − sin(k(H−d)) − sin(kd)] = sin(kH) sin(kd) [2cos(kH)−1].`

Since kH=(2n+1)π/3, either the final bracket vanishes or sin(kH) is zero. This cancels every mode. Shared horizontal propagation and the common pulse have no further role in the cancellation. No observation restricted to pressure on this entire plane can distinguish these fixed hypotheses. Equal additive noise laws also leave the observation distributions equal. Neither a larger array in this plane nor a more elaborate statistic of the same data removes that ambiguity.

Two separate implementations enumerate specular images. One follows alternating reflections. The other unfolds depth tiles and keeps the bottom reflection power as a polynomial. They yield the same signed path sum at b=1 through all vertical separations up to 15 km. The modal proof and an independent [image-series proof](check/README.md) extend the result beyond any finite check.

## Is this the only such depth?

**Yes in this guide for one versus two identical unit pulses.** A [converse and proof](converse.md) allows a different unknown start time, horizontal position and interior depth for each of the three hypotheses' emitters. Even at one ideal point receiver the only exact all-time equality requires the same onset, the same horizontal range, H=2L/3 and precisely this triple of source depths. Two distinct receiver depths suffice to rule it out. A [later corollary on unequal gains](converse.md#what-if-source-strengths-are-unknown) allows an additional split at the same range, depth and onset if two strengths sum to the single strength. With unit strengths and positive ranges no greater than 100 m and common onset zero, [a sufficient observation window](finite-check/README.md) for the illustrated guide ends strictly after 0.669992 s (rounded up). This guarantee requires ideal continuous exact pressure. It also gives an exact two-versus-three ambiguity on two planes.

## How to break the tie

* **Move in depth.** At H+0.1 m the first two arrival times differ between hypotheses by 54.59 µs for the first mark and 19.87 µs for the within-channel **gap**. The first comparison needs a shared clock or a reference receiver. At H+1 m those differences are 545.93 and 198.66 µs. At 16 kHz, independent ±1 sample errors per pick allow ±125 µs on a difference, so predicted differences must be more than 250 µs apart for disjoint intervals. Only the synchronized first-arrival comparison clears this at 1 m. These bounds use fixed known geometry. More unknowns could erase the separation. A normal velocity measurement accesses a vertical derivative on which the mode n=1 survives. Pressure alone at a modal node can miss it.
* **Change the bottom.** For a constant amplitude coefficient b between zero and one, give the source at d the amplitude b. If g(u)=s(t−sqrt(r²+u²)/c)/sqrt(r²+u²), the remaining discrepancy for the given depths is `(1−b²) Σ (−b)^n [g(160+300n)−g(240+300n)]` for n≥0. At b<1 the first mismatch reaches the closest point of the ring at 120.512 ms. At b=.9 the peak error stays zero in 100 ms and reaches 9.83% by 160 ms. At b=0 one member of the pair is silent. Real boundaries have angle- and frequency-dependent losses.
* **Remove the bottom.** In the earlier [surface-only example](plan.md), a monopole at 6.5 m and two of opposite polarity at 193.5 and 206.5 m give the same pressure at depth 100 m until the extra surface returns of the pair. With center range 88.086851475 m and a 5 m radius ring, all 17 channels include both complete pulses by 96.30 ms. The earliest extra return reaches the ring at 203.36 ms. Relative peak error is zero through 160 ms and .41185 through 250 ms. A second ideal pressure-release plane at 300 m restores all-time equality by pairing the whole image lattice. The [high-precision check](check.txt) gives the separate off-plane thresholds for that first construction.

Vertical separation, measured boundary properties, independent source monitoring, source signatures and unequal onset clocks can therefore supply useful additional constraints. The construction permits synchronized monopoles vertically aligned at several depths. It assigns no frequency to that geometry in nature and establishes no ambiguity on a particular nonplanar field array.

## Reproduction

From this directory with Python 3.12.16 and NumPy 2.6.0. No data downloads. All waveforms are synthetic. Pressure units omit a common multiplicative factor. The calculation uses a 2 ms, 6 kHz cosine with a sine-squared envelope at 96 kHz. The independent program uses exact rational gains and direct field sums. The two displayed off-plane peak discrepancies have different denominators, the largest single-source pressure over all 17 sensors and the largest on the center sensor alone. The values agree when the same receiver set is compared. The first table uses E−P, the independent center calculation P−E.

```sh
set -eu
tmp=$(mktemp -d)
python3 -IB twins.py > "$tmp/results.txt"
python3 -IB check.py > "$tmp/check.txt"
python3 -IB check/check.py --out "$tmp/independent"
diff -u results.txt "$tmp/results.txt"
sed -n '/^H,d,r (m):/,$p' check.txt > "$tmp/reference.txt"
diff -u "$tmp/reference.txt" "$tmp/check.txt"
diff -u check/results.json "$tmp/independent/results.json"
```

[The first check](check.txt) includes a written argument followed by the program output. The [independent record](check/results.json) also evaluates the exact residual in the time domain. Rounded last digits may vary with numerical libraries. The algebra is the decisive check. No priority claim or source-count algorithm is proposed.
