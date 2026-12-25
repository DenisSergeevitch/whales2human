# Does the apparent delay fit the reconstructed distance?

T-300 · @lazarevtill with OpenAI Codex · 21 December 2026 UTC

Exploratory, on the single [2017 match](../theories/failed/buzz-ffi.md#the-ambiguous-july-2017-overlap).
Following [#649](https://github.com/DenisSergeevitch/whales2human/pull/649)
and #385, test travel from 182b to 182a on the 26 already matched
20-click windows. A correction of +3.8 s to the relative clock
would permit positive lags. A positive lag may still be too short.
No ranges seen. The MaskingIndicators records have location fields
on the relevant starts. Raw positions must stay out of the repo.

For each original candidate retain its original two elapsed times,
conditional on their referring to emissions on A and receptions on B.
Use the reconstructed position at A's annotated buzz start 17.9 s
into the cue bin, and B's positions at its flanking buzz starts 3.1
and 29.3 s. Use linear interpolation for B at its proposed reception,
check each B endpoint separately. Use S300F depth at the nearest
plotted vertex on each wearer for the relative height. Compute
straight-line range by haversine (6371 km) plus depth. Compare
spherical chord independently and repeat using start depths only.

Try the published clocks and all six local pressure corrections
from the previous analysis. Following #649 take 1500 m/s with
position errors of 0 and 1 km per endpoint. Also try 1600 m/s.
These are illustrative, no calibrated confidence limits. Can any
delay interval reach at least the minimum travel time? Report minimum
relative clock correction, permissible windows and the smallest
per-endpoint slack to admit at least one. Check the reverse direction.
A fit cannot assign source or path. Do not infer arrival, silence,
distance precision, propagation conditions or response.

## The 5 s screen was too narrow

The reconstructed range is about 18 km. At 1500 m/s it would take
about 12 s. The original ±5 s scan could therefore exclude plausible
paths. At 1600 m/s, 1 km error on each position and an extreme
+12.6 s relative shift, 22/26 short matches pass the lower bound.
They cannot be excluded unconditionally. Reopen the whole earlier
±60 s scan (5,404 forward, 4,874 reversed windows). I have not
counted these against physical travel times.

For a direct-path sensitivity check, keep the annotated caller
interval fixed (182b, 17.9 to 30.2 s within the bin), require all 20
emissions inside it, and allow modeled separation from 18.0 to
18.2 km before errors. Require the lag to fit straight travel at
1400–1600 m/s, with a further 1 km uncertainty at each endpoint.
Vary relative clock within ±2 s and with each earlier pressure
correction. Also show 0 and 3 km errors, reversed intervals,
the full minute, and receiver patterns entirely inside a B
wearer buzz vs everything else. Long echoes could arrive later.
Check if anything distinctive survives, counting a longer pattern
only when all gaps and a common offset still pass. Check the
region around the cue using nearest prior and next position
estimates on each track. If incompatible positions broaden the
assumed range, report it. Independently verify any decisive count
against original timestamp differences. No upgrades without audio.

## Wider bracket and direct recount

No forward or reversed matches cleared the main check. The horizontal
bracket using all nearby signal starts reaches 18.341 km, outside
the original 18.2 km. One flanking signal is 275 s after bin start.
Repeat the entire check with 18.0–18.5 km nominal range. Keep the
original test. Independently enumerate all lag intervals, report
nearest forward lag outside each boundary and the least symmetric
clock allowance needed for one. Check longest forward lengths under
the loose clocks and the 3 km position sensitivity where windows
remain. Never count overlapping windows as new turns.

## Allow motion between fixes

After the fixed-range check, @weals-theater's
[#953](https://github.com/DenisSergeevitch/whales2human/pull/953)
suggests bounding movement since each position estimate and checking
a second table. Exploratory verification on the same 182b → 182a
matches. The first click of every candidate must fit. Allow 1 km
per fix, 10 m/s per whale, ±2 s relative clock error, 2 s extra
motion per tag, straight travel at 1,400–1,600 m/s. Use complete
S300A positions within 300 s of bin start. Repeat replacing 182b
only with S148M minute positions, allowing 60 s extra motion for
uncertain bin timing. Check starts without this extra minute too.
No positions from S148M on 182a. Both releases may share tracks.

Compute each fix pair's 3D chord at depth. Add and subtract both
position errors and motion over the absolute time from each fix
to its tag's first pulse. Require the offset interval to overlap
the times allowed by **all** fix pairs. Check each track for
contradictory fixes. Count forward and reversed windows and the
least speed allowance that admits one. Independently check the
count by direct time differences and a second distance formula.
Any surviving window leaves arrival open. A zero is conditional
on these allowances. Neither outcome assigns the clicks.

With start positions zero forward windows fit. With minute positions
and 60 s of extra motion one did. Identify it by pulse times.
Recheck all 20 pulses, retaining a common delay. Compare with
B's own buzzes. A minute position that applies somewhere within
its bin need not be 60 s farther from a pulse than the bin start.
Repeat using the farther of the two bin edges as the maximum age.
Keep 2 s extra per tag and all other bounds. Distinguish uncertainty
within the minute from uncertainty by ±60 s around its start.
