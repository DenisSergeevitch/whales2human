# The pulse advantage over nearby background depends on January 23

[Plan 48295f192](id-pcmfreebackground-plan.md) · [Mark audit](id-pcmfreebackground-marks.csv) · [Quartets](id-pcmfreebackground-cells.csv) · [Omissions](id-pcmfreebackground-summary.csv) · [Replay](id-pcmfreebackground-results.txt)

**The planned robustness check failed.** After removing mixed original
components, pulse profiles earned 63.89% versus 42.67% for background
across three date pairs. Without January 23, February 3–17 gives
46.67% versus 54.67%. Both January comparisons rely on a single
January 23 clip of 5560. Both February 17 comparisons share a single
5561 clip that day. No other name pair survives this screen.

| Same 1+1+3 type, no mixed components | Original → paired quartets | Pulse | Background |
|---|---:|---:|---:|
| January 23 to February 3 |320 → 60|80.00%|53.33%|
| January 23 to February 17 |80 → 20|65.00%|20.00%|
| February 3 to February 17 |100 → 75|46.67%|54.67%|

With mixed components retained all seven supported cells favored
the marked cuts. Equal date-pair means were 79.96% versus 47.72%,
equal name-pair means 86.35% versus 47.41%. Requiring every original
mark leaves five cells with 59.91% versus 50.36% by date pair and
84.26% versus 54.07% by name pair. Requiring every mark and excluding
mixed components together leaves only January 23 to February 3,
45 quartets, 80% versus 51.11%. These overlapping draws cannot
establish replication.

## Paired cuts on a common clock

The original 2–5 ms profiles reproduced within 1.67e-16 across
231 crops. Reconstructed all 116 shared PCM runs linking the 362
mono recordings, verifying shifts and #2141 membership. The S07
detector supplied 8,428 peak occurrences including all chosen and
tied detections. Of 1,275 marks, 889 had a complete 441-sample
background cut 30 ms before the pulse without overlap with any
detected pulse cut. Four additional conflicts were visible only
through shared audio. The same 889 marks remained available for
both views before requiring four per clip. That minimum retained
159 clips, with 88 retaining every mark.

Each comparison uses the same marks on both sides, the original
type and count for eligibility, and identical quartet weights.
Earlier cuts can contain undetected pulses. The detector favors
energetic peaks. This control cannot separate source, alignment
or channel effects and does not demonstrate silence. The earlier
[band control](id-pcmfreecontrol.md)
also failed stable specificity. A useful new test needs several
unshared examples of each label per date, with independently
identified emitters.

## Replay

S07 boat recordings joined to S01 catalogue labels, credit Paradise
et al., DSWP and Sharma et al. [Sources](../SOURCES.md). Python 3.11.6,
NumPy 2.4.6 and SciPy. Use #2141 edges, #2144 anchors, 362 S07 WAVs,
pcmfree 20798006e, [pcmleak runs](https://github.com/alitsvin/whales2human/blob/78b9bbdcc18c9a7ad8578630d8a667d0b54c0982/experiments/id-pcmleak-runs.csv) and [markambiguity sets](https://github.com/alitsvin/whales2human/blob/4db5d7aeb0440b69c4128848975459fa7e67697f/experiments/id-markambiguity-sets.csv).
The script checks every retained background by nearest global peak
distance and independently recomputes unmixed credits using dot
products of differences.

```sh
python3 -IB experiments/id_pcmfreebackground.py ../inputs experiments/id-pcmfree-cells.csv ../research-id-markdistractor/experiments/id-pcmleak-runs.csv ../research-id-markambiguity/experiments/id-markambiguity-sets.csv | cmp - experiments/id-pcmfreebackground-results.txt
git diff --exit-code -- 'experiments/id-pcmfreebackground-*.csv'
```
