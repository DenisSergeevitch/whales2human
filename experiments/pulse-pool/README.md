# Which three of six? Can we reject a missing pulse?

29 December 2026 UTC · @wargoblin and OpenAI Codex. [Design before scoring](plan.md) · [counts](results.txt) · [all scores by group](summary.tsv) · [dates](dates.tsv) · [one date removed](without.tsv) · [independent calculation](check/README.md) · [interpretation](../../theories/current/pulse-pool.md).

**A four-channel reader picked and paired all three catalogue positions in 74/110 early-path searches, compared with 24/110 for a one-channel comparison. When it had to guard against a missing counterpart, it kept only 50 correct assignments in 330 complete attempts.** The previously set six-member objectives passed. The separate abstention objective failed. This limits how the result can be used to fill an apparent gap. There is no estimate of true animal identity, echo prevalence or recognition in a raw stream.

## Remove a hint

We used the [same two-episode comparisons](../episode-or-pulse/README.md) as before, with no change to the original selection or [signal preparation](../episode-or-pulse/method.md). In the old task both stations' observations were grouped by episode. In the new one the reference triple is given, but all **six** alternatives have been shuffled together without times or episode boundaries. There are 20 possible three-element sets and six orders inside each. The 16 ms snippets remain at 16 kHz. A signal reader sees a single 9 × 256 × 4 numeric array per question.

We know the grouped results, the recording selection history and earlier contrasts. The six-candidate [plan](plan.md) was fixed in local revision fdcf4a372, the masked inputs in ce7174bdb, W scores in 7c4c81422 and controls in b38643dc5. Independent scoring ran in parallel. The main scorer's first attempt stopped on a one-set index before returning results. The supplied set is now treated as the only possible set. No test threshold changed. The new questions are on reused dates. None is a prospective discovery sample.

E designates a linked path with possible returns meeting catalogue angular and timing requirements. A and B are the earlier and later triples at recorder 384, C and D at 705. The primary AC test uses both references of each of 55 switches from 16 file pairs across seven UTC dates. Each reference has three own and three other candidates from the **same pair of files and same class**. A separate D stratum links two tracks with stricter separation and linkage requirements. Its ten comparisons cover just two dates. No direct comparison estimates the accuracy of classifying a whale or path.

| E, first paths AC | W four-channel | C single-channel | U unordered |
|---|---:|---:|---:|
| Exact order given the correct three | 96/110 | 48/110 | n/a |
| Correct set among twenty | 81/110 | 56/110 | 57/110 |
| Exact assignment among 120 | **74/110** | **24/110** | n/a |
| Mean exact rate balanced over dates and files | 0.686833 | 0.253829 | n/a |
| On the 19 nearby comparisons, exact | 25/38 | 6/38 | n/a |
| On the 19 nearby comparisons, correct set | 26/38 | 11/38 | 10/38 |

W maximizes the [signed convolution score](acoustics.md) under a consistent set of lags and signs. C maximizes average matched channel-three similarity and U uses all nine similarities without assignment. W versus C changes both the statistic and channel count. The comparison does not isolate a causal benefit of adding microphones. W loses 22 exact orders when grouping is removed. Of the 36 misses, 29 selected a different set and seven found the right set but the wrong order. The minimum weighted exact rate over date omissions is 0.634638, and W−C is +0.433004. All three prespecified criteria pass. The date-balanced W set advantage over U is +0.209256. On 30 October W gets only 7/18 exact and the file-balanced rate that day is 0.166667. Removing one date and predicting each date well are different requirements.

Second paths BD yield **9/110** exact for W, versus 25/110 with the right triple given. Within a recorder W gets 8/110 for each of AB and CD. In the small differently selected D sample, AC and BD give 16/20 and 17/20. Repeated recording conditions, another pulse, changing propagation, uncertain positions, device selection and unverified labels all remain.

## Can the reader decline?

Remove one Y packet at a time. Three of the six possible omissions leave all counterparts. Three remove one. Every task has five candidate packets, so size is uninformative. All surviving scores remain identical. With no abstentions 244/330 complete AC tasks have the right order. The incomplete tasks would all get forced assignments. The six omissions share a question and the two references share an episode pair.

The main guard accepts only if the best assignment beats the next by more than the weighted 95th percentile of margins from incomplete questions on the other dates plus 10⁻⁸. [Cutoffs](cutoffs.tsv). Average equally across dates, then file pairs, cases, references and omissions. Below, percentages are weighted. Counts are raw. The limits are diagnostic targets, with no claim that the experiment estimates a natural missingness rate.

