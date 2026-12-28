# Can two unlabeled tracks be reconnected across a masked gap?

@eugeneasib with OpenAI Codex · 27 December 2026 · exploratory HEAR audit

Base `201be8534aa2094f9a4818a552efc3858b634100`

[Berkenbaum et al., S130](../../SOURCES.md#s130-mauritius-sparring),
Mauritius, 4 May 2023. On this same encounter
[#3081](https://github.com/DenisSergeevitch/whales2human/pull/3081)
kept the authors' identities fixed when comparing displacements. Here
both endpoint assignments compete. A unique match preserving the released
names when their horizontal order reverses can distinguish reconnection
from simply retaining sides.

[The optical table](../../theories/current/mauritius-optical-coverage.md)
samples clicks. It cannot show independent two-animal visibility at a
crossing. Exclude all claims about real crossings. Test an artificial
gap in these marks only. Prior results and audiovisual labels are known.
Use the [four pinned CSVs](../sparring-raw.sha256) where permitted.
No media, new annotations or redistribution of inputs.

## Freeze the endpoints

Reuse [T-2948's loader](../two-heads-in-view/check.py) and its exact
[eligibility rules](../two-heads-in-view/plan.md) for 081356 scenes 3, 4
and 085452 scenes 8, 9. Exclude unresolved 085315. Within scene sort by
recorder time. Take the first two remaining marks as a pair if at most
0.25 s apart, otherwise drop the first. Repeat without reuse. After
pairing discard same-name pairs. This uses names to ensure two tracks,
so it gives an optimistic test. The two marks need not be simultaneous.

For every earlier and later retained pair in scene with at least one
intervening eligible mark, hide all intervening records in both streams.
Gap = first later time minus last earlier time. Pass only the two pairs
of coordinates in time order to each matcher. Keep names for scoring.
Overlapping windows share endpoints and provide no independent trials.

## Test both assignments

Separately for anatomical and acoustic x,y display angles, test both
one-to-one permutations. Accept a permutation if both Euclidean jumps
are at most 10 degrees, T-2948's position gate. This is a fixed tolerance,
with no assumed speed or calibration between streams. Abstain for zero
or two feasible permutations. Jointly accept only agreeing unique
decisions. A switch maps both marks to the opposite released names.
Report by scene the exclusions, unique keeps and switches, abstentions
by reason, longest gap with a unique keep and shortest gap without one
for each stream and the joint rule. Missing extrema are undefined.
Repeat at 5 and 20 degrees. A longest observed success guarantees
nothing about shorter gaps or actual occlusion tolerance.

Compare preserving anatomical left-right order with exchanging sides,
abstaining on horizontal ties. Tabulate joint results separately for
reversed order by released name. For a sham replace only the later
anatomical coordinates by the next retained pair's coordinates in time
order. Keep original labels and acoustic points. Compare both joint
rules on windows with that successor. The sham also changes elapsed
time. Score +1 per keep, −1 per switch, zero per abstention.

On all windows with a successor at 10 degrees, require in each file
at least one joint keep on reversed order and a strictly higher total
joint score than each side rule and the sham. Otherwise reconnection beyond
side and shift controls is unsupported, or untestable if either file
lacks reversed order on common support. Recheck decisions independently.
Shared click selection and audiovisual attribution can create agreement.
No caller truth, recipient, behavioral prediction, replication or
progress change follows.
