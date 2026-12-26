# Replay the isolated-doublet checks

[T-3326](../../theories/current/ble-missing-middle.md) · [Results and limits](isolated.md) · [Plan, thresholds and additions](isolated-plan.md). From the root of this branch. No manual annotation.

## Recount the angle conflict from the printed results

No downloads or third-party packages. Use the rounded H0–1 and H0–4 lags in [rays-result.txt](rays-result.txt) and the original peak separation. Use just the lower projections toward H4 perpendicular to H0–1. Even this one component of the vector sum is too large.

```sh
python3 -I - <<'PY'
from math import acos, asin, degrees, hypot, radians, sin, sqrt
from pathlib import Path
lines = Path("experiments/ble-missing-middle/rays-result.txt").read_text().splitlines()
lags = [tuple(map(float, s.split()[1:3])) for s in lines if s.startswith("table ")]
assert len(lags) == 2
c, v, r, h, e, fs = 1541, 15, 10, 5, .02, 256000
w, height = .513, hypot(.215, .3029)
g = (9709834 - 9707902) / fs
p = (c-v)*(g-.002)
sin2 = (p/(2*h))**2 * ((r+p/2)**2-h*h)/(r*(r+p))
turn = radians(2) + asin(v*(g+.002)/(r+p))
loss = 1.5*e + v*(hypot(w/2,height)+w/2)/(c-v) + w**2/(4*r)
lower = sum(((j/2-k)*c/fs-loss)/height for j,k in lags) - 2*sin(turn/2)
print(round(2*degrees(asin(sqrt(sin2))),1), round(2*degrees(acos(lower/2)),1))
assert lower > 2*sqrt(1-sin2)
PY
```

Expect `112.2 101.4` degrees, required minimum then allowed maximum, each rounded to a tenth. This first calculation uses the table directions, with the time allowances in [the plan](isolated-plan.md). The joint replay below estimates the directions again as the times move.

## Check one mirror without downloading sound

This verifies the static construction at rank 26. The six target times on H0, H1, H4 are (9708375, 9708373, 9708416) and (9709834, 9709832, 9709790). Solve two sphere differences for each point, take opposite signs out of the plane and check the round trip. Only the Python standard library is needed.

```sh
python3 -I - <<'PY'
from math import dist, sqrt, hypot, isclose
c, fs, w, h = 1541, 256000, 0.513, hypot(.215, .3029)
sensors = [(0,0,0), (w,0,0), (w/2,h,0)]
times = [(9708375,9708373,9708416), (9709834,9709832,9709790)]
def point(row, sign):
    r, a, b = [10 + (t-times[0][0])*c/fs for t in row]
    x = (w*w + r*r - a*a)/(2*w)
    y = (w*w/4 + h*h + r*r - b*b - w*x)/(2*h)
    return (x, y, sign*sqrt(r*r-x*x-y*y))
p, q = (point(row, s) for row,s in zip(times, (1,-1)))
for row, pt in zip(times, (p,q)):
    for tick, sensor in zip(row, sensors):
        assert isclose(times[0][0]+(dist(pt,sensor)-10)*fs/c, tick, rel_tol=0, abs_tol=1e-6)
def depth(sensor):
    return sum(((x+y)/2-a)*(y-x) for x,y,a in zip(p,q,sensor))/dist(p,q)
assert isclose(depth(p), -depth(q)) and depth(p) > 0
assert all(0 < depth(m) <= 5 for m in sensors)
print(*(round(depth(m),5) for m in sensors))
PY
```

Expect `4.39525 4.39157 4.13659` m. This checks distances and consistency with a single emission time. That time is not measured independently. Whether the waveform supports the six picks is a separate question.

## Mauritius

