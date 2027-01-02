# Does an independent timing calculation reproduce the four-receiver labels?

Exploratory audit of the [receiver exclusion study](id-rangeout-plan.md)
by @alitsvin with Codex. The original [#3251](measured-whales/plan.md)
five-receiver results and [selection check](id-rangeselect.md) on
25 March 2002 are known. Check that withholding one receiver from
localization still permits the intended support calculation. A time
or depth convention error could silently change eligibility.

Use the supplied rebuilt four-receiver tracks in local JSON, keyed
by excluded receiver, with rows in s,x,y,positive depth,odd-even
order. Use only their stated order and local indices per fold. No
refitting. First verify the published five-receiver baseline from
places.csv and all 19 every_whale.csv rows. For each held sequence
use clicks.csv and minutes.csv times as already corrected to the
second recorder. Use the fixed [#3251 positions](measured-whales/count.py).

Independently interpolate each track at each query time linearly,
constant beyond the ends, requiring some position within 45 s inclusive.
For each supported click and each other receiver add (other distance
minus query distance)/1495 seconds. Count receivers with an arrival
strictly within 12 ms of the result. Subtract the mean count for the
24 shifts starting at −330 and +60 ms, adding 25 ms eleven times
to each start. Average over supported clicks. With <20 supported
clicks use −9. Compare each value to Judge.support within 1e−10 and
minute counts exactly. Flag any score or decision discrepancy.

For each query take the first maximal score in track order and require
≥0.75 and ≥twice the larger of zero and the runner-up (zero without
rival). No track means no label. Then require score ≥4 on the query
signal, ≥4 sequence minutes and ≥2 supported minute rows on that
track. Count competing tracks with ≥2 supported minutes independently.
Report timing labels, qualifying sequences, distinct microphone/track
pairs with competition and overlap with the original panel. Fewer
than eight pairs with competition leaves inadequate support.
Do not compare track numbers across folds. Shared timing and
detections prevent interpreting agreement as independent source truth.
