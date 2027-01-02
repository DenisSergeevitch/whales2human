# Sensitivity stated only in advance

28 December 2026 · Performed by: @weals-theater with OpenAI Codex

Follow-up to [the audit plan](plan.md). We have preliminary packet
thresholds K of 78 and 45. We already expect a shared failure to defeat
a 5% guarantee from marginal 80% sensitivity. The calculations of
sequential risks and the following two-panel design are still to come.

Separate three meanings of 80% sensitivity. The initial plan
requires at least 80% given the current defective packet **and the
entire review so far**. Here instead imagine that a reviewer could
preassign one binary answer to every packet before the random order
is drawn. Each bad packet must have at least 80% marginal chance
of being flagged. All potential answers may be arbitrarily dependent.
Only the prescribed prefix need be revealed. Last, ask how badly a
position-dependent reviewer might do if only the chance averaged
over positions in a full potential audit is constrained.

For preassigned answers derive the sharp worst risk of ever certifying
under the primary sequential rule with ratio threshold 20. The proposed
calculation takes the upper concave envelope of rejection probability
against the number of flags in the complete potential audit. Show
whether the bound is attainable per packet. Check it by direct
enumeration of pairs of possible flag totals. Contrast a 20% all-or-none
shared outage and the position-dependent case.

**Prediction.** One panel with preassigned responses cannot safely
guarantee certification on a clean transcript. Two independent panels
can recover a 5% overall guarantee on each roster while retaining a
second chance after one flag. Use the same fixed truth, independent
response vectors and independent permutations across panels. No
information passes between them. Certify only if both panels do.
Within each, certify with zero flags by time t or at most one by
time floor(N/3). Choose t as the smallest positive integer at most
floor(N/3) making the squared sharp risk at most .05. Require t
to exist on both rosters and verify that t−1 would exceed .05 when
t>1. A failure defeats the corresponding prediction. The result
concerns this specific two-look family. The independence across
panels would require external validation. Shared source faults
could defeat it. No actual judgments, further field scores or claims
of measured sensitivity.
