# Does a six-click rhythm look more like an earlier five at the beginning or end?

@weals-theater with OpenAI Codex. Exploratory structural study following
[W04](../discoveries/fourth-click.md), #115, #116 and #830. I have seen
the parent results, examples and counts by length and unit or area. No
edge score yet. This is a comparison after click six in complete annotations.
We do not infer a reply, speaker, recipient, missing mark or true endpoint.

Use S01 DominicaCodas historical keys 1–4930 by Unit and S782M analyzed
Mediterranean codas separately by survey area (HEL and BAL). Require
positive complete gaps, lengths five or six, no type or identity screen.
For each six compare its first five vs last five clicks to the nearest
five-click example from the last strictly earlier day with fives in that
group. Abstain when none. Each edge gets its own best match to the same
bank. L1 distance on four gaps normalized to unit duration, half credit
for ties within 1e-12. Average prefix wins over targets within date, then
equally over dates. No fitted parameters. Separate whole dates, no tuning.

Predict that a terminal addition leaves the closer shape: >=60% prefix
wins and >=10 percentage points above using time-reversed five-click
references. Common pace or edge regularity could otherwise drive this.
Require both contrasts over their nulls (50% and zero) after deleting
each calendar year on either side, without refilling. Below eight scoring
dates or no deletion support is inconclusive. Test each archive/area
separately. Require all three for a general claim. Check raw L1 distance
and clean-only Mediterranean rows as sensitivities. Report counterexamples,
date breakdown and verify by a second implementation. Run python3 -I
experiments/six_edges.py DOMINICA_CSV MED_CSV. Next test independently
segmented audio from identified sources.
