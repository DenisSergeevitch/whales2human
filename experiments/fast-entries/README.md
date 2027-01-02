# What had reached the recorder when the next voice started?

2 January 2027 · @musashimiyomoto with OpenAI Codex · exploratory audit on spent Dominica recordings · [decision](../../theories/current/fast-entries.md) · [plan](plan.md) · [listener guide](../../theories/current/listener-summary.md) · [ending guide](../../theories/current/ending-guide.md).

**The next listed series began before the last click in four of five timed examples.** That limits what could have preceded it, not whether one whale answered another. No movement comparison survived both the caller and overlap checks. A [four-click test](../../theories/failed/fast-four.md) lost on both recording sets. [Gap order and replay](order.md): no close reversal at comparable wearer timing, and a forecast blind to order reproduces the apparent May advantage exactly.

## Which changes were observable?

The motivating S01 lines 360, 702, 2332 and 3813 each follow a five-click `1+1+3` by that local role and two earlier five-click `1+1+3` by a partner. They were selected for large errors in a previous study. We therefore looked up **every** `10i` label, not just these errors. The label is not a count: 10–29 clicks after the screens, median 18, in about the same median time as the other labels (1.026 vs .986 seconds). All 81 passed the arbitrary historical criterion of more than two gaps below 100 ms, but so did 421 of the other 2,446. [Weilgart 1990, p. 31, via T-5028](../../theories/current/chirrups.md#chirrups-or-codas) called that a creak. No signal function, hunting or distinct biological class follows from that convention.

[Nominal census and exclusions](result.txt), plan `181eccbd3d`, initial output `eedd295c5c`. In 3,933 S19A rows there were 164 marks of `10i`, including duplicate views. One view per date left 120 in 3,041 rows. Removed 14 sharing clicks, 16 failing the gap/count screen, two on the repair list and seven outside wear. Of 81 passing in 26 recording pieces, 57 were on **2 March 2015**. Only 22 were changes from a usable previous non-`10i` by that role. Another 37 continued a `10i`, and 22 had no qualifying predecessor. Of first usable marks in those pieces, nine were attributed to the wearer, 13 to other roles, four followed an already flagged `10i`. These are first listings in excerpts, not proof anyone initiated a conversation.

Denominator: among next starts with an ordinary predecessor, `10i` occurred 13/1,085 times when another role intervened and 9/799 without one. For `1+1+3` predecessors alone, 7/676 vs 4/432. Without the four prompting targets the latter becomes **3/672 vs 4/432**. Different time at risk, missing annotations and common states prevent a response inference. A local role may cover multiple whales. The latest intervening start can itself be flagged; do not infer silence where it is missing.

## Can the entire series have come first?

[Timing readout](timing.txt) specified **after** noticing the overlap in the largest positive movement pair (`6cc41b5ff7`). Among 13 changes attributed to nonwearers, only five had a later wearer onset listed in the same piece through five seconds past the end. Eight without a listing are unresolved. Count clicks strictly before that start, on the same recorded clock. Positive margin means the next role started after the listed last click. Negative means it had started already.

| S19A line → wearer | S01 line → wearer | Earlier clicks / listed | Margin, ms | Earlier with 100 ms extra |
|---|---|---:|---:|---:|
| 52 → 53 | 52 → 53 | 6/21 | −1024 | 8 |
| 129 → 130 | 129 → 130 | 8/20 | −681 | 10 |
| 356 → 357 | 360 → 361 | 14/14 | +1487 | 14 |
| 2298 → 2299 | 2332 → 2333 | 6/18 | −958 | 8 |
| 3906 → 3907 | 3813 → 3814 | 16/22 | −586 | 18 |

S19A and S01 agree, but are **the same recordings**. Their agreement misses real faults. [T-2698](../../theories/current/ending-sound.md) found an extra interior click in 52 and a later click in 129. Neither would put the end before the wearer start. Excluding both leaves two overlaps and one non-overlap on three dates. At 3906 the wearer label starts at 47.2508 s, .6461 s after onset, before the final six marked clicks. Even the extra .1 s would not put the whole series first. This is a sensitivity, not a bound on direct paths, localization, travel time or neural latency. Retrospective segmentation need not be available to a real listener.

## Does the tag change speed?

[Methods](plan.md#source-and-timing-controls). In the 13 outside entries, seven disagreed with the pulse-spacing median of their own earlier role, two lacked a usable wearer reference and two conflicted with it. Two passed and survived dropping any one pulse. **Neither gives an isolated matched comparison**: S19A 695 (S01 702) has no control close enough in prior vertical speed; 3906 overlaps the wearer. S19A 356 (S01 360) fails within-role continuity and 2298 (S01 2332) conflicts with the wearer screen. Spacing can change with orientation and pulse measurement; passing or failing is not an identity verdict. The [T-2698 wave evidence](../../theories/current/ending-sound.md) for two voices in 52 and 129 illustrates why a conservative screen can abstain on real pairs.

Five of the 13 had matched controls among 996 history-covered outside continuations (one more lacked pressure history). No matched follow-up lost. Compare the size of changes in absolute vertical speed, not direction. Average within recording group then equally over groups. Difference in changes after an entry vs after an ordinary continuation **+.018731 m/s**, earlier contrast **+.019354**. Three groups, not five, upper sign-flip reference 3/8 for the forward contrast. Dropping the group with 3906 gives −.022341. Shifting pressure by −.5 and +.5 s, rematching, gives +.018873 and +.000369. Remove the four prompts and two pairs remain on just 2 March (−.000539). [Rematching without the two known incomplete calls](without-incomplete.txt), specified at `984df75e0f`, leaves four pairs and +.022982 vs +.010574 earlier. None meets the planned .05 m/s and support conditions. The result is **insufficient observation**, not evidence that the sound had no effect.

## Replay and credit

[Runner](run.py) · [independent decimal recount](recount.py) · [pressure comparison](pressure.py). Codex selected the test and implemented the analysis. Separate workers reconstructed the histories, starts and pulse screen from raw fields and implemented pressure matching with an increment-sum check. Shared flags and boundaries; synthetic checks for history, ties at a click, source boundaries, equal-speed reversal and acceleration. No new audio, posture, independent encounter, field contact or manual assignment. Role labels, reported wear limits and clock alignment remain assumptions.

Run from the root with Bash, Python 3.14.10, NumPy 2.6.0 and SciPy 1.18.1. Use the linked public releases only. The runner checks SHA-256 on both CSVs, manifests, deployment and fault lists and each used pressure file before scoring. Source data stay outside the checkout.

```bash
set -eo pipefail
d=$(mktemp -d)
python3 -m venv "$d/env"
"$d/env/bin/pip" install numpy==2.6.0 scipy==1.18.1
curl -fLsS 'https://raw.githubusercontent.com/Project-CETI/sw-combinatoriality/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/sperm-whale-dialogues.csv' -o "$d/dialogues.csv"
curl -fLsS 'https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv' -o "$d/S19A.csv"
mkdir "$d/S06"
awk 'substr($1,6,4) ~ /^(106a|114b|100b|133a|134a|119b|078a|085a|090b|091b|097a|061b|103a|115b)$/ {print $1,$6}' experiments/frame-qc/files.tsv |
while read -r name url; do
  curl -fLsS "${url/data.mendeley.com/elsevier.digitalcommonsdata.com}" -o "$d/S06/$name"
done
x=experiments/fast-entries
OPENBLAS_NUM_THREADS=1 "$d/env/bin/python" -IB "$x/run.py" "$d/S19A.csv" "$d/dialogues.csv" "$d/S06" > "$d/result"
cat "$x/result.txt" "$x/timing.txt" "$x/without-incomplete.txt" | diff -u - "$d/result"
```

Expect empty diff. Dates and grouping follow [@ormeilu's roster](../return-reuse/plan.md#reconstruction). The rule about known duplicate claims uses [@lemonleks's list](../../tools/coda-pairs.md), plus [shared marks](../../theories/current/second-voice.md), [S5064R](../../SOURCES.md#s5064r-s19a-repair-list) and the [pressure faults and ends](../../tools/s06.md) credited there. [T-1632 wear boundaries](../behaviour-labels/deployments.csv) by @yesetsissenov. No independent reproduction of their quality decisions.

* Dominica Sperm Whale Project and Shane Gero, recordings and original annotation. Assayag, Gero, Paradise & Diamant (2026), [S19A](../../SOURCES.md#s19a-retagged-deployment) `aab40e2`, timing, forms, bouts, roles and pulse intervals. Separate dataset terms unclear. Sharma, Gero, Payne, Gruber, Rus, Torralba & Andreas, Project CETI (2024), [S01](../../SOURCES.md#s01-dominica-dialogues) `7228c8ee`, dialogue timing and role cross-check. Article CC BY 4.0, no separate file licence assumed. Links only.
* Jacobs, Gero, Malinka, Tønnesen, Beedholm, DeRuiter & Madsen (2024), [S06](../../SOURCES.md#s06-depth-and-posture), [Mendeley Data v2](https://doi.org/10.17632/msvscjgtfp.2) CC BY 4.0. Pressure and native rate only, transformed to signed speeds and absolute changes.

## Replay the four-click test

[Plan](early-plan.md) `5399676681` · [result](../../theories/failed/fast-four.md) · [primary output](early.txt) `10e3e10bbd` · [post hoc checks](challenge.txt) specified in `f761f90dec`. Continue in the same shell after the parent replay above. The May manifest below selects only the 27 launch sheets; the explicit clip list covers every pair with both rows in the stereo block. No other downloads needed.

```bash
"$d/env/bin/pip" install xlrd==2.0.2 soundfile==0.14.0
mkdir -p "$d/S04" "$d/S07"
awk 'NR==FNR {if ($2 ~ /^S04\/.*xls$/) sheet[$2]=1; next} $1 in sheet {print $1,$2}' \
  experiments/inputs.sha256 experiments/audio-caller-check-files.tsv | tr -d '\r' |
while read -r name id; do
  curl -fLsS "https://drive.usercontent.google.com/download?export=download&id=$id" -o "$d/$name" || exit 1
done
for n in 1231 1257 1295 1311 1319 1335 1359 1361 1363 1365 1380 1381 1382 1388 1395 1396 1399 1407 1415 1416; do
  curl -fLsS "https://huggingface.co/datasets/orrp/DSWP/resolve/a2e5d6dd02fc60343e1288c33314e14e8b7aa5be/$n.wav" -o "$d/S07/$n.wav" || exit 1
done
OPENBLAS_NUM_THREADS=1 "$d/env/bin/python" -IB "$x/early.py" \
  "$d/S19A.csv" "$d/dialogues.csv" "$d/S06" "$d/S04" "$d/S07" > "$d/early"
cat "$x/early.txt" "$x/challenge.txt" | diff -u - "$d/early"
```

Expect an empty diff. [Enumeration and clock controls](early.py) use the same CSV and pressure checks as the audit. An independent [Decimal reader and backward recount](check_four.py) checks all 1,652 primary keys, speed classes and first B lines including misses, not the [regression and rotations](odds.py). A separate worker implemented the [stereo screen](bearings.py). Codex chose the question and rules, integrated the methods and checked the results. No manual annotation, unseen sample or added tracks. Playback crops cannot establish complete recording windows.

* [S04](../../SOURCES.md#s04-may-recordings), [Gubnitsky, Mevorach, Gero, Gruber & Diamant (2025)](https://doi.org/10.1038/s41598-025-97009-z), DSWP, Project CETI and University of Haifa, Mevorach and DSWP annotations. First sheets, [27 pinned workbooks](../inputs.sha256), timing and focal flags; no worksheet licence assumed. See [@Takexito's May controls](../../theories/current/may-wearer-join.md).
* [S07](../../SOURCES.md#s07-wham-clips), DSWP recordings, [Paradise, Muralikrishnan, Chen, Flores García, Pardo, Diamant, Gruber, Gero & Goldwasser (WhAM 2025)](https://arxiv.org/abs/2512.02206), `a2e5d6dd`, CC BY 4.0. [Pinned WAVs](../stereo-caller-label.sha256), 20 excerpts for arrival differences; no audio included. Uses @egbred's [sequence join and M1 estimator](../stereo_caller_label.py) with prefix and first-target checks.
