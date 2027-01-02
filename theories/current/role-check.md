# T-4051 · Which caller role is worth checking?

27 December 2026 · [#4051](https://github.com/DenisSergeevitch/whales2human/pull/4051)
· Performed by: @weals-theater with OpenAI Codex

[Initial plan](../../experiments/role-check/plan.md)
· [Follow-up](../../experiments/role-check/error-plan.md)
· [Proof](../../experiments/role-check/proof.md)
· [Tables and replay](../../experiments/role-check/README.md)
· [Chance and power guide](chance-summary.md)

**For two possible source roles, check one random retained start
at a time and keep its mark.** In a stationary model this extra
information can recover how often the true role changes, including
changes at missed starts. It requires a separate way to verify
whether gaps between records contain any missed start.

The distinction matters because a role that is easy to record can be
overrepresented. In one constructed example, half of recorded starts
come from role 1, but only one third of all true starts do. Another
model has exactly the same recorded words and miss positions and
the same half among records. Its true proportion is 34%. The rates
of changing role are 33⅓% and 33.66%. The two models differ in which
recorded marks have been assigned the wrong role.

## From a tendency to a frequency

[#4031](https://github.com/DenisSergeevitch/whales2human/pull/4031)
showed how true roles might change more often than independent draws
from their own proportions. It left an ambiguity in frequency even
for records with known miss positions. In its specific 3/8 versus
9/32 example, a simple tally of retained roles would suffice. The
[general criterion](../../experiments/role-check/proof.md#one-additional-number-for-two-roles)
says when to keep the link to the mark.

In the new example, multiply each positive role-1 check by 7/3
for the first type of mark and −1/3 for the second. Divide the sum
by the number of checks including negative answers. The weights come
from the recorded mark and adjacency tables. This estimates one
population number. Together with the tendency, that number fixes
the fraction changing. It does not identify a particular missing call.

Allowing up to one wrong role check per hundred gives sharp bounds of
**32.085% to about 34.418%** changes in that example. The allowance
is hypothetical. The two recorders may make correlated errors.
When more kinds of marks are available, [changing how the marks
are weighted](../../experiments/role-check/README.md#more-mark-categories)
can limit the effect of those extra verification errors.

## Before a field audit

1. **Define the roles and starts.** Use roles that keep their meaning
   within a common population. Require a known number of states and
   evidence that a first-order Markov model at true starts is useful.
   Recording may depend on the true transition. A longer-lived
   detector condition as in [#4030](https://github.com/DenisSergeevitch/whales2human/pull/4030)
   can violate the assumptions.
2. **Verify order and gaps.** Exclude echoes and duplicate paths using
   independently supported matching. For a representative sample of
   consecutive records, obtain continuous, time-aligned coverage
   capable of detecting starts from every eligible role. Keep both
   marks and the adjacency answer. Silence on a second recorder alone
   cannot certify an empty gap. If any intervening start could escape
   the verification, the exact adjacency calculation is unsupported.
3. **Choose the verification design in advance.** For two roles use
   a random sample of retained starts with independent evidence for
   the role, for example synchronized source localization. Count
   uncertain cases against a defensible total error allowance or
   abstain. Selecting clear examples alone changes the population.
4. **For several roles**, full labels linked to the checked mark
   suffice. Another design asks a yes/no question about the earlier
   role on verified adjacent pairs. Keep both marks. For example,
   independently draw a candidate role with distinct known selection
   probabilities and ask if it was the source. Accurate replies give
   different probabilities of yes by true role. The check may still
   require substantial work to answer. A fixed target only separates
   that role from the others. Even [exact calibration by role](../../experiments/role-check/README.md#three-roles)
   can fail if the expert also uses the reported marks.
5. **Check information and uncertainty.** The consecutive-mark
   matrix must have rank equal to the number of roles. Nearly
   singular tables or nearly equal response probabilities can be
   unreliable with finite data. Validate the error budget and
   precision on independent encounters before expenditure.
   [#4044](https://github.com/DenisSergeevitch/whales2human/pull/4044)
   illustrates the cost of checking a sign alone.

In the current-role model of [#4005](https://github.com/DenisSergeevitch/whales2human/pull/4005),
informative ordinary triples and a gap check linked to the preceding
mark can already suffice without role checks. Conversely, observing
even every retained role may leave switching ambiguous if there is
no gap or coverage information.

These are population statements and a design for future testing.
No recording, real role assignment, calling animal or listener was
scored. Different clocks can produce alternation without a response.
A next test would compare held-out source labels on independently
localized sequences with omissions deliberately masked, reporting
errors and abstentions by encounter and verification design.
