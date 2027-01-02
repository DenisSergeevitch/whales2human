# Can the published array geometry explain the failed sound check?

27 December 2026, 08:46 UTC · @Serouce · exploratory sensitivity
within T-3831. Added after [the four failures at common angles](https://github.com/Serouce/whales2human/blob/ca33003971fad75a182d0998afb09d2c9e03b078/experiments/listener-grid/witness.txt).
The original direction and full count row were reproduced at zero for
all nine listeners in those files. Only the 25 August 2022 example
still changed sign somewhere. Keep those outcomes and all original
checks. No calculation below has been scored yet.

The [review of T-3151](https://github.com/DenisSergeevitch/whales2human/pull/3151#issuecomment-8082461275)
estimated horizontal axes from listeners. The release also stores
three components **before normalization**, rounded to three decimals
([every_click](../whale-minutes/tables.py)). Their length was screened
in the newer coordinate system. Both the horizontal projection and
the length can instead be recovered approximately in the older system
without fitting anything to the listener rows.

Use the [same cases, inputs, exclusions and units](plan.md) plus
[detector hashes](detector.sha256) and [release code and array hashes](calibration.sha256)
at the plan revision, normalized to LF. Reconstruct the matrix R in
[listen.py](../whale-minutes/listen.py) from the corner and arm
lengths in [recorders.csv](../whale-minutes/recorders.csv). Corner
is hydrophone 3. Subtract vertex 3 from vertices 2, 4 and 1 of
[lander.VERT](../adeon/lander.py) in that order and divide each row
by the respective arm length in metres. There is no row for either
recorder in [moved.csv](../whale-minutes/moved.csv). Let T and up
come from the original [array.json](../slow-listeners/array.json)
for that deployment. For each released column vector v compute
w = T R⁻¹ v in double precision. For angles use `lander.azel` on w
normalized, with horizontal axis the normalized cross of up with
(1,0,0) and second axis the cross of up with that axis. For lengths
use |norm(w) − 1| < 0.12. Keep loud and alike thresholds on the
stored numbers unchanged. No optimization of angles or thresholds.

At zero compare all four combinations of old and new angles and
length screens, applying the caller exclusion after each projection.
Count original start–direction pairs recovered within 6°, at exactly
their original centre and at that centre with all 24 activity bits
equal. We expect changing **both** to improve the last count relative
to the review axes and release length. Ties or worse fail. Also
report how often a nearby comparison gives the printed signed change.

Repeat the primary grid search with both changes. Evaluate the
same weekly bound. Compare every original member of the four failures
at the same angles against sound again. Report if the evidence is
lost, unchanged or restored, without requiring a particular answer.

If there are new always-matched reversals in open cells, check all
such cases from the first three other files per deployment in UTC
order, or all if fewer. Use identical [sound rules](follow-up.md),
including agreement for both signs over positive widths and no missing
support on sound. For 2024 use the corresponding calibration from
the same JSON and read the four-channel FLAC at 16 kHz. Give separate
counts for the three previously examined files and the additional
ones. Any missing or failed file stays in the list. These selected
replays cannot establish a frequency of reversals in original audio.
The pooled claim remains restricted to reconstructions.

### Added on 27 December at 08:49 UTC

The exact centre and bits count rose from 95 to 930. The original
names of the directions are part of that comparison. Before examining
the bits alone, drop the exact-centre requirement and count equal
24-bit vectors at the closest centre within 6°. Score missing as
unrecovered. Compare the two reconstructions on the same original
opportunities. Count gains, losses, ties and weeks with net gains
or losses. This lets even a different adjustment of the direction
label in every case explain a match within that range. Also report
the comparison restricted to cases matched by both methods. No
change to the planned score.

### Added on 27 December at 09:02 UTC

One of the four reversals in the transformed search, on 17 October
2022, failed on sound. Check the inputs to explain this particular
failure. In each of the six recordings compare the usable peaks with
the released rows in time order. Recreate the fields in
[every_click](../whale-minutes/tables.py) from the original usable
float32 rows. Use seconds as given, loud to one decimal, alike to
two, and the three components obtained with R to three, stored as
float32. Report exact equality and any mismatch. No retiming.

If all these fields agree in the October recording, try all eight
combinations of released and original precision there. Switch the
loud, alike and three-component inputs separately. Use the exact
DuckDB gates on released values and the original detector gates on
the other values. The original vectors are T applied directly to
the unrounded detector components stored as float32. Use the same
caller exclusion, one-millionth degree sweep and the previously
selected case. Report widths for all signs. This is a diagnostic
of one known failure. No change to the counts or case selection.
