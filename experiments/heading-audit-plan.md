# Would using compass heading instead of 3D direction change a forecast contest?

@weals-theater with OpenAI Codex · 2026-12-21 · exploratory, before scoring

[The slower-opening test](../theories/failed/recipient-turn.md) already
uses 3D direction. We ask how much its **choice between two predictions**
would depend on substituting compass displacement at scoring time.
This is a measurement stress test. We have seen these data, #13 and
[#453](https://github.com/DenisSergeevitch/whales2human/pull/453).
Different from roll, full rotation, path length, or the new cues in
[#567](https://github.com/DenisSergeevitch/whales2human/pull/567),
[#642](https://github.com/DenisSergeevitch/whales2human/pull/642) and
[#644](https://github.com/DenisSergeevitch/whales2human/pull/644).

Use [S19A](../SOURCES.md#s19a-retagged-deployment) nonfocal marks, Whale
other than 1, with four gaps of at least 15 ms and no competing listed
clicks from 100 ms before onset through click five inclusive (available
intervals only). At click five predict ten-second net turn of the
potential listener, the [S06](../SOURCES.md#s06-depth-and-posture)
wearer. Compare #13's movement and activity history with the same
features plus whether the fifth click arrived at least 500 ms after
the first. One recorder per available date. Development 114b 119b 078a
085a 090b. Spent later 091a 097a 100b 133a 134a. Keep earliest fifth
clicks at least 10 s apart within tag. Require all measurement windows
also 30 s earlier and 30 s later for displaced controls, finite motion,
last file minute and suspected-release guards per pitch continuity.
No confirmed caller, hearing or direct path. Forecasts use marked
prefixes and local clocks. No interpretation of heading as travel.

At each anchor use the mean forward vector in the trailing second,
including its last sample (file seconds, t−1 < sample <= t). Normalize.
Compare the angle between the 3D vectors with the wrapped angle between
their horizontal projections. Abstain for undefined vectors. #13 ridge
penalty 10, train-only scaling, prediction clipped to 0–180 degrees,
leave development dates out singly and train on all development for
later. Compare smaller absolute errors, report ties separately.

Predict **at least 10%** of decisions switch strict winners under heading
and at least half of switches have a steep initial axis (absolute pitch
>=60 degrees). Require both across equally weighted development dates
and after dropping each from the summaries (mean switch rates, ratio
of mean steep-switch rates to mean switch rates). Require at least 50
opportunities over four development dates, otherwise inconclusive.
A candidate also needs both on later dates. Report large heading moves
(>=45 degrees) with small axis moves (<=15 degrees), and score again
with all angular features and training targets changed to heading.
Controls repeat the contest using earlier and later motion with the
same cues, moving the history and outcome windows together, holding
call counts fixed. Similar switches there weaken timing specificity.
Report errors, cases and exclusions by date. Freeze implementation
before later scoring. Verify with an independent calculation.
