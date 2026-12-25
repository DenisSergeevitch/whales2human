# Can a movement QC flag separate a persistent change of axes from a sharp turn?

21 December 2026 · @weals-theater with OpenAI Codex · local plan, before scoring.
Base 9fd51e07215717dc339d3bd649c5a0ab28373ac2. This is offline measurement QC.
No calls, caller, response, identities, sound forecasts or annotation edits.
Read the [field guide](../../SOURCES.md#s18-tag-fields), [axis notes](../../SOURCES.md#s90m-orientation-methods),
[DTAG-2 §§8–10](https://soundtags.wp.st-andrews.ac.uk/files/2013/03/d2tag2whale.pdf)
and [release metadata](../../SOURCES.md#s06-depth-and-posture). Inspected names,
sizes, hashes, MAT headers, dimensions and rates. Read previous work including
#13, #39, #90, #427, #531, #551, #567, #758, #800 and #849. No QC scores seen.

All 27 sw* MAT files of Jacobs et al. v2 in the [manifest](files.tsv) have
A, M, Aw, Mw, p, head, pitch, roll, fs (25 at 10 Hz, two at 12.5 Hz).
No separate cal, OTAB, fit quality, per-sample QC or verified mount events
in these inputs. Do not identify file count with the paper's 23 deployments.
Early panel through sw15_090 inclusive, later panel from sw15_091 inclusive,
including sw16_103. Group every file of a day together, even across multiple tags.
Freeze code before later scoring. These are spent project observations, later
dates are held out only for this QC test. No animal independence assumption.

## Three states and two checks

1. A sharp motion control is an untouched forward-axis change of at least
   30 degrees in six seconds, no change of the applied map. Within these,
   require for the stronger physical control a vertical reversal at the same
   centre, ≥2 m each way over the adjacent five-second legs and ≥3 of 5
   successive steps of the right sign per leg. This confirms vertical movement
   independently of the axes, never a fixed mount or a particular yaw.
2. A known coordinate change is a sustained proper rotation Q of *both*
   tag vectors, on a copy only, with the entire physical trajectory, p, time,
   and original body vectors held fixed. Correct map becomes C Q^T.
3. A natural step, even if strong and persistent, lacks a cause label.
   A simultaneous slip and turn, dynamic acceleration, field distortion,
   steady new heading and an unchanged correction after a slip are rivals.
   Treat unverified alarms as review candidates only. No physical specificity
   estimate. Never use these flags to relabel or discard a movement.

Define F from A and M as a right-handed numerical triad of unit A, unit
A cross M and their cross product, with vectors as columns. C = F(Aw,Mw)
F(A,M)^T is the applied conversion, a dependent diagnostic. Check that
C takes both raw vectors to their released counterparts (relative errors
≤1e-4). Examine full usable seconds for plateaux using first sample per
second. Count steps ≥1° between adjacent seconds with each of ten seconds
on both sides within 0.5° of its corresponding edge. Report exceptions
and magnitude, including variation too gradual for this check. This checks
processing, it cannot validate an unnoticed slip. On copies also check C
with corrected versus stale conversion (recompute body vectors under old C).
The tag-only detector below never receives a converted channel, marker,
pressure or event time.

## Frozen sampling and decision

Use file time starting at zero. End at the earlier of file end and 30 s
before the nine W02 suspected release times (experiments/dive.py).
Use disjoint 40 s tiles from second 40, drop incomplete tails. Require every
sample finite, depth ≥10 m, nondegenerate triads (norms >1e-8 and sine
between A and M ≥0.1 for both pairs), conversion check above, and applied
map within 0.5° of the first throughout. Count each exclusion in order.
Use one-second means of tag vectors, p and normalized mean forward vectors
(cos pitch cos head, cos pitch sin head, sin pitch). Each bin [s,s+1)
gets its native samples. Reject degenerate one-second summaries. Motion
controls compare seconds k−3 and k+3 at any k=10..30, pressure legs
k−5 to k to k+5. Count once per tile, also report flags within 2 s of
a qualifying centre. A stable base requires all one-second tag triads
within 8° of the first, with no sharp turn. This deliberately easy subset
is not proof of attachment. Report coverage and all other eligible tiles.

Compute SO(3) angle from the trace. At every integer boundary k=10..30
compare frames made from the two mean seconds just before and two just
after (jump baseline J). For persistence also form frames from four
blocks [k−9,k−5), [k−5,k−1), [k+1,k+5), [k+5,k+9).
Require the two blocks on each side to agree within 6°. Score the minimum
of J and the four across-side angles, zero if unstable. Invalid blocks
cannot fire. Flag if *any* score reaches threshold. Use 15° primary,
5, 10, 20, 25 and 30° sensitivity. No optimized cutoffs. Purely offline,
up to 9 s of lookahead. At least one crossing within ±2 s of the true
boundary counts as recovery. Report any flag on untouched controls per tile.

For each stable tile i (zero-based start time divided by 40) place a step
at second k = 12 + ((7i + day of year) mod 17). Rotate about each tag
coordinate axis by 5, 10, 20, 30 and 45°, sign alternating by i. Stress
a 20° four-second ramp (1/8, 3/8, 5/8, 7/8 in seconds k−2..k+1).
Rotations constant inside each second commute with binning. Check norms,
dot products, inverse restoration, unchanged trajectory and map response.
Compare untouched copies, all sharp controls and pressure-supported subset.
A further stress test applies the same 20° steps to the sharp tiles, never
counting them towards stable sensitivity. Do not pool angle copies as encounters.

## Failure and verification

Primary working target per panel at 15° is ≥90% recovery of 20° abrupt
steps among stable copies, ≤10% flag rate on sharp tiles and ≥50% reduction
in this rate versus J, with ≥4 contributing dates for each and ≥1 baseline
flag. Check mean of date rates (files pooled within date), raw fractions,
each file, leave-one-date-out ranges, and paired date bootstrap intervals
(10,000 draws, seed 8262). If insufficient, inconclusive. Report reversals
even if sparse. No gate on this subset. Unknown physical labels remain a
hard limit even on success. Retain misses and counterexamples. Separately
recompute key counts from inputs. Reproduction will use
`python3 -I experiments/frame-qc/audit.py INPUT_DIR OUTPUT_DIR early`
then the same command with `later`. A decisive next check needs new
deployments with independent timed attachment and movement observations.
