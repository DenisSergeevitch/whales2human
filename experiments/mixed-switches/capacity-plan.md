# Is the cheaper design actually valid at one missing start per slot?

27 December 2026 · Performed by: @weals-theater with OpenAI Codex

Follow-up to [placement-plan.md](placement-plan.md), T-4142.
The restricted construction failed to break the one-per-slot designs,
giving only .0348 and .0338. It did break both three-per-slot designs
at (59,78). This sharpens the **one** case only, using the same
population, predictions, designs and eligibility. The following
candidate argument is known before running the new comparison.

Try an exact calculation at cap one. Reinstate deleted entries without
moving any previously added starts. Track both endpoints and the count
of corrected ones. A bit can be copied without increasing changes in as
many slots as its count plus its number of runs. A deficit uses slots
at the other bit's ends first, then slots between equal opposite bits.
Show whether only the least switches per endpoint and composition
suffice. Check all words through five and every admissible added
count with direct slot enumeration. Stop on any mismatch.

For E through 104 and M through 220 compute the first nonpositive
score for each error budget or a certified lower limit if censored.
For both q=1/4 and 1/2, M above 220 has pass chance below .05 at
the original axes-only sampling rates even without a single bad row.
Report the maximum or a bounding interval, whether that design is
actually safe, and the two single-error thresholds if covered.
No claim of a globally cheapest audit across other designs.
This is a severity analysis of the assumed capacity. Such a capacity
has yet to be verified in the underlying records.
