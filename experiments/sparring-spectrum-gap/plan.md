# T02 · Does a partner's spectral balance help time the next click?

2027-01-02. Local plan, @691354-sudo with OpenAI Codex. Freeze before
computing spectra, choosing models from scores or fitting. Exploratory reuse.
Closest: [#2545](../sparring-raw-plan.md) tested copying a pace change, and
[#130](../../theories/failed/sparring.md) used received level to predict counts
in the same Mauritius encounter. [#5445](../../theories/current/level-motion.md)
targets image motion. I saw their summaries, file headers, scene counts and
one matched row. No outcomes reserved. Distinguishing observation: lower timing
error from the shape of the partner's raw spectrum even given both received
levels, B's spectrum, identity and recent timing, lost when A spectra are shifted.

## One encounter, 4 May 2023
Use [S130](../../SOURCES.md#s130-mauritius-sparring), Berkenbaum et al.,
[CIAN](https://cian.lis-lab.fr/pub/CIANSCAPE/JASA_Physeter_VocalSparring/).
All files in one local directory with original basenames. Verify these SHA-256
pins before scoring, from #2856 and #2545. No redistribution of source files.

```text
e4e428b7bb2a94f60577ea2621c5b486221e63197f81f991ba82f66c9886c99b  20230504_081356UTC_V12.wav
3cccb8d2c43ea557df65ac18073dc00175f7f91bceae3257b38375201e976a22  20230504_085452UTC_V12.wav
e51427a084b2c0930e39b2c320b3764e4335f4576076e2fa39f53de5222ff879  20230504_081356_validated_clicks.csv
172a78b81424c36d5fe80a64fce8cf5d62e20fcbfe656530a05462d8b9d62f9f  20230504_085452_validated_clicks.csv
d7c86ff2832a5c3777c3b135004bed99ab81ace0bc2335252e6291b98d7edf9d  localization_optical_dataset.csv
```

Each WAV covers [0,96.541875) s at 256 kHz, five signed 16-bit columns.
H0,H1,H2 are columns 0,1,4 per the CIAN dictionary (SHA-256
31a48e8dae7ef014235cf332838d78a0148a38f900e3eec57c8bbfde652cc183).
Use all validated T_H0 arrivals sorted by nearest sample, then file order,
on the following manual tracks (Ali,Daren) per #2545. Use entire scenes:
081356 scene 3 (3,4) training, 085452 scene 8 (8,9) primary evaluation.
Scenes 4 (6,5) and 9 (11,10) are weaker label checks with the SAME model
from 3. No tuning. No other scenes, 085315 lacks a resolved pair. All views
share a day and pair. These are sparring trains, not the pre-specified quiet
coda test. The optical team compared array directions and video. Labels are
retrospective. No new encounter, live prediction, response or hearing claim.

## One decision per B mark in both directions
1. At B time t + 3 ms issue a forecast of the gap from t to the next listed B
mark in this scene. B needs three preceding consecutive gaps in [50,600] ms.
Pick the last other-track A at or before t minus 100 ms. Require age <=600 ms
and the preceding three A gaps in [50,600] ms. Age and pace limits follow #2545.
No reselection. Reject if either selected anchor has another validated mark on
any track in that file within 3 ms inclusive (#2545). Use all marks including
unassigned ones in this veto. Time comparisons relative to t, on H0 only.
2. Extract 512 samples [anchor-256,anchor+256) from all three hydrophones,
no delay adjustment. Reject either anchor out of bounds, at signed limits or
with zero combined in-band power on any channel. Subtract each window mean,
multiply by symmetric Hann (denominator 511), then squared modulus of
unnormalized real FFT. L=sum bins 8..23, H=sum 24..47 (4–12 and 12–24 kHz,
upper limits excluded). Use broad fixed bands to separate frequency balance
from overall level. Level=10 log10(L+H), balance=10 log10((H+1e-12)/(L+1e-12)).
Use raw integer units. Use per-click medians across the three channels for each
feature. Run each channel alone too with same cases, refitting on scene 3.
3. Separately exclude no next B, or next B at or before issue. Keep all other
targets, including long gaps. A missing annotation does not establish silence.
For every scored case flag both anchors linked as in #2545: each has exactly
one optical row by session and rounded T_H0_clust sample, matching scene, track,
final_ID, optical_subset=1 and absolute T_H0_loc difference <=1 ms from T_H0.
Evaluate this subset without refitting. Exact clock within one file, no alignment
between files. As sensitivity repeat on cases where both anchors and the next B
have that link. No direct-path assumption at either animal, no travel-time bound.
Echo, off-axis reception, omitted clicks, later manual labels and common motion
can still explain a gain. No claim about emissions or changing behavior.

## Frozen comparison
One pooled fit per model on scored scene 3. Baseline columns: B is Ali (0/1),
three B gaps, three A gaps (each oldest first), age, B level, A level, B balance.
All gaps, age and target in ms, untransformed. Add one column, A balance.
Standardize each column by training mean and population SD (replace zero SD
by 1), center target, minimize sum squared residuals + 10 times sum squared
slopes, add training target mean back. No prediction clipping. Also compare
B's median of three gaps. Primary score MAE in ms, equally weighted decisions.
Report each direction and scene, wins/losses/ties by absolute error (1e-9 ms
tolerance), counterexamples and attrition. No independent-click intervals.
Shift control: on scored rows of scene 8 within each B, in time order, roll
only the added A balance column by every nonzero row shift. Keep model fixed,
combine both directions by all pairs of shifts. Report mean control MAE and
fraction <= unshifted MAE (+1e-9). Descriptive reference only. Repeated A
anchors and serial dependence preclude independent trials.

Require >=20 training rows, >=10 primary rows and >=3 per B in scene 8 or
call inconclusive. Require >=5% lower scene 8 MAE versus both baseline and
median (a practical screen, not an animal threshold), gain over baseline
in each direction, and <=5% shifts as good. Otherwise fail. A pass still
needs gain over baseline on all three single channels and on both linked
subsets (at least five each) to retain as a lead. Compare weaker scenes and
first versus second half by time (split sorted scored rows after floor(n/2)).
No new threshold after inspection. Verify by independent implementation.
Run python3.14 -I experiments/sparring-spectrum-gap/check.py DATA with NumPy 2.5.4.
