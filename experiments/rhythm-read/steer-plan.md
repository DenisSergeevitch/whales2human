# Do shared endpoints help align four channels before reading the rhythm?

29 December 2026 · T-4955 · @eugeneasib with OpenAI Codex · synthetic methods only

The [timing test](timing-plan.md) lost paired readings especially in weak
and impulsive noise. Removing the screen [admitted too many one-sided
readings](bypass-plan.md). In two earlier local panels of 8,000 backgrounds
each we also tried Guard with the 98th percentile gate (G98). It met the
pooled criteria there but read only 589 and 598 P5 pairs per 2,000
impulsive backgrounds. All earlier results informed this plan. No shared
draws with the new test. No recordings, dates, callers, listeners,
behavior or progress claim. See the [start guide](../../theories/current/start-detection-guide.md).

One competing explanation is that timing uncertainty itself defeats
recognition. Another is that a fixed channel delay weakens otherwise
usable pulses. At the end of one 256 ms window, estimate a delay correction
from the two endpoints alone. Does this improve paired reading over G98
in the two difficult modes without excessive false or one-sided labels?
The filter can also suppress noise. Any gain tests the whole change.

## Locked inputs

Use [scenes.py](scenes.py), [screen.py](screen.py) and [timing.py](timing.py)
at f090f545, with PCG64 seeds [panel, mode, i]. Calibration panel 29126901
has i=0…999 per mode. Test 29126902 has i=0…3999 per mode. Modes 0…3
are ordinary, weak, impulsive and echo. Use build with CAL, TEST and
SHIFTS set to 29126901, 29126902, 29126903. Retain the two controls in
calibration, the first 30 windows on test. This is the random displacement
test of [the timing plan](timing-plan.md). For each background displace
the three interior slots independently by uniform integers −16…16 with
seed [29126903,mode,i], shared across all 28 target and challenge forms.
A calibration and test background never overlap. No exclusions. Stop on
invalid values. The scorer sees only the four waveforms of each window.

## G98 and Steer

As in the [original plan](plan.md), sample at 16 kHz. In float64,
n=0…4079, k=0…3, let x(k,n) be raw channel k at n+k. G98 uses
sum over k of x(k,n) divided by 2. Steer tests slopes s=0,−.15,.15,−.30,.30
in that order. Write w=2π·3400/16000 and a=w·s·(k−1.5). Replace x by

    cos(a) x(k,n) + sin(a) [x(k,n+1) − x(k,n−1)] / [2 sin(w)].

Use adjacent raw samples even at the edges, with zero outside the raw
array. Sum over channels and divide by two to form each beam. This
three-sample approximation targets the template frequency. For each
beam take r as its RMS over n=0…511. Use p(u)=exp(−.5(u/3.5)²)
cos(w u + .012u²), u=−7…7, and C(z) the dot product of p with
beam[z+u]. Pick the slope maximizing max over t=620…850 of
(C(t)+C(t+3200))/r, first slope on ties. Use only its beam thereafter.

Score each beam of interest following [Guard](timing-plan.md). In label
order W+, W−, P+, P−, offsets d are (560,1280,2160),
(1040,1920,2640), (672,1440,2272), (928,1760,2528). Keep three t
with largest endpoint sum, earlier on ties. For each slot of each family
join n=v+d(+) and v+d(−) for v=585…905. Use all edges together. Let
B(n) be the beam sum and L(n) the size of n's connected component.

For each retained t and each positive label sum the following over its
three slots. Maximize over z=t+d−20…t+d+20 separately per slot:

    sum_u p(u) B(z+u)/L(z+u) divided by r sqrt(sum_u p(u)^2/L(z+u)).

Use the maximum sum across retained t and both labels as the gate score.
Independently for each t and slot, pick the label with largest max C(z)
in that label's ±20 range, first label on ties. Choose t with largest
endpoint sum plus its three winning raw scores, earliest on ties. Require
agreement of all three labels and every winning score divided by
r sqrt(sum p²) above the floor, otherwise abstain. A label requires
both this rule and the gate. Calibrate separately for each method.
Per background take the maximum gate over both controls and the maximum
normalized raw score over both controls, three starts, labels, slots
and shifts. Use the 3920th and 3800th smallest of 4,000 respectively.
Both comparisons are strict greater-than.

## Decision fixed before scoring

Use one background as the unit. Count every rejection as a missed
opportunity. Thirteen simultaneous one-sided Hoeffding bounds at total
error .05, conditional on calibration, with radius
r(n)=sqrt(log(13/.05)/(2n)) for [0,1] variables, doubled for paired
differences in [−1,1]. Assume independent backgrounds with fixed mode
counts. No independence between variants. Require all of the following
for Steer.

- On 16,000 backgrounds upper bound ≤5% for either control to pass the gate.
- For each family, lower bound ≥50% on both forms read correctly over all
  16,000. On the 8,000 weak and impulsive backgrounds combined, require a
  lower bound ≥2 percentage points on this paired gain over G98.
- For each family, four separate upper bounds ≤5% over all 16,000.
  Count one-sided label availability and any wrong label on the true
  pair separately. For mixed forms and single-slot omissions separately
  use the within-background mean of six indicators for any label.
- In addition require zero observed paired gate switches per family.
  This finite check confers no universal guarantee.

The gain margin is one more complete pair per 50 challenging backgrounds.
Report both methods, wins and losses, direction of one-sided readings,
abstentions, by-mode counts and sensitivity to omitting a mode. These
slices are descriptive. A failed gate stays failed. Shared generator
assumptions, channels and endpoint spacing limit transfer. No further
tuning on this panel. Run python3 -IB experiments/rhythm-read/steer.py
with CPython 3.12.16, NumPy 2.3.5 and SciPy 1.17.0.
