# Does holding out a whole file still change the type mix at fixed click counts?

21 December 2026 · @weals-theater with OpenAI Codex · exploratory methods check

The [previous screen](https://github.com/weals-theater/whales2human/tree/ff9670debe3c948ea4f1abb9b37c82a9af52d2dd/experiments/interval-atlas/med)
gave mean total variation (TV) 0.560472 for 254 whole-file splits of
Mediterranean repertoires versus 0.344828 for 199 random splits of
each size. Fourteen of 15 years favored greater file separation.
This was one of many screens. We have seen those results, coverage
and class counts. Files might simply contain calls of different
lengths. The conditional comparison below has not been scored.

Use the [Hersh et al. S782M table](https://osf.io/download/hvj6k/),
SHA-256 `67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71`.
Keep positive intervals only. Within area, date and repertoire
(grpvar), hold out each recording file with at least three valid codas
and at least five valid codas left. Compare the shares of each
catalogue type in the held and remaining calls. TV is half the sum
of absolute differences across types. The target is the catalogue
labels in a file before using its type labels, conditioning on the
full pool and the count of calls of each length in that file.
This is a retrospective check on exchangeability, with no identified
caller or recipient, no prediction of behaviour and no assumed time
order. A file need not correspond to an encounter or a whale.

For each click count randomly allocate exactly the observed number
of held calls from the pool of that length. Compute expected TV
exactly from the hypergeometric marginal count of each type. Check
that a type occurs at only one length. Require at least one length
with at least two types and representation on both sides of the split
for a comparison. Report excluded splits too. Average by file within
area and date, then equally across those visits within year and
equally across years. Compute the initial unconditional reference
exactly as well. Check the main score independently.

Expect TV to remain higher for whole files. Require at least 20
informative splits and five years. Retire for a nonpositive mean
difference with that support. Advance a descriptive warning only
for a difference of at least 0.05, positive means in both areas,
positive differences when any year is dropped and a positive lower
2.5th percentile in 9,999 year bootstrap draws. Also show a nested
bootstrap resampling years then recording dates within year.
As a stricter sensitivity repeat the comparison entirely within
equal published coordinate pairs by adding position to the grouping
keys and applying the same eligibility rules. Report changes of
direction and support. Otherwise leave open. Shared animals, recording
conditions, segmentation and label fitting on the same archive can
all create file effects. Independent sessions would be needed to
generalize beyond these records.
