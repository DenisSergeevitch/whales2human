# A fourth Watkins channel corroborated 53 of 75 five-peak sequences

The pilot originally proposed other dates. Only the W04 tables named in the later plan were scored. The [master plan](id-bandcopy-master-plan.md) and [pilot rules](id-bandcopy-watkins-plan.md) fixed the first three file columns for selection and the fourth for checking. Every ten-second block contributed at most one sequence. The fourth column gave **11/24 and 42/51 unique full matches**, averaging 64.09% with equal tape weights. None of the 961 rotations or six signed displacements gave a full match on either tape.

| Tape | Complete blocks | Unique prefixes on first three | Five-peak candidates | Selected blocks | Unique full on fourth | Unique prefix on fourth | Both later peaks |
|---|---:|---:|---:|---:|---:|---:|---:|
| 90009 | 152 | 198 | 99 | 24 | 11 | 19 | 17 |
| 90040 | 167 | 600 | 214 | 51 | 42 | 41 | 40 |

The continuation check kept the fourth-column median delay from the first three peaks and allowed each later peak within 2 ms of it. Its equal-tape rate was 74.63% of all selected blocks. The full check requires all five delays within a single 2 ms range. It can resolve an ambiguous prefix and can reject a continuation with two individually admissible deviations. Three full matches and five prefixes on 90040 were ambiguous, counted as failures in their respective checks.

Across 961 within-block rotations the fourth column gave 15 and 275 unique prefix hits in total, respectively, and zero continuations. The six signed controls gave zero and four prefix hits and zero continuations. No D peak can be reused across selected sequences because rotations preserve membership of each disjoint block. Each tape's observed-minus-control difference therefore equals its observed rate for both outcomes. The rotations preserve local counts and cyclic intervals but can split a train at a block boundary. They reuse observations and do not supply independent trials.

## What is separate

The [W04 producer](w04_master_recount.py) runs its detector on each mono file and exports sample positions before any joint fit. We used those local derived peaks only. The first three lists define each candidate and its digest before the scorer reads column four. The [#2762 clock fit](watkins-masters/lines.csv) between 90040 columns one and three provides the only drift correction. In seconds invert t = 0.002 + 1.000405 s for columns three and four, using the [shared clock](watkins-masters/README.md#four-hydrophones-on-one-clock) assumption. This retrospective correction may include source motion. On 90009 use the nominal sample clock and file order. Physical sensor names and clock calibration are uncertain.

These are reused copies from two dates, with tracks potentially repeated between blocks. The score asks whether the fourth list contains the same timing pattern. It does not choose between named sources or require independent animals. Reflections, electronic leakage and a shared recording artifact could reproduce a pattern too. No master audio, public cuts or reserved four-channel data were opened.

## Reproduction

William A. Watkins Collection, courtesy of the New Bedford Whaling Museum and WHOI. Use the existing [W04 derivative tables](w04-master-recount-plan.md) from [S1818M](../SOURCES.md#s1818m-watkins-master-tapes) by @vsem-azamat at 134c8a46e, verified by SHA-256. No peak rows or sound are redistributed.

[Support and candidate digests](id-bandcopy-master-support.csv) · [Every displacement](id-bandcopy-master-shifts.csv) · [Scorer](id_bandcopy_master.py) · [Alternate enumeration](id_bandcopy_master_check.py). The alternate search over delay combinations reproduced both digests and every fourth-column count.

```sh
python3 -IB experiments/id_bandcopy_master.py
python3 -IB experiments/id_bandcopy_master_check.py
```

[Simultaneous alternatives](id-bandcopy-rivals.md) occurred without shared peaks in just two blocks on one tape. We stopped before comparing their fourth-channel matches.
