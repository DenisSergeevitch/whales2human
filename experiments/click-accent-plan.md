# Does a higher centroid precede a longer interval?

Exploratory reuse of [S04](../SOURCES.md#s04-may-recordings), aware of
T-202 and T-215 path problems. Inspected manifests, available filenames
and prior methods, no centroid versus gap scores. Use launch clips with
local audio (140a 2/3/15/16, 140b 11–14/25, 143a 1–5/7/9),
first-sheet valid ordered rows with binary focal flag. No recipient
identified. Test within-coda arrival timing conditional on continuation
to the next annotation, without inferring silence or a direct path.

At 4 ms past each interior mark, use power centroid (1–20 kHz,
Hann, 3 ms centered on largest absolute sample within ±1 ms,
also 1.5 and 5 ms). Require both current and previous clicks to
have complete cuts, no other mark within 20 ms, peak at least 8 times
RMS from −15 to −5 ms, and no absolute sample >=.999 within ±4 ms.
Repeat at ratio 12. Rival explanation is local rhythm and received
level or noise changing with beam and path.

Fit separately by date without tuning or transfer. Within clip × focal
flag × click index cells of at least three, regress next gap in ms
on centroid in kHz adjusting for previous gap, mean preceding gaps,
previous centroid and both log peaks and log noise levels, with cell
intercepts. Compare slope to zero and to rotating current centroid
forward one row in time within each cell. Require at least 30 clicks
and three clips per day, positive slope above rotation both days,
positive under each clip deletion, window and noise check. Insufficient
support is inconclusive, otherwise retire on failure. Report exclusions,
individual contrary examples and deletion ranges, independently recompute
slopes. Replay with python3 -IB experiments/click_accent.py "$D"
using inputs.sha256 and may-audio.sha256. Seek independent paired
receivers and new dates before interpreting a surviving association.

## Supplemental inventory check after the primary score

I overlooked 143a 6 in the directory. Preserve the 16-clip results
(1.799 and 1.056 ms/kHz, both unstable to clip deletion). Add 143a 6
only as a sensitivity on 23 May under exactly the same rules. Recount
next gaps at most 20 ms and audit cross-recorder duplicate intervals.
