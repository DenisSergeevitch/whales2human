# Secondary stress test: a warning that does not hear the current gap

**The slowdown remained useful in the Dominica development annotations. A simple forecast using earlier timing beat it in the main Pacific archive.** Here “warning” means exactly **one or two more annotated clicks**, not just “within two” and not a listener's observed response. This is a secondary analysis on the same archives, not new biological evidence.

| Archive (each eligible date equally weighted) | W01: advance / alarm | Count only: advance / alarm | Prior pace + elapsed: advance / alarm |
| --- | ---: | ---: | ---: |
| Sharma et al., [Dominica development (S01)](../../../../SOURCES.md#s01-dominica-dialogues); 115 codas, 5 dates | 49.45% / 62.64% | 14.13% / 56.51% | 25.72% / 62.63% |
| Hersh et al., [main Pacific (S02)](../../../../SOURCES.md#s02-pacific-codas); 354 codas, 56 dates | 19.58% / 74.72% | 17.67% / 65.24% | 24.26% / 73.27% |
| Beguš, [Galápagos 2023 (S03)](../../../../SOURCES.md#s03-galapagos-codas); 18 codas, 8 dates; policies frozen in S02 | 5.00% / 60.42% | 50.00% / 50.00% | 38.75% / 58.33% |

Each rate is per eligible coda, with dates equally weighted. For example, on 100 equally date-weighted Pacific opportunities, W01 would give about 20 advance warnings and the earlier-timing policy about 24, **while raising slightly fewer alarms**. This does not measure comprehension or animal behavior. The expected counts can be fractional because the policies mix two fixed alert thresholds. The actual fraction differs when each coda, rather than each date, is weighted equally; see the JSON.

## What was known and what was tested

[F03](../../../../theories/failed/one-click-left.md) already reports how many W01 alarms fell on the final click. [W01](../../../../discoveries/closing.md) already compares matched peers on an inclusive zero-to-two target. In [PR #154](https://github.com/DenisSergeevitch/whales2human/pull/154), subtracting the published at-most-zero counts from the at-most-two counts on the **same matched set** yields the strictly-positive matched-window result. Our arithmetic replay recovers 41/129 versus exactly 545/6 expected on 28 Pacific dates (equal-date 30.83% vs 56.08%) and 47/54 vs 92/3 expected on five Dominica dates. The alternative in that work uses archived *matched* peers; it is not the online one-alarm-or-abstain policy tested here. These prior numbers and the two primary archive scores were known before planning this follow-up. We do not claim their underlying pattern as new.

The [secondary plan](PLAN.md) was fixed privately before computing the pace-control outcomes; SHA-256 `a3bfffccd31d68841a46bbbfd58344d8dfcfdee46c40d4083f35927bbe3d10d8`. It was not a public preregistration. The already-completed [primary W01 advance test](../../../../theories/failed/advance-warning.md) is unchanged.

At heard click *k*, alternatives can issue one alarm or abstain. Both use the heard count. The timing policy also knows the median of opening gaps 3–7 and the time elapsed to the **preceding** click. It cannot see the current gap, the end, coda type or a future click; it is not simply reading W01's 100 ms trigger in another form. When no timed peers exist it falls back to counting. Eligibility still adopts W01's eight-opening-gap rule and retrospective same-day duplicate handling. This is an offline evaluation of an implementable policy with a prestored fit, not a contemporaneous time-ordered field deployment on S01/S02.

Reference codas, prediction thresholds, and the target alarm budget come only from training dates. The target is how often W01 alarmed in those training groups. Nested leave-date-out calibration mixes at most two thresholds whose achievable *training* alert rates bracket that target. The test date is not used to force its coverage to match. The count-only ablation uses the actual advance outcome on other dates; it is different from the primary comparison, which learns W01's alarm hazard. Counting therefore does not have one unique benchmark rate.

## Limits and failure cases

- The Dominica slowdown beats the timing policy on 4/5 dates and ties on one. On March 19, 2015, both yielded three advance alarms on seven eligible codas. Its equal-date advantage is +23.74 percentage points; deleting any one evaluated date leaves +20.85 to +29.67 points. This is descriptive sensitivity, not a confidence interval. The equal-date alert-rate difference is only 0.02 points. Only five development dates qualify.
- In the main Pacific collection W01 wins 13 dates, ties 23, loses 20 against earlier timing. The equal-date W01 margin is −4.69 points, ranging from −6.59 to −2.95 after deleting any one evaluated date. W01 *does* beat this supplement's count-only ablation by 1.91 points, but raised 9.48 points more alerts. It does **not** beat the richer timing policy. Data from a single date can be sparse; on 1989-04-29 one eligible coda favored the pace control, while on 2013-02-12 one favored W01.
- Holding a whole S02 **year** out of both fitting and its alert calibration, the timing policy yields 26.39% (74.23% alarms), against W01's 19.58% (74.72% alarms) when dates are equally weighted. Giving the 14 years equal weight instead reduces that yield difference to 26.58% vs 24.77%, but the alarm rates then differ substantially (82.17% vs 67.56%). That last contrast is **not coverage matched**. Individual codas and dates are not independent animal counts.
- With all thresholds trained in the earlier S02 archive, S03 has just 18 eligible codas. The earlier-timing vs W01 margin favors the alternative on four dates and ties on four. Its value is descriptive, not a new independent confirmation. Two W01 advance alarms come from one date; do not infer one coherent Pacific vocabulary.
- On date-held-out S02, 62/1,119 reached click positions lack pace peers; 7/1,119 also lack count support. The timing policy generated **four expected alarms** via its count fallback. S01 had 23/936 and 9/936 respectively, with one fallback alarm. These are counts of *decision positions*, not independent samples. Full source-screening and original data terms are in the [primary run record](../README.md); see each JSON fold for exact thresholds and every abstention.
- Direct biological rivals remain untested: sources differ by collection, scoring, repeated whales and annotation boundaries. No trace was reannotated from audio. The decisive test is to freeze the online comparator, collect independent continuous encounters, annotate both endings and post-ending coverage blind, and evaluate by encounter. No animal contact or playback is part of this work.

## Reproduce

Python 3.11+ standard library. Run from the repository root with the original S01, S02 and S03 files externally supplied according to the [source ledger](../../../../SOURCES.md). The commands extract the original, checksum-pinned `closing.py` from Git history, so use a clone containing that commit. No network or new packages are used by the scripts. No raw source data are distributed.

~~~sh
P=experiments/runs/2026-12-20-w01-advance-warning/pace-policy
D="$HOME/whales2human-inputs"
OUT="$(mktemp -d)"
C="$OUT/closing.py"
git show 5a02444b0af999dd16aa278866be682a54020855:experiments/closing.py > "$C" || exit 1
python3 -I -B "$P/test_synthetic.py"
python3 -I -B "$P/pace_review.py" "$C" dominica "$D/S01/sperm-whale-dialogues.csv" > "$OUT/s01.json"
python3 -I -B "$P/pace_review.py" "$C" pacific "$D/S02/pacific_coda_data.csv" > "$OUT/s02.json"
python3 -I -B "$P/pace_review.py" "$C" pacific "$D/S02/pacific_coda_data.csv" --years > "$OUT/s02-year.json"
python3 -I -B "$P/pace_review.py" "$C" galapagos "$D/S03/codasp.galapagos.20260423.csv" --train-on-pacific "$D/S02/pacific_coda_data.csv" > "$OUT/s03.json"
python3 -I -B "$P/independent_checks.py" dominica "$D/S01/sperm-whale-dialogues.csv" "$OUT/s01.json" --all
python3 -I -B "$P/independent_checks.py" pacific "$D/S02/pacific_coda_data.csv" "$OUT/s02.json" --all
python3 -I -B "$P/independent_checks.py" pacific "$D/S02/pacific_coda_data.csv" "$OUT/s02-year.json" --all
python3 -I -B "$P/independent_checks.py" galapagos "$D/S03/codasp.galapagos.20260423.csv" "$OUT/s03.json" --train-on-pacific "$D/S02/pacific_coda_data.csv"
MANIFEST="$PWD/$P/expected/SHA256SUMS"
(cd "$OUT" && sha256sum --check "$MANIFEST")
~~~

Every outer fold is checked, including all 56 held dates, 14 held years, and the single frozen external fit. The verifier reparses the original files without importing the scorer; it physically removes held groups before assembling any reference observations, enumerates possible cutoffs instead of building a maxima histogram, and checks exact mixture thresholds/weights and all date-level outcomes. Four synthetic tests guard against access to the current or future gap, held-date labels, neighbour tie handling, and an infeasible budget. To replay the previously published matched-subset arithmetic, run `python3 -I -B "$P/matched_context.py" "$C" pacific "$D/S02/pacific_coda_data.csv"` (or Dominica). The saved [date table](expected/by-date.csv) is compact; the regenerated JSON includes every threshold, date and support count. No source rows are copied.
