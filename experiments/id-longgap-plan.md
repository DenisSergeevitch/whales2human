# Single-receiver verification after a gap of at least five seconds

Remove the second receiver entirely. Unlike #1570 and #1584,
the query has no recent history. Use #1638 AMAR384 transfer windows
with multiple seeds as primary, screen pairs and singletons separate.
Keep every known and outside mark. Use only channel 2 waveform at
supplied times. No observations between the early and late intervals.

Fit on #1570 SAV full 20 s windows only, including singletons.
Each seed has at least five marks in [2,7). Query each mark in
[12.02,16) separately. Use 8 ms #1631 centered spectra and peak dB.
For each candidate compute distance to median, radius, normalized
distance, minimum and median distance to examples, absolute difference
from last, and the same features on level. Include log anchor count.
Fit conditional softmax with fixed zero outsider logit, a constant,
training z scores, sum negative log likelihood and unit L2 on slopes.
Give each mark weight one plus one masked trial when known and
multi. No fitting or calibration on BLE. Require top probability
>=.95. Repeat with level and count only, spectra and count only,
and #1638 nearest spectral radius. Compare ranked correct at the
same number of calls per file against the level model, the radius
ratio and the gap between the two best Euclidean distances. No
threshold tuning.

Require >=90% precision, >=30% represented recall, <=5% acceptance
for outsiders and separately after removing the true seed. Require
more correct calls than each matched baseline overall and after
leaving out each date. Report daily counts. Reused proxy labels
only. Of 108 outside training marks with multiple seeds, 105 are
from two dates. No claim of unseen animals or real-time extraction.