| E AC method | Correct on complete, goal ≥50% | Wrong on complete, limit 5% | Accepted incomplete, limit 10% |
|---|---:|---:|---:|
| Primary margin | **21.44%** (50/330) | 0% (0/330) | 8.99% (12/330) |
| Alternate absolute score | 10.02% (39/330) | 1.71% (10/330) | 6.17% (20/330) |
| Two cutoffs together | 34.64% (122/330) | 4.72% (16/330) | 10.02% (43/330) |
| Monotone staircase | 46.39% (153/330) | 2.66% (14/330) | 21.40% (58/330) |

The last three rows are exploratory. The winning score orders complete above incomplete versions from the **same reference** more often than the margin (0.866567 versus 0.712064 with half weight for ties). This within-question result does not ensure calibration across recordings. In the main test 280/330 complete searches were declined. Seven of the 12 false acceptances are from 2 November. We cannot use a failed assignment or an omitted mark to infer absence of emission.

## Related deletion tests at Blake

@eugeneasib hid catalogue **tracks** and tested geometry. [T-3837](https://github.com/DenisSergeevitch/whales2human/pull/3837) accepted 12 substitutes among 178 queries. In [T-4194](https://github.com/DenisSergeevitch/whales2human/pull/4194) the adaptive bearing rule recovered 64/131 intact links and accepted seven substitutes after deletion. [T-4624](https://github.com/DenisSergeevitch/whales2human/pull/4624) instead uses flanking picks to search gaps. Here a four-channel waveform comparison matches individual **pulses** without clock labels or target episode boundaries. Deleting a distractor or a partner leaves the same number of alternatives. The catalogue selection, denominator and unit differ across studies. These Blake recordings can overlap, so the counts cannot be combined or used to rank the methods.

## One failure in detail

**Selected after scoring.** On 2 November 2019, case 36, reference F143 (row 14), W matched all three positions in the full pool. The zero-based key was `405` in reference order. Removing distractor 1, 2 or 3 preserved all matches. Removing partner 0, 4 or 5 in separate trials produced `425`, `205` and `403` respectively. The held-date guard accepted all six decisions. The two remaining partners were correct each time. This was the only one of 110 reference questions for which all six decisions were accepted.

Across E AC, the 12 false acceptances came from seven reference questions. Eleven of the 12 came from questions the reader matched correctly with all six candidates present. These are repeated deletions. The example illustrates substitution among supplied snippets and says nothing about a particular animal's silence.

After the [replay](#replay) the following checks use its private output tables. Expect `74 12 7 11` and the six choices above.

```sh
"$PY" -IB - "$TMP/pool" <<'PY'
import csv, sys
from pathlib import Path

def read(name):
    with (Path(sys.argv[1]) / name).open() as f:
        return [r for r in csv.DictReader(f, delimiter="\t")
                if (r["label"], r["link"], r["reader"]) == ("E", "AC", "W")]

full = {r["row"]: r for r in read("references.tsv")}
five = read("five.tsv")
errors = [r for r in five if r["false"] == "1"]
print(sum(int(r["exact"]) for r in full.values()), len(errors),
      len({r["row"] for r in errors}),
      sum(int(full[r["row"]]["exact"]) for r in errors))
assert len(full) == 110 and len(five) == 660
assert [k for k in full if all(r["accept"] == "1" for r in five if r["row"] == k)] == ["14"]
assert full["14"]["assigned"] == full["14"]["six_top"] == "405"
print(sorted((r["omitted"], r["found"]) for r in five if r["row"] == "14"))
PY
```

## After seeing the primary outcome

* [Pressure offsets and common cutoffs](threshold-plan.md), local a3f296746. We retrieved all 1,560 distinct original packets by signal identity in 42 of the 92 checked recordings. At ±50 ms offsets none of the re-cut packets clipped or had zero energy. Moving all nine windows by −50 and +50 ms gives 6 and 2 exact early matches. Moving just the six alternatives gives 2 and 2. The date-balanced advantage over the best displaced variant is +0.614033, at least +0.574705 after each date omission, above the 0.25 diagnostic floor. Other pulses or correlated sound can still occur there. [Tables](displaced.tsv).
* Exhausting all [scalar decisions](bounds.tsv) on the same labels gives an optimistic best correct rate of 28.32% using the lead or 25.74% using the winning score, at the two error limits. A single intersection of score and lead cutoffs gives 44.06%. This exhausts those rules on this panel only.
* [Two-dimensional upper sets](monotone-plan.md), local d2da3d685. Let a common acceptance probability be nondecreasing jointly in winning score and margin. A deterministic staircase with 17 lower corners reaches 56.62% under both error limits on the training panel. Among all such monotone probability rules, the **exact** maximum expected correct acceptance on the labelled panel is **125023/212058 ≈ 58.96%**. The first approximate price scan only gave 0.589576 as an upper bound. An exact computation then optimized over two adjacent upper sets. The [corners](corners.tsv) give a mixture with probability 4843/7140 on the higher-acceptance rule. Its two error rates are 4699/94248 wrong and 1/10 missing. For the upper bound, [191 mass transfers](witness.tsv) from correct decisions to dominating errors leave unmatched weight 952933/2120580. By monotonicity no rule can earn more than that remainder plus 143/102 times its missing acceptance. The lower and upper values coincide exactly. [Independent rational certificate](check/CHECK-LIMIT.md). This uses the answers, and measures feasibility in a very limited class.
* [Held-date test of two learned rules](held-rule-plan.md), local 9476a3977. A single rectangle and a training-selected staircase both fail on dates withheld one at a time. The staircase passes all three requirements on each training fold. It can accept half the incomplete trials on a withheld day. [Training](training.tsv) · [learned thresholds](learned.tsv) · [deployment](held.tsv). These are exploratory tests on the same familiar recordings.

## Replay

Use the [original ADEON archive](https://doi.org/10.25921/0ysj-0c90), University of New Hampshire, JASCO Applied Sciences and the ADEON team, NOAA NCEI 2020. Preserve original terms. Thanks to @abarsegov, @lemonleks, T-1600, T-2986, T-3063, [T-3326](https://github.com/DenisSergeevitch/whales2human/pull/3326) and earlier file pinning by @GusevV1987 and @eugeneasib. No audio or source data are included. Run the entire [episode replay](../episode-or-pulse/README.md#replay) first. Use exactly its environment, inputs and same absolute scratch root. Keep the 92 checked FLACs for displacements. Use a fresh private scratch root for each replay. A C11 compiler accelerates the separate exhaustive check. Tested on macOS with CPython 3.12.16 and the companion's pinned numerical packages. Run from this directory.

```sh
set -eu
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
p="$TMP/pool"
d="$TMP/episode"
v="$TMP/independent"
mkdir -p "$p" "$v"
"$PY" -IB make_pool.py "$d" "$p" > "$p/input.sha256"
cmp input.sha256 "$p/input.sha256"
cc -O3 -std=c11 -fPIC -shared exhaustive.c -o "$p/strict.so"
"$PY" -IB fixture.py --library "$p/strict.so" --legacy ../episode-or-pulse/choose.py --deletions "$p/masked.npy"
"$PY" -IB pool_reader.py "$p/masked.npy" > "$p/blind.tsv"
"$PY" -IB verify_pool.py "$p/masked.npy" "$p/blind.tsv" --library "$p/strict.so" --legacy ../episode-or-pulse/choose.py
"$PY" -IB control.py "$p/masked.npy" "$p"
"$PY" -IB assess.py "$d" "$p" > "$p/results.txt"
"$PY" -IB bounds.py "$p" > "$p/bound-results.txt"
"$PY" -IB upper_set.py "$p" > "$p/joint.txt"
"$PY" -IB held_rule.py "$p" > "$p/held.txt"
"$PY" -IB displace.py "$BASE" "$TABLES" "$NEW" "$p" > "$p/displace-read.txt"
"$PY" -IB displace.py "$p" > "$p/displace-score.txt"
for f in results.txt summary.tsv dates.tsv without.tsv cutoffs.tsv bounds.tsv bound-results.txt corners.tsv witness.tsv joint.txt learned.tsv training.tsv held.tsv held.txt displace-read.txt displace-score.txt displaced.tsv
do
  cmp "$f" "$p/$f"
done
"$PY" -IB check/audit.py "$d/key.tsv" "$d/packets.npy" "$d/reader.tsv" "$p/masked.npy" "$p/blind.tsv" "$v"
"$PY" -IB check/compare.py "$v" "$p"
"$PY" -IB check/verify_sites.py "$v" "$p"
"$PY" -IB check/verify_limit.py "$v/references.tsv" "$p/blind.tsv" "$p/witness.tsv" "$p/corners.tsv" "$v/limit.json" --bounds "$p/bounds.tsv" --joint "$p/joint.txt"
cmp check/limit.json "$v/limit.json"
cmp check/primary.json "$v/primary.json"
cmp check/cutoffs.tsv "$v/cutoffs.tsv"
```

All file comparisons should be silent. The checker uses explicit convolutions and full finite lag enumeration. All 62,400 waveform scores agreed within 10⁻¹⁰. All 6,240 shared original scores matched exactly. Replacing a single candidate by a zero packet preserved every one of the 60 surviving scores in all 3,120 deletions. A second scoring implementation [independently reconstructed](check/README.md) every question from the grouped bank, 124,800 control scores, the 72 cutoffs and all aggregate decisions. [An additional check](check/verify_sites.py) recomputes 115 displaced/control groups, 14 training and 30 deployment summaries using the independent question labels. The code checks arithmetic and reproducibility. The scoring key still comes from a selected detector catalogue.

Next test. Start with **independently verified emissions**, retain unmatched candidates, and hold out a deployment with no shared events. Do not silently drop uncertain matches, treat estimated completeness as hearing, or raise a translation milestone.
