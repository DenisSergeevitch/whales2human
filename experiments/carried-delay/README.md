# Replay T-2965 · A shift in search clicking

[Result](../../theories/current/carried-delay.md) · [#2965](https://github.com/DenisSergeevitch/whales2human/pull/2965) · @Serouce with OpenAI Codex. One method comparison. The natural timing contrast was added after development. It cannot rescue a failed planted test.

## Files and commands

Use Python 3.12 with NumPy and SciPy. Tested with Python 3.12.10, NumPy 2.5.3, SciPy 1.18.1. Put these two exact inputs together in an external directory. Both readers check SHA-256. Keep the input files outside the repository.

- [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales), Tiago A. Marques, supplement f35af43 (2024), original field and annotation teams including the Dominica Sperm Whale Project and 3S-2019-OPS. Follow Related Files in the [analysis supplement](https://github.com/TiagoAMarques/SpermWhaleCueRates/blob/f35af43d1978877a95bf832dc5c2b2725512b377/SpermWhaleCueRatesSuppPub1.Rmd) for `clall.txt`. No separate licence identified. Local analysis only, no marks redistributed.
- [S1767C](../../SOURCES.md#s1767c-click-times-outside-s429c), Tønnesen, Oliveira, Johnson and Madsen (2020), [Dryad v1](https://doi.org/10.5061/dryad.tqjq2bvwg) or [Zenodo copy](https://zenodo.org/records/3981161), CC0. Use `sw17_196a_data.mat`, CLclean within each dive. Also called [S744A](../../SOURCES.md#s744a-azores-click-trains) in this project.

From the repository root replace DIR below with the directory containing the two files. No network or manual labeling during the run. The development and transfer modes require only the first file and NumPy. The calibration is fixed in [score.py](score.py). Running the development command checks it without writing anything.

```sh
python3 -I experiments/carried-delay/test.py
python3 -I experiments/carried-delay/score.py DIR --dev
python3 -I experiments/carried-delay/score.py DIR --transfer
python3 -I experiments/carried-delay/score.py DIR --outside
python3 -I experiments/carried-delay/check.py DIR
```

Add `--views` to a scoring command for the list of tags or dives, raw and unique marks, eligible histories, disjoint anchors, anchors with two or ten following marks and the steady subset. Add `--primary` to skip the alternative sizes and wider pool. [trains.py](trains.py) handles selection, interventions, costs and thresholds. The six tests cover the shared first mark, order changes, future information, scale, counting and the natural forecast.

## Decisions in order

1. [Plan](plan.md) at 8286d0bb3, including disclosure of an unpublished pilot. That pilot was prior exposure, outside this replay. [Conventions](details.md) and scorer at 33bd85c2d. The pilot's dates never enter either test panel.
2. [Development result](calibration.md) at 3ce343607 locked the thresholds and added the gap 2 versus gap 8 contrast. Six development dates, 13 lists, 28,980 anchors, 28,975 with ten following marks, 22,797 steady.
3. [Transfer result](transfer.md) at 5da0244bd after scorer b310f72fe. 80 lists, 2,939,885 marks before deduplication, 2,937,577 unique within tag. From 1,395,506 eligible histories, 115,761 disjoint anchors, 115,755 with two following marks, 115,731 with ten and 91,289 steady. All years met the floor. Ten-gap follow-up removed one of the 6,238 natural late-gap cases with two marks.
4. [Outside result](outside.md) at 2b71ab461. One tag, 27 dives, 157,633 marks, 4,571 disjoint anchors, 4,569 with two following marks, 4,560 with ten and 2,950 steady. Two of 355 natural late-gap cases with two marks lacked ten.
5. [Second implementation](check.py) reads the sources independently and modifies timestamps directly. It repeats the primary calibration, counts and scores, including every annual result and the separate tag, plus the natural gap 2 and 8 comparison. It also runs the post-score challenges. The scan and bootstrap are implemented only in the main program.

## Expected outputs

Both `transfer passes True` and `outside passes True` apply only at the specified size and known position. The columns through Missing are counts for the two-gap rule at position four. All controls share the Steady denominator. The last three columns concern actual late gaps with ten following marks, regardless of steadiness. Gains are in units of the prior median period, positive when the longer interval predicts better.

| Year | Steady | Steps found | Untouched | One mark | Slower | Missing | Natural n | Gain at 2 | Gain at 8 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2001 | 3694 | 3120 | 201 | 272 | 184 | 0 | 200 | 0.1052 | -0.0735 |
| 2002 | 14253 | 12501 | 730 | 901 | 505 | 0 | 710 | 0.0998 | -0.0616 |
| 2005 | 5184 | 4428 | 244 | 365 | 303 | 0 | 249 | 0.1093 | -0.0670 |
| 2008 | 785 | 618 | 36 | 64 | 68 | 0 | 66 | 0.1626 | -0.0407 |
| 2009 | 4767 | 4014 | 193 | 298 | 298 | 0 | 327 | 0.1370 | -0.0566 |
| 2010 | 16602 | 12997 | 1109 | 1466 | 1174 | 5 | 1608 | 0.0656 | -0.0514 |
| 2013 | 3933 | 3454 | 138 | 252 | 258 | 1 | 174 | 0.1389 | 0.0074 |
| 2014 | 8727 | 7739 | 403 | 405 | 242 | 0 | 293 | 0.0799 | -0.1065 |
| 2015 | 13821 | 12289 | 666 | 772 | 390 | 1 | 540 | 0.0361 | -0.0906 |
| 2016 | 14053 | 11534 | 843 | 1130 | 871 | 0 | 1140 | 0.0996 | -0.0660 |
| 2020 | 5470 | 3958 | 376 | 543 | 477 | 3 | 930 | 0.0521 | -0.0662 |
| Outside | 2950 | 2447 | 142 | 194 | 163 | 0 | 353 | 0.0249 | −0.0883 |

The transfer totals are 76,652 of 91,289 planted steps. The headline is the mean of the eleven annual rates. The tag outside has no year weighting. The score advantage is .4681359 and .4867797 respectively. The per-year output supplies directions, controls and support, including misses by subtraction. The scan lists incorrect positions separately.

The outside next-gap gain ranges from .01987 to .03462 when dropping each dive. Removing cases with a first and second gap within 1 ms leaves 6,141 histories and .09733 gain across years, 352 and .02443 outside. The outside reversal on restricting to continuing stretches remains the important caveat. All comparisons reuse recordings previously analyzed in this repository. No animal identity, detection coverage or actual reaction is established.