Run [Set up](README.md#set-up) once. Use that same shell and environment below. Skip downloads if the [previous field replay](replay-echoes.md#mauritius-and-the-azores) supplied these three files. The readers verify the [two WAV hashes](../optical-times/inputs.sha256) and [optical table hash](../sparring-raw.sha256). About 495 MB total. Only the coverage check needs 085452. Use the original CIAN WAVs, without conversion.

```sh
mkdir -p "$d/other"
cian=https://cian.lis-lab.fr/pub/CIANSCAPE/JASA_Physeter_VocalSparring/01_data
for name in 20230504_081356UTC_V12.wav 20230504_085452UTC_V12.wav
do
    test -f "$d/other/$name" || curl -fsSL --retry 3 "$cian/raw_audio/$name" -o "$d/other/$name"
done
name=localization_optical_dataset.csv
test -f "$d/other/$name" || curl -fsSL --retry 3 "$cian/ground_truth_optical/$name" -o "$d/other/$name"
for task in rays mirror joint agreement
do
    "$py" -IB "$p/$task.py" "$d/other" > "$d/$task-result.txt"
    diff -u "$p/$task-result.txt" "$d/$task-result.txt"
done
```

Expect silent diffs with the versions in [Set up](README.md#set-up). Inspect these outputs in order.

1. [rays](rays-result.txt) checks the source rows and the [T-2856 lag reconstruction](../optical-times/audit.py). For each setting compare the first of each pair of lower bounds (both signs free) to the cap. A dash means unusable. The two entries at the end of each competitor line give the lower bound and whether it exceeds the cap.
2. [mirror](mirror-result.txt) tests the first geometric example with weak late pressure, then two extra WAV columns. The later exact example is different.
3. [joint](joint-result.txt) recomputes lags per candidate time, then calls [alternate.py](alternate.py) for the residual ten pairs and the wider static grid. `nonpositive` means a necessary bound leaves room. A and B give the H0 samples at a minimum margin. `any` allows different filters for the two arrivals. In the static counts `common` requires a shared cutoff and `every` all three. `outer` adds a second background check, `256` also requires the 256-sample alignment, `128` requires all three lengths. In the final moving grid `same` holds each arrival's own cutoff fixed across lengths, `mix` lets that cutoff vary.
4. [agreement](agreement-result.txt) uses the two files separately. The shifted comparator takes the next retained nonfocal event's published lags in file order, wrapping within file. Both search gates must pass. The focal rows omit this comparator.

### Two extra WAV columns

The paper names only channels 0, 1, 4 as functional. As a diagnostic on 081356, use [@gulldan's T-2867](https://github.com/DenisSergeevitch/whales2human/pull/2867) and its [rounded predictor](https://github.com/gulldan/whales2human/blob/a294b589d4602fd603552e1d46b2c464e0a379c8/experiments/spare-columns/polarity.md) without refitting. Of 383 rows after the 32 s cut, 344 had both triggers. Among those, 234 lag predictions were within three samples, against 165 and 168 with the adjacent measurements. For the two focal rows the 2→3 lags measured −23.36 and −31.41 samples, against predictions −23.09 and −31.60 from the published H0, H1, H4 delays. Under either global sign the earlier weak-pressure mirror misses by over 77 samples on at least one arrival. An extrapolation to the other sign is unvalidated. Timing artifacts, extrapolated offsets and within-scene similarity limit this comparison. It gives no independent measurement of attitude or source identity.

## Blake Escarpment

Use [Set up](README.md#set-up) and the two Parquet downloads under [Rebuild the cases](README.md#rebuild-the-cases-from-clicks). In the same shell complete [Blake Escarpment](replay-echoes.md#blake-escarpment), including construction of the full local `echoes.csv` with both splits. The shorter public worksheet omits the required centre comparisons. The reader verifies each FLAC it uses against [17 original pins](audio.sha256) and [45 additional pins](echo.sha256).

```sh
"$py" -IB "$p/shape.py" "$d/echoes.csv" "$d/flac" > "$d/shape-result.txt"
diff -u "$p/shape-result.txt" "$d/shape-result.txt"
```

Expect an empty diff. In [shape-result.txt](shape-result.txt) E stands for a geometrically plausible return, D for two tracks. Each triplet is wins/ties/losses. The primary comparison uses only the centre waveforms. The substitute comparisons also require usable flanks. Both had full coverage, 92 development and 111 check matches per device. Time reversal changes the order of samples in the second vector. The same-event control compares the A waveform on another channel with the previous, corresponding and next A waveforms. It beats both neighbours in 69/111 E and 76/111 D at 384, 60 and 51 at 705. Changing channels can retain shared noise. No control here verifies the path.

## Credit and scope

Reuse [S130](../../SOURCES.md#s130-mauritius-sparring) for the paper, optical table and both WAVs and [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive) for the original Blake audio. [Full credit, earlier work and use terms](replay-echoes.md#attribution-and-independence). Thanks to Berkenbaum et al. and the field teams for the assignments and data, to the T-2856 contributors for the localization replay and to @gulldan for the extra-column diagnostic. The [release dictionary](https://cian.lis-lab.fr/pub/CIANSCAPE/JASA_Physeter_VocalSparring/02_notebooks/README.md) describes optical validation at train level. Original media and source tables remain with the providers.

The [initial plan](https://github.com/wargoblin/whales2human/blob/7b1b0ea7924cc935a92f8bfdf501b9df7c5ddbac/experiments/ble-missing-middle/isolated-plan.md) concerned an already selected pair and reused Blake matches. [Later entries](isolated-plan.md) identify what was known at each step. These branch commits document order of work. Codex wrote the public scripts. Separate Sol implementations reproduced the main angle and timing counts, static fits, coverage and waveform contrasts. The same observations were used throughout. No biological replication.
