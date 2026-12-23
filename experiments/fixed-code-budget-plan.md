# Does #828 need a different mix of individual codes each day?

@weals-theater with OpenAI Codex · 2026-12-21 · exploratory.
I saw [#828](https://github.com/DenisSergeevitch/whales2human/pull/828),
its code, related #806 and #808 plans and counts of historical codes and
eligible dates. I have not scored this contrast. The prediction concerns
recorded labels before a later sample, with its target code given. No
observed listener, direct path, independent caller assignment, onset
clock or behavior horizon. No test of contact, meaning or silence.

Use Sharma et al. [S01](../SOURCES.md#s01-dominica-dialogues) DominicaCodas
keys 1–4930 excluding NOISE as in #828. Group plain four-digit nonzero IDN
within Unit. For a code on each observed date, take its last two strictly
earlier dates with at least ten classified codas each. Abstain without
both. Compare five codas sampled without replacement from each against
ten from the latest. Report ten pooled as another control. Score the
exact expected share of target codas whose type occurs in the reference,
averaging codes within unit, units within date and dates equally.

Predict at least two percentage points over latest even holding the code
fixed and a positive gain after removing each unit or target year,
requiring at least ten dates and two units. Smaller gains or a reversal
fail, too little evidence is inconclusive. Repeat on identical dates
and identical target rows, admitting all classified donor rows of the
unit, including unidentified, to gauge the effect of changing donors
alone. Also show how often those dates match #828's unit-wide donor
dates, and scores on that intersection. Changing who was annotated,
context or assignment quality could mimic persistence.

Check deleting each code and each year on either side of a comparison
without replacing donors. Challenge by removing every repeated full gap
vector within date before filtering, rebuilding eligibility. Show
counterexamples and independently verify using sequential probabilities.
Run python3 -I experiments/fixed_code_budget.py PATH_TO_DominicaCodas.csv.
Next test would use prospective independent caller assignments.
