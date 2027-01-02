# Could a favourable outcome on every missing row reach the 5% target?

**Post-score diagnostic, 25 December 2026 UTC.** After the [first run](scores.txt), 2,120 of 5,259 issues lack a measurable next pace. The [planned bounds](plan.md#challenges-and-decision) allow the sign of all three differences to reverse. They concern the *difference* in loss. Can the *relative* gain reach 5%? This check was chosen after seeing those signs. Preserve the original test and do not refit.

For each of H1, H2 and H3 separately use all issued rows, averaging within UTC date, then across dates within site, then equally over the two sites. Keep the baseline prediction p and augmented prediction q fixed, including on the 19 dates with no scored outcomes. Give each missing row a hypothetical absolute log change y anywhere from zero to max(b₁ − log 0.35, log 2 − b₁), as in the original plan. Relax all constraints between rows. The most favourable completions can differ across cues.

For fractional gain g maximize the weighted average of

    (1−g)(y−p)² − (y−q)².

Keep each observed y. On each missing row take the better endpoint, or, when g > 0, also try the vertex p + (q−p)/g clipped to the interval. This quadratic is concave for positive g. Total baseline loss is strictly positive on the observed rows. A nonnegative maximum means at least one completion reaches g in this relaxed problem. Evaluate at 0.05. Also find the largest possible gain to six decimal percentage points by 60 bisections from 0 to 1, doubling a negative lower bound from −1 if even zero is infeasible. Check by evaluating the actual ratio at the maximizing completion.

A maximum below 5% would rule out rescuing the pooled point gain by filling in these labels alone. A larger upper bound would leave it open. This says nothing about alternative forecasts, changing the fits, new recordings, missing animals with no clicks, or the existence of a response to sound. No revision to the three primary verdicts.
