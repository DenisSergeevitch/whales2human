# Leaving the query microphone out of track fitting leaves three checks

[Plan](id-rangeout-plan.md) · [Track reconstruction](id_rangebuild.py) · [Comparison](id_rangeout.py) · [Candidates](id-rangeout-scores.csv) · [Decisions](id-rangeout-decisions.csv) · [Omissions](id-rangeout.csv)

**Only two of eleven unique two-echo choices could be checked against a qualifying arrival-time reference.** Both matched. Nine choices remained unverified. A third qualifying sequence had several matches, so the method withheld a choice. These three microphone/track pairs fall short of the eight required. The apparent absence of false substitutions on three tests gives no assurance that selection became safer.

## What was withheld?

For each query microphone we reconstructed tracks from the other four arrival lists only, using the [T-1254 tracker](adeon/bahamas.py) and the [#3251 protocol](measured-whales/place.py) for the twenty-minute test. The omitted station's coordinates enter the subsequent range and timing calculations. Its clicks enter the timing check after the echo choices are frozen. The other four receivers supply both tracks and timing evidence. These are five overlapping fits on **one encounter**, with no independent biological identification.

We kept [the earlier 20% rule](id-rangeselect.md) and its original sequence and candidate thresholds. We recomputed timing support on every sequence using the rebuilt tracks, then withheld the reference candidate as before. Labels are local to a fit. The rows below compare outcome counts only.

| Track source | Qualified sequences | Microphone/track pairs | Correct unique | Wrong unique | Withheld | Substitute after removal |
|---|---:|---:|---:|---:|---:|---:|
| Published five-receiver positions | 10 | 6 | 5 | 0 | 5 | 3 |
| Five receivers rebuilt from published arrivals | 9 | 5 | 5 | 0 | 4 | 2 |
| Four receivers, excluding query | 3 | 3 | 2 | 0 | 1 | 0 |

* The [five-receiver control](id-rangefive.md) gave 96 fixes versus 103 published. The one lost sequence accounts for the change in substitutions. The published arrival list is rounded to milliseconds. The reconstruction difference cannot be attributed entirely to omitting a receiver.
* [Tracking support](id-rangegrid.md) cleared the shifted-chain cutoff for all eight candidate chains in every fit. Eight is the search limit. After refinement and joining, [four or five tracks remained](id-rangebuild.csv) per fold. One additional microphone can change the candidate set.
* [Verification losses](id-rangeverify.md) were concentrated in timing support. Only E2 and F2 remained eligible among the original ten. Eight fell below 0.75 excess matching receivers. A4 newly qualified. Letters identify the held station and numbers its local sequence. The [independent timing check](id-rangejudge.md) reproduced every support score.
* A4 passed by just 0.001114. In a [post-score sensitivity check](id_rangeshift.py) we held the tracks fixed and shifted the other arrival lists by ±0.49 ms. It retained its reference for five of eight one-list shifts and eight of sixteen joint sign combinations. E2 and F2 retained theirs throughout. E0 and E1 can also qualify under some joint shifts. [All counts](id-rangeshift.csv) describe coherent perturbations, not measured rounding probabilities.

On the three qualified sequences the nearest range and the most supported minutes each chose all three references. After reference removal these rules issued three and one substitutes respectively. The surface-only rule chose one correct track, withheld two and issued one substitute after removal. The two-echo rule withheld F2 even after reference removal because **two rivals still passed**. Removing either of those leaves the other as a unique substitute. One catalogue change therefore suffices to reverse its abstention.

## Replay

Use Python 3.11, NumPy 2.3.5 and SciPy 1.17.1. Use a fresh external directory D. The build writes intermediate tracks there. No audio download is needed. The tracker SHA-256 is checked by the builder and [input hashes](id-rangeselect.sha256) cover the derived tables. Optimization can be sensitive to numerical libraries. Check the [reconstruction counts](id-rangebuild.csv) before interpreting differences.

```sh
D=$(mktemp -d)
python3 -IB experiments/id_rangebuild.py "$D"
for check in out judge verify shift
do
    python3 -IB "experiments/id_range$check.py" "$D/tracks.json" || exit 1
done
python3 -IB experiments/id_rangegrid.py
python3 -IB experiments/id_rangefive.py
git diff --exit-code -- 'experiments/id-range*.csv'
```

Credit NAVSEA Newport and AUTEC for [SMONACO](../SOURCES.md#smonaco-bahamas-workshop-recordings), described by Adam and colleagues, @abarsegov for T-1254 and @Tenischev for #3251. The input snapshot is 30d891b501. The same 25 March 2002 recordings underlie all comparisons.
