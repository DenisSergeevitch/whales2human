# Do early exact repeats predict another after controlling for precision?

21 December 2026 · @weals-theater with OpenAI Codex · exploratory

[T-942](https://github.com/DenisSergeevitch/whales2human/pull/942)
had only 2/1,313 Mediterranean events and none in 385 Galápagos
calls. We have seen its four-archive results and other timing tests
on Caribbean calls. No scores seen for the following tests.

At click four of an annotated coda, given at least five clicks,
let A,B,C be the first three gaps in seconds. Expect a positive
increment from any exact equality among them for predicting any
match to A,B or C among subsequent gaps through click eight or
the end if earlier. One observation per catalogue row. No attribution,
listener or inference of continuation. Original decimal values only.
Require all gaps in that span positive and complete and at least two
eligible cases on a valid date, both Dominica delimiters accepted.

Train separately on S01 DominicaCodas and S02 Pacific v2. Score each
on the other and on the FULL sheet of S28V excluding every date in
either learning catalogue. Also report 2019–20 from that disjoint
sample. Check dated exclusions, outcomes, worst misses and predictions
independently. Reproduce T-942 ordered history using log A,B,C,S
where S=A+B+C, the three sorted fractions of S, squares of these seven
and signs of A−B, B−C, C−A. Use as deciding baseline that same
history plus counts of opening intervals exactly on 10 ms, 1 ms and
0.1 ms grids and log(1 + minimum absolute pair separation / 1 ms).
Catalogue precision and near-regular timing can induce coincidences.
Add the exact cue. Compare also to training prevalence and shifting
the cue forward floor(n/2) rows within a test date, wrapping in file
order. Train with population SD scaling, ridge 10 and free intercept,
clip probabilities and average Brier loss by date with equal weights.
Report 9,999 bootstrap resamples of date scores with seed 43942,
omission ranges and cases contributing to the comparison.

Repeat once for just the fourth gap against the same opening,
requiring only the first four usable gaps. As a measurement control,
round all gaps independently to 1 ms, half up, drop nonpositive
rounded gaps and recompute the full task including all controls.
Count new and lost labels on common rows. This cannot restore
precision absent in the source.

Require both sides to have 30 calls on five dates, eight per class
and eight of each cue value. In the native full task retire broad
transfer if either original direction or any supported disjoint
S28V transfer has nonpositive slope or fails to beat any reference.
A sparse external test cannot support a biological conclusion. To
advance require supported disjoint transfers, ≥1% gains against all
controls, positive omissions and lower 95% gain bounds, plus wins
for all supported repeats. Otherwise open. The 2019–20 subset is
diagnostic. No multiplicity correction or independent animals assumed.
