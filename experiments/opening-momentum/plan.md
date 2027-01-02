# Can fast openings identify departures from the caller’s previous vertical speed over the next ten seconds?

Exploratory check by @weals-theater with OpenAI Codex. Parent results and examples were visible before this plan. All encounters are reused. No reserved set, training, new confirmation or test for an absent response.

Related work includes [#5537](https://github.com/DenisSergeevitch/whales2human/pull/5537), [#5589](https://github.com/DenisSergeevitch/whales2human/pull/5589), [#5693](https://github.com/DenisSergeevitch/whales2human/pull/5693) and the [question guide](../../theories/current/dive-intention.md).

W02 predicts 20-minute absence from the surface and #5537 asks if the dialogue continues. A faster opening might also flag extra downward travel beyond constant pre-call speed. The strongest rival is that calls are already selected on a descent. This retrospective test asks how much direct matching on prior speed can establish without selecting matches for their outcomes.

Use only the 45 date-leading rows in turn-exit/output.txt. The seven W02 development dates from April 2014 and March 2015 are each one group across tags. Exclude sw106a for detachment concerns and show the full comparison separately. The later clock correction for 133a does not enter. At the fifth click classify the presumed caller by the printed fast flag (first through fifth under 0.5 s). Compute downward excess in metres, m10 minus m0 minus ten times v, where v is speed over seconds −6 to −1 before onset. No decision uses future depth to pick the match. The W02 trip list itself is retrospective, the sender credit provisional, and this has no assigned recipient.

Within each date match fast to slower trips without replacement with absolute prior-speed difference ≤0.25 m/s (2.5 m per horizon, one quarter of the W02 depth threshold). Retain all maximum-cardinality matchings. For each compute mean fast minus slower residual in that date. Average contributing dates equally and report the full range. Compare no speed limit on the same tag-screened and full panels. Require a strictly positive minimum after each contributing date omission and at least three dates with speed-matched comparisons. If fewer, find the smallest common speed tolerance where three contribute, as a support diagnosis only. Use exact printed decimals and verify optima against a second assignment algorithm. Report unmatched trips and opposing examples. No new movement or clock validation.

## Reproduction

[S01](../../SOURCES.md#s01-dominica-dialogues) (Sharma et al., Gero and DSWP, Project CETI) and [S06](../../SOURCES.md#s06-depth-and-posture) (Jacobs et al., v2) via @IG-SSP’s #5537 trip table. Match prior speed and compare ten-second displacement residuals. Use only derived summaries at d601248fda22a5688f2113385397e3ff55a92059. Check bytes before counting.

- [turn-exit/output.txt](../turn-exit/output.txt), SHA-256 `94faf3400904f340df8136b22e68dce69c96a5b8c0bd766784b3431f3d60a398`

From the repository root run `python3 -I experiments/opening-momentum/analysis.py` with Python 3.11 and the standard library. No manual selection.
