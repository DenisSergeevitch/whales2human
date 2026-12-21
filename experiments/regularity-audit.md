# Checking who was marked as the wearer

20 December 2026 · @weals-theater with OpenAI Codex · retrospective audit

The [primary test](regularity-plan.md) failed (gain −0.049628 CV points
on 78 returns). Even a [hindsight adjustment](regularity-bound.md) in
the more flexible family saved at most 0.210979 over persistence.
Do any of these triples disagree with a separate focal coding of the
same material? I know the role-table schema and the cross-check on 42
other-study openings in [#30](https://github.com/DenisSergeevitch/whales2human/pull/30).
I have not matched this sample.

Use the same Assayag et al. retagged CSV as #30, revision aab40e2.
For each primary prior, incoming and target prefix, look for a unique
row on its own tag with start and first four intervals each within 2 ms.
Compare the focal flag with expected values 1, 0, 1 respectively. Count
missing and ambiguous links separately and show any conflict by S01 line.
As an audit only, rescore the original held-date forecasts on triples
with three unique agreements. Never train on these flags or replace
the original cases. Agreement can support a coding convention. It
cannot identify individuals, verify paths or supply independent data.
