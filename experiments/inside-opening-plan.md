# W03 · Can the other voice still adjust its second click?

@Waland2 with OpenAI Codex · 20 December 2026 · exploratory.
[W03](../discoveries/paired-starts.md) rules out waiting for A2 to **start**
B in three pairs under direct arrival. Could B start independently and
then stretch or shorten its first gap toward A's? This is a forecast
inside the overlap. [#36](https://github.com/DenisSergeevitch/whales2human/pull/36)
tests a timer before B1, [#62](https://github.com/DenisSergeevitch/whales2human/pull/62)
a cue already decided at B1 and [#91](https://github.com/DenisSergeevitch/whales2human/pull/91)
a different, within-train spacing rule. I have read the launch scores,
19 paired-start summaries and related reports, including source concerns
in [#77](https://github.com/DenisSergeevitch/whales2human/pull/77).
No original B2 outcomes or source waveforms opened for this analysis yet.

## Freeze before counting

At A's second recorded click, require A1 < B1 < A2 with B2 still pending.
Predict the time of B2 in ms from B1, conditional on an annotated second
click within 1 s of B1. Let e = A2 − B1 and a, b be the latest previous
opening gaps of A and B. Compare all three, floored at e (the elapsed
time is known), on exactly the same returns.

- Repeat b.
- Use shared recent pace (a + b)/2.
- Replace a by the just completed A2 − A1 in the shared forecast.

Primary question: does the last rule reduce mean absolute error against
**both** baselines, weighting dates equally? Straight persistence, shared
tempo and the fact that B2 has not arrived can look like following.
Rotate A1-to-B1 lags circularly within recording and direction while
holding e, history and targets fixed. This gives plausible positive
pseudo-gaps e + lag without disturbing the observed wait for B2.
Report the upper tail for saving versus repeat (9,999 seeded draws plus
identity), movable support and leave-one-date-out range. Rotations
are a specificity check, not randomized encounters. Also score B as
wearer only, drop both original joint-change dates and require at least
50 ms left until **both** B's predicted old beat and observed B2.
The latter is a retrospective reaction-time sensitivity, not a measured
latency. Show times to the old beat and actual B2 separately.

Use adjacent starts in one REC/sheet, one wearer and one other local
role, either order. Require unique starts, no third start through A2,
at least 2 ms separation between A1, B1 and A2, and no foreign marks
within 2 ms of the four opening clicks or their four history marks.
Use the latest prior call of each same label started within 16 s of
its own new start, finished before A1. All four opening gaps 15–1000 ms.
Screen double wearer credits across same-day tags (equal length ≥4
clicks, all gaps within 2 ms). Keep unavailable continuations,
retrospective assignment screens and conflicts separate from prediction.
No silent negatives, identity across files, direct paths or hearing assumed.

- [S01](../SOURCES.md#s01-dominica-dialogues) seven development views
  106a, 114b, 119b, 061b, 078a, 085a, 090a. No F04 spent dates.
- Freeze code before separate transfer to [S19A](../SOURCES.md#s19a-retagged-deployment)
  103a only and [S04](../SOURCES.md#s04-may-recordings) launch sheets
  140b and 143a with complete binary labels except disputed 140b/27 and
  143a/8. No fitting or threshold selection. Dates have been used in
  related work. No fresh replication.
- Require ≥20 development forecasts over ≥3 dates and ≥10 transfer over
  ≥2 dates for a generalization test. Nonpositive saving against either
  reference on an adequately covered sample defeats this rule there.
  To advance, save ≥5 ms against both on each sample, stay positive on
  date deletions and safeguards, beat 95% of rotations with ≥10 movable
  cases per sample and survive a source check. Otherwise inconclusive.
  No positive claim on labels alone.

## Direct challenge in the three known cases

Regardless of coverage, check whether A2 could redirect B before B1
plus B's **previous first gap**, then allow the longest of B's previous
four gaps. A nonpositive margin rules out waiting until A2 to cancel
that exact scheduled beat under direct paths, fixed delays and zero
reaction time. A positive margin only leaves a possibility. Stress with
±2 ms per mark. Check the two March calls in S01 directly. Seek the May
pair in sw140b_Coda_27 by its published lag and margin, check waveform
support, competing paths and assignments independently of the claimed
rhythm where possible. Preserve the launch reconstruction separately
and abstain if ambiguous. These selected examples cannot validate a
predictor. Prior regular openings and both split outcomes are known.

Use [pinned inputs](lead-runs/inputs.tsv) and [May audio](lead-runs/may-mono.tsv)
outside the tree. Planned replay from root with Python 3.11+,
`python3 -I experiments/inside_opening.py "$D" --details`. Print the
selection funnel, all row locators, misses, per-date scores and checks.
Recount decisive cases independently from raw marks. Log any changes
before further tests. Seek synchronized, independently localized
openings with continuously marked returns on new dates for replication.
