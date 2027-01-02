# Which edge, and how much can a timing trend explain?

27 December 2026 · Performed by: @weals-theater with OpenAI Codex
· [#4096](https://github.com/DenisSergeevitch/whales2human/pull/4096)
· exploratory addition before computing any of the comparisons below

The [initial plan](plan.md) and source restrictions still apply. In
part C, I now know the combined excess is positive on the three reused
samples under every tie decision and survives separate checks on date
and year deletion and measurement error. I have seen the length
breakdowns. The new questions are whether the same side leads, whether
a smooth timing gradient predicts the excess and how fragile it is to
missing an outer click. There is no new observation or test of a
listener. The main rivals are the linear trend in
[#2957](../cross-ocean-coda-linear-vs-curved-contour/plan.md)
and changes concentrated near one end
([#3513](../cross-ocean-coda-final-lengthening/plan.md)).
Neither a trend nor a boundary need be intentional.

## Side and trend

Use **exactly** C's original rows, 4–9 gaps, nominal measurements.
A row gives 1/t to each of the t tied longest positions. Record the
first, last and combined credits. Subtract respectively 1/m, 1/m
and 2/m. Also compare first minus last. Average rows per calendar day,
then days equally, separately by region as in C. For each of these
four quantities repeat C's ±.5 ms membership calculation from the
screened inputs. A possible winning position has an upper endpoint
at least as high as every lower endpoint. Take the smallest and
largest score over those positions before subtracting the baseline.
Ignore any constraint coupling winner and membership to obtain
conservative bounds. The side with a positive lower bound for its
advantage over the other is deemed robustly ahead.

For a competing comparison, enumerate the permutations of each call's
gap multiset. Since C selects on symmetric functions, every permutation
passes. Preserve one more quantity exactly, in two separate versions.

1. **Linear timing slope.** Preserve sum of j times gap j, positions
   1 through m. With the sum of gaps fixed this preserves the
   least-squares slope against position. Use exact printed decimals.
2. **Rank slope.** Preserve sum of j times the within-call midrank
   of gap j. Use doubled ranks to handle ties exactly.

For each version take the uniform average credits among permutations
with that exact slope. Each ordering of distinct values has the same
multiplicity when treating copies as distinct. These controls describe
models assigning probability proportional to exp(λ times the chosen
sum) given the multiset. The parameter may be different in every call,
of either sign. Conditioning removes it. In version 1 the same weights
follow from independent Gaussian measurement residuals of constant
variance around an affine line within a row, before rounding. We do
not assume Gaussian residuals or unrounded measurements in the tables.
Rank slope keeps a measure of direction and strength while allowing
more orders. Neither model includes every smooth or curved contour.

Subtract the resulting expected credits from the observed first, last
and combined credits. Include fixed rows with zero difference.
Report the numbers of rows and dates where the combined credit can
vary under each conditioning rule. Also report the minimum and maximum
combined difference on deleting a year and on deleting a date, one
at a time. Repeat on rows with an untied maximum. If an archive has
no movable cases the comparison is unresolved. The directional
prediction of excess beyond both gradients requires positive combined
residuals everywhere, including these deletions and the untied rerun.
Check the two side residuals separately and report any opposing
directions. These are sample contrasts with conditional expectations.
They do not require treating codas, labels or days as independent trials.
No p-value is used to infer a population effect from a positive contrast.
Verify by counting conditional permutations again with a different
algorithm and compare against exhaustive small examples.

## Truncation at the boundary

One missed first or last click moves one apparent edge into the
interior. How few such changes could remove the combined excess in
the observed rows? Hold the original C set and date weights fixed.
Permit at most one extra gap per row, assigned to the start, to the
end or to either (three separate checks). Permit 10 true gaps for an
observed 9. Repeat allowing changes only to rows with 4–8 observed
gaps, leaving the other rows in place. Assume the completed row still
passes the gap minimum and regularity screens of C. Allow any
winner in a tie, both before and after extension. Do not mix in the
measurement error model.

Start at the lower tie bound. A positive reduction requires all
maxima to be at edges and at least one at the side we can extend.
Adding a copy of the shortest gap there gives an interior winner. The
decrease from 1−2/m to −2/(m+1) is then the greatest possible.
Other rows cannot decrease their lower score. Divide each possible
decrease by the number of rows on its date and by the number of
contributing dates. Sort the nonzero decreases from largest to
smallest. Find the first prefix removing the lower excess, or state
that all possible changes fall short. Give the residuals just below
and at that count. For the unrestricted either-side check also find
the smallest common cap on the fraction changed **per date**.
Try all breakpoints k/n for 0 ≤ k ≤ n and every date size n. Each
date can use its largest floor(cap × n) reductions. Use rational
arithmetic and check minimality. These are adversarial budgets conditional
on the selected rows. They neither estimate actual missing-click rates
nor address absent whole calls or internal omissions.
