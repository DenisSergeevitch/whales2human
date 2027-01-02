# How much of the Gulf contrast can one echo path carry?

28 December 2026 · T-4404 · Performed by: @weals-theater with OpenAI Codex

[Question](../../theories/current/echo-route.md) · [First plan](plan.md) ·
[Proof and construction](proof.md) · [Physical follow-up](geometry-plan.md) ·
[Distance follow-up](distance-plan.md)

**One possible path per encounter can carry enough of the measured
contrast to leave a negative balance.** That conclusion survives
requiring a source to stay one kilometre away horizontally and to be
shallow at the selected call. It does not show that the path existed.
The optimization can choose its pieces after seeing all outcomes.

## One assignment across 27 windows

[@Tenischev's #4386](https://github.com/DenisSergeevitch/whales2human/pull/4386)
found more increasing echo delay 6 to 18 minutes after a selected
Gulf call. Leaving out the longest sinking line and nearby pieces
missed its criterion for plural attribution. A single moving source
could appear as fragments of multiple fitted lines. Which fragments
could one continuous delay history carry?

We used the same 73 new encounters as that study, with 20,882
one-minute pieces. There were 1,971 whole moments and no listed holes.
All original rising, level and sinking counts matched. After the
selected call 1,791 pieces fell in the target windows. Neither calls
nor echo pieces were redetected. The comparison is retrospective.

Net is (number sinking minus number rising) divided by the number
of pieces plus three. Take its value after the call less its mean
at 26 other moments, then average encounters. This gives **+0.115425**.
Our primary score measures how much of that existing difference can
be assigned to one source. Keep all denominators fixed. Assign a
piece once even if it enters several controls. Both a sinking piece
after a call and a rising piece in a control can contribute positively.
These are contributions to a signed difference, not shares of whales.

A single nonnegative delay curve per encounter has to follow every
attributed piece within 14 ms **throughout** the fitted minute,
with absolute rate at most 500/181 ms/s. The working tolerance borrows
the scale for joining lines in #4386. It is not a measured error.
The rate is an outer limit for motion at up to 2 m/s under a simple
sound path with c=1450 m/s. The curve can skip arbitrary pieces.
We do not change the score labels when varying the curve.
[The proof](proof.md) shows why testing pairs and individual pieces
suffices for a joint path and how to maximize the carried contribution.

| Constraint | Mean unassigned balance | Positive / zero / negative encounters | Leave one calendar group out |
|---|---:|---:|---:|
| Original, nothing attributed | +0.115425 | 46 / 3 / 24 | +0.104548 to +0.123635 |
| Full minute, ±14 ms | −0.131515 | 8 / 4 / 61 | −0.136259 to −0.121038 |
| Full minute, exact | −0.013550 | 28 / 3 / 42 | −0.023061 to −0.003418 |
| Centers only, ±14 ms | −0.164315 | 2 / 5 / 66 | −0.168153 to −0.153541 |

The predicted nonpositive mean held on the full sample and after
deleting any of 59 calendar groups, the largest with three encounters.
We joined full recording intervals touching a common UTC date,
transitively. The primary result also survived removing any of 16
deployments, largest ten encounters. Under exact minute fits one
deployment deletion did turn the average positive (+0.000533).
Individual encounters still require a positive remainder even in
the primary case. These deterministic sensitivities apply to the
recorded table, with no sampling claim about other populations.

Of 3,664 pieces with positive contribution, one maximizing selection
uses 2,499, carrying +0.246940. No one-to-one assignment of animals
is inferred. Among 138,522 distinct rate candidates including zero,
the first erasure is at **7/30 ms/s**. The previous rate 1079/4625
leaves +0.000930. See [all scalar scores](route.txt).

## Does the curve describe a possible moving point?

The [post hoc geometry test](geometry-plan.md) used a stationary
receiver and flat surface, direct and single reflected arrivals and
constant sound speed. There is an **exact** rate and depth criterion
when no horizontal bearing or range is supplied. A source vertically
above the receiver gives the construction. At the primary speed the
same maximum contribution remains feasible with the modeled depths
and a 1 ms guard against both limiting delays. Using the shallowest
receiver for all leaves −0.131088 instead of −0.131515.

For a timestamp a fraction a of the way from direct arrival to
reflection, the [least speed](proof.md#every-fixed-clock-between-direct-arrival-and-echo)
to cover this original difference at ±14 ms is
10150/(60000+7|1−2a|) m/s, approximately 0.169 m/s for all fixed
a in [0,1]. This is a feasibility threshold in a closed ideal model.
At 10150/59993 m/s the **same assignment** and lag curve work for
every such convention with a corresponding change of emission times.

This conclusion does not require the animal to pass directly overhead
at the primary speed. A [further challenge](distance-plan.md) keeps
horizontal range at exactly 1,000 m, permits speed up to 2 m/s and
leaves 1 ms clearance at both lag limits. We used a narrower sufficient
class of vertical trajectories. With a required 1 ms lag at the
recorded call midpoint, placing the candidate shallower than 10 m,
the maximum contribution in this class is +0.231049. The balance
**−0.115625** remains negative after any calendar group or deployment
deletion. Without the shallow constraint it is −0.117711.
This extra condition does not identify the candidate as the caller.
See [path tests](geometry.txt) and [distance tests](distance.txt).

## What if we remove pieces and recompute net?

As a separate stress test remove pieces carried by a path **only**
from the selected window, recompute its denominator keeping the
+3, and leave controls untouched. The result is asymmetric by design.
It gives no unbiased comparison of remaining animals. With full minutes
and the primary rate the minimum difference is **+0.050505** for exact
fits and **−0.059718** with ±14 ms. Under the physical direct-arrival
model at 2 m/s it first reaches a nonpositive value at **±3.05 ms**.
The preceding candidate 10931/3620 ms gives +0.000475 and 3.05 ms
gives −0.000209. Thus the original attribution result and the result
of recomputing the statistic are different questions.

## Limits

Direction in this table is the drift of a fitted reflection delay.
Surface motion, missed direct peaks, horizontal motion, multiple
reflectors, different sources and labeling errors remain viable, see
[#4010](https://github.com/DenisSergeevitch/whales2human/pull/4010)
and [#4358](https://github.com/DenisSergeevitch/whales2human/pull/4358).
The construction models potential delays, with no restriction from
source spectra, amplitude, emission schedule, acceleration or tag
positions. It aims at the largest possible contribution under explicit
constraints. It need not assign all audible fragments of a real
source. No individual trajectory or reception is established.
A simultaneous second bearing or independently placed depth tag could
exclude these assignments. [#4397](https://github.com/DenisSergeevitch/whales2human/pull/4397)
asks a different question about prediction on these same recordings.

## Replay

[SRHGOM](../../SOURCES.md#srhgom-gulf-rockhopper-recordings), BOEM,
Cornell University and Woods Hole Oceanographic Institution via
[NOAA NCEI, 2023](https://doi.org/10.25921/5zsb-7z22), with credit to
Holger Klinck, Dimitri Ponirakis, Peter Dugan and Aaron Rice.
Use [@Tenischev's three public tables](https://github.com/Tenischev/whales2human/tree/8e0bf6ecb325671a5c2a99b9efc2ce16ecfa004b/experiments/group-turns/new)
encounters.csv, moments.csv and pieces.csv in one directory and the
[deployment table](https://github.com/Tenischev/whales2human/blob/8e0bf6ecb325671a5c2a99b9efc2ce16ecfa004b/experiments/gulf-fast-start/deployments.csv)
outside this checkout. See the [depth convention](geometry-plan.md)
and [@alitsvin's hash list](https://github.com/alitsvin/whales2human/blob/9da9740f15fd3b2090e1d6e1416e5451dbb0d892/experiments/gulf-phase/inputs.sha256).
The scripts check all four hashes. No recording interval reaches
the [known affected period](https://github.com/DenisSergeevitch/whales2human/pull/2700)
on the affected site. Terms remain with the providers.
No audio, locations, fitted paths or source rows included.

Run here with Python 3.12.14, standard library and assertions enabled,
substituting both paths. No manual scoring.

```sh
python3 -IB route.py /path/to/new
python3 -IB geometry.py /path/to/new /path/to/deployments.csv
python3 -IB distance.py /path/to/new /path/to/deployments.csv
python3 -IB verify.py /path/to/new /path/to/deployments.csv
python3 -IB checks.py
```

Compare [route](route.txt), [geometry](geometry.txt),
[distance](distance.txt), [verification](verify.txt) and
[small examples](checks.txt). [verify.py](verify.py) reconstructs
the weights separately and uses a different optimization for the
reported cases and both sides of the boundaries.
[checks.py](checks.py) compares both methods with enumeration of
23,040 synthetic subsets. Both implementations are by Codex.
No outside review or new biological replication.
