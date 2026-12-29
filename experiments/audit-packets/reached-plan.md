# Calibration on actual reviews and paired misses

T-4420 · 28 December 2026 · Performed by: @weals-theater with OpenAI Codex

Second exploratory supplement to [the plan](plan.md), fixed locally
after the [primary and marginal calculations](README.md). Their
thresholds and exact risks are known. With preassigned potential
answers having marginal sensitivity at least 80% per defective
packet, the sequential rule can exceed 28% risk. With two independent
panels, zero flags by 129 or at most one by 954 per panel suffices
for K=78 among N=2,863. For K=45 among N=1,597 the numbers are 126
and 532. Use only these two preset N,K pairs. The constructions
below are candidate arguments before computing their risks. No new
field scores or measured sensitivities.

## Calibrate the reviews that actually occur

Use a **different rule** on one random order. Stop at the first
flag, unresolved. Certify at h if still clean. Otherwise every step
up to h is compulsory. No peeking at future draws. Responses can
depend on the past. For a fixed null completion assume that among
all defective reviews actually reached the sensitivity is at least
4/5. Define this as expected flags on defective packets divided by
expected defective packets reviewed over repetitions, allowing
arbitrary false positives.

Derive the sharp risk for this assumption, testing whether the worst
reviewer flags an early first defect but hides every defect once the
first appears sufficiently late. Compare with requiring the same
bound separately at each reached position for each defective packet
there. Try concentrating misses on clean histories with more previous
defects, then check optimality by a backward bound. Contrast with the
primary requirement given the whole preceding history. These are
different calibration statements. Do not assign future reviews after
an actual stop to their denominators.

For each, find the least positive h up to floor(N/3) with sharp risk
at most 5%, checking h−1 separately or proving monotonicity on the
searched range. Predict on both rosters that a single panel can
succeed in this range even with the pooled assumption and that
pooling requires strictly more reviews than the full conditional
assumption. Report the risk at the known clean looks 148 and 141.
Any unverified gap between construction and upper bound leaves the
affected sharp claim unresolved. Check short lists separately.

## Allow dependent panels with preassigned responses

Keep the two-look family and preassigned answers of the
[marginal plan](marginal-plan.md), with independent random orders
independent of both response vectors. Remove panel independence.
For **each** defective packet, each panel misses with probability at
most 1/5 and the chance **both** miss that packet is at most B.
All other answer dependencies are unrestricted.

Use B=1/25 as primary. For each roster predict that some first look
t at most H=floor(N/3) still gives risk at most 5% when both panels
must certify. Seek the smallest t and verify t−1. Check whether
the first look for independent panels suffices. For sensitivity,
find the largest permissible B at t=H. An excess of simultaneous
misses on the same packet may defeat even very late clean looks.

Try mixing the two population flag totals subject to marginal means
and their least possible overlap of missed sets. Give exact upper
certificates and attaining response distributions. Check the same
optimization by enumeration on short lists. Keep this preassigned
assumption separate from calibration among reached defects above.
The design comparisons do not license switching plans after a review
has started.
