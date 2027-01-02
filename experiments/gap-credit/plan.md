# How often could the same last click get credit for two silences?

2 January 2027 · T-3198 · @weals-theater with OpenAI Codex

At Blake Escarpment [#3198](../../theories/failed/coda-answer.md)
counts 72 silences among 402 coda and direction combinations. The
authors explicitly count a direction again at a second coda. These
rows need not imply different animals. Could many of the *positive*
rows even use the very same recorded click to start the gap?
[#3948](../../theories/current/late-track.md) showed that later
detections can change whether a track appears silent. Here we do
not change the detector or the list of gaps. We bound how often
their starting detections could repeat, given the printed geometry
and timing alone. A nearby rival with its own clicks is a reason
that even geometrically possible matches may be false.

Exploratory audit. I read the method, scored totals, code and example
rows including open gaps. No result from the overlap calculation yet.
No prediction time, training, new dates or progress claim. A count
of distinct starting detections cannot establish independent trials
or a response. We cannot identify who produced or heard a sound, or
the onset of a behavioral pause. See the
[listener guide](../../theories/current/listener-summary.md).

## Inputs and exclusions

[SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive),
University of New Hampshire, JASCO Applied Sciences, ADEON and NOAA
NCEI. Use @sergey-nechaev and @lemonleks's [#3198 rows](../coda-answer/rows.csv)
and [printed detections](../coda-answer/scored/score-listeners.csv)
at 7c3fa798c083ac31a72abbe86505265e0ee5d7d3. Verify SHA-256.

- rows.csv `73699435c8c9e41d2d7f9330e4709eb124294129b98022800c95f878b8f7a15b`
- score-listeners.csv `b890b90e45cf36e7bdf3ad743a3f09eba97e7eee18fea428c908198e4adcd54a`

Keep #3198's full scoring set at the coda, including uncertain species,
closed-band callers and all recordings previously inspected. Match
by recorder, recording and first time, requiring one eligible row.
Use no signed north, cross-recorder or cross-tracker association.
[Known faults](../../tools/known-faults.md) include uncertain direction,
tilt, hum, species and detection. The angle between recorded directions
survives common rotation and reflection of their frame. The calculation
is local to one file. Keep files of one date together for reporting
and give results also without each date. No significance calculations.

## Bound the number of distinct left endpoints

1. Verify 402 rows with window coda and 72 having silence >0, including
   inf. Use only these positives. [#3198's code](../coda-answer/answer.py)
   establishes necessary conditions for the time x of the recorded
   click immediately before the gap. Let a and z be first and last
   coda time. Let p be the printed pace in seconds. The last click
   before a must be no older than twice the unrounded pace to qualify
   as a listener. The first accepted gap starts at or after that click
   and no later than z+4. For a finite printed length L, the next
   click also falls before z+17, the end of the search. Hence use
   [a−2(p+.0005), z+4], reducing the right endpoint to at most
   z+17−L+.0005 in the finite case. Pad outward a further .001 s
   at both ends. Roundings only widen these necessary conditions.
   Never equate the length of a censored gap to infinity.
2. A shared left endpoint requires the same recorder and recording,
   intersecting time intervals, and a direction within 3° of both
   original estimated listener centers. The printed bearing and
   elevation each have up to .05° error. By the triangle inequality,
   centers more than 6.2° apart on the sphere rule out a common
   click. Use closed inequalities and 1e−8 degree tolerance.
   Allow different gap lengths even for shared starts, because a
   different gate can admit a different next click.
3. For each file partition positives into the minimum number of sets
   whose members pass the pairwise compatibility checks. Give an
   exact cover and verify by finding a largest pairwise incompatible
   subset or a separate complete search. Print nontrivial compatible
   sets and their common time intervals. The minimum is a **lower
   bound** on distinct detector events. Pairwise compatibility does
   not ensure one common direction or a realizable click train.
   Count also the positives with no possible partner. Repeat with
   time alone and angle alone to see which test helps.
4. Retain the limited prediction that ≥90% of the 72 start detections
   must be distinct only if this lower bound reaches 65. Otherwise
   withdraw it without claiming actual repeats. Give the corresponding
   fraction dropping each UTC file-start date in turn. As a secondary
   timing check count any finite positive rows whose left endpoint is
   forced before a, or before z, under these same bounds. This tests
   index reuse and time order, with no change to the published
   comparison against shifted codas.

From root run `python3 -I experiments/gap-credit/analysis.py`
using Python 3.12. A direct check needs preserved detector click
indices at both ends of every score and a second receiver.
