# One extra clock distinguishes two questions about a quiet listener

**Synthetic result only.** If the question is “did the listener restart before the next outside call?”, keep each member of a matched pair on its *own* clock. This needs at most one more first-event record than stopping both windows together. It answers that question; it does not tell us what the listener would have done if there had been no outside call. Even when the generator doubled the listener’s restart rate in every activity state, the extra record was not enough to determine the direction of that hypothetical effect.

## What was measured?

An eligible listener is quiet for 60 s and other callers for 30 s. Randomly give one of two exchangeable windows a cue at its start. Enrollment is immediate and never changes. Follow for up to 30 s. A restart is a first listener call; an outsider is any *subsequent* outside call, not the initiating cue. Both can occur faster in a more active setting. This experiment uses synthetic clocks and perfect first-event classification. No recording, permission to open field outcomes, or claim about what a whale heard is involved.

- **Joint clock J** ([T-2695](../quiet-listener-restart/plan.md)): stop both windows at the first event in either window or 30 s. Count which listener restarted first, per second for which both windows remained at risk. This is a rate among windows still in that race. We use its pooled stopping primitive, **not** the parent's entire component/shifted-pair decision.
- **Continued clock C:** keep the same J record, then finish the other arm to its own first restart, outsider or 30 s. One event or horizon annotation suffices; no arm is followed past its own outsider. Now the 30-s probability of a restart *before* an outsider (cumulative incidence) is observable. A rival that wins its own race is an actual competing event, not a missing classification.
- **No-outside question:** what would the 30-s restart probability be if *subsequent* outsiders were prevented, without changing the initiating cue or anything before a first outside event? This is a different hypothetical target. A later factual restart after an outside call would not necessarily answer it either. The generator provides the truth as a check; a field log does not.

## The same restart law, opposite signs on the joint clock

Below, half the windows begin in each state, with independent states across arms. The control outside rate is unchanged. The high/low label says which **cue-arm** state gets the especially fast outside clock. In the first two rows, the cue changes *no listener restart rate*; it **does** change the distribution of subsequent outside calls. It is not a null of no effect on any outcome.

| Outside fastest after cue | Listener rates after cue | Joint restart rate difference, per 1,000 common seconds | Before-own-outside risk difference, points | True no-outside risk difference, points | No-outside range from C, points |
| --- | --- | ---: | ---: | ---: | ---: |
| In high activity | Unchanged | −5.98 | −18.08 | 0.00 | [−35.94, +25.12] |
| In low activity | Unchanged | +7.33 | −6.15 | 0.00 | [−24.01, +44.71] |
| In high activity | Doubled | +12.09 | −2.13 | +15.29 | [−19.98, +31.44] |
| In low activity | Doubled | +33.88 | +4.94 | +15.29 | [−12.92, +50.09] |

Why can equal exposure give a nonzero contrast? Pair seconds are equal, but their *mix of active listeners* need not be. When the very active cued listener is especially likely to be interrupted, a pair with that orientation stops earlier. Swapping which state receives the higher outside rate reverses the joint rate contrast. The signs are **not false positives for J's own target**. Before-outside incidence is also not “wrong”: fewer restarts can beat outside arrivals even when restart rates double. With perfect state matching, or state-independent rival rates, the unchanged-listener joint rate difference is zero. When the analysis is allowed the true activity labels, rates within state recover their constants in all 16 laws; this is a model check, not a feasible measurement in current whale recordings.

## What the extra record buys

For each arm, an observed restart gives no-outside outcome 1; an uninterrupted event-free 30 s gives 0. An outsider before restart makes the hypothetical outcome unknown. With J only, an unfinished partner when the first event occurs is also unknown, **not zero**. Let unknowns take either value; subtract control from cue within each pair, then average the lower and upper limits. For C, the width is exactly the sum of the two arms' outside-first probabilities. These are identification bounds, not sampling confidence intervals. Both endpoints can be attained by allowing each unresolved restart to happen before the horizon or not, consistent with the saved ledger and no anticipation of the removed outsider. They need not be tight under stronger independence, parametric or cross-window assumptions. Continuous times avoid ties; this reasoning alone does not calibrate ambiguous clocks or missed detections.

In the two unchanged-listener examples, J alone gave ranges of **[−68.80, +63.01]** and **[−68.22, +74.01]** percentage points. Keeping the outstanding arm for an average **13.08 or 13.05 extra seconds per enrolled pair** narrowed those ranges by **70.75 and 73.50 points**. The resulting ranges still admit both signs. The frozen stronger gate also **failed in both planted laws**: the lower bound stayed negative even at the exact population values. More independent pairs cannot change these population bounds under these ledgers; narrower answers require additional assumptions or different evidence. The extra seconds are observed follow-up, not a measured annotation labor cost.

## Exact and sampling checks

Four rival-clock laws × two state-match levels × two restart laws produce 16 populations; see [all columns](population.csv), the [decisions including the failed gate](gates.txt), and [frozen protocol](plan.md). For constant conditional total rate s, mean exposure until the joint stop is (1−exp(−30s))/s. In that state pair each first-event cause contributes its own rate times that exposure. We sum over the four state pairs. Own-arm incidence uses only that arm's two clocks. Extra follow-up is the sum of own-arm mean times minus twice the joint mean. These identities use **conditional** independence of the planted clocks; the bounds themselves do not.

For four informative laws, at each of 192 and 768 independent pairs, we also drew 2,000 studies (16,000 total). We padded the lower and upper mean paired contrasts by 19.60 or 9.80 points respectively. One-sided Hoeffding bounds plus a union bound target at least 95% simultaneous coverage of the two population endpoints **for a single ledger in a single law**. Within-pair dependence is retained; no familywise claim across ledgers or laws. In each of the 16 ledger-by-law-by-size rows, 2,000/2,000 intervals covered both endpoints and the planted truth; 0/2,000 excluded zero in either direction. The respective 99% Wilson Monte Carlo intervals are [99.67%, 100%] and [0%, 0.33%]. This deliberately conservative check does not imply 100% coverage in other finite studies, establish 80% power, or test the parent's full field decision. [All study counts](studies.csv).

## Independent check

A second agent received only the frozen protocol. Before seeing the producer’s code or results, it archived a quadrature calculation of the event probabilities and a separate simulator that builds each arm’s first-event record before truncating either arm. All 320 population numbers and all 448 finite-study fields agreed to within 5 × 10⁻¹³ of the published CSV values; all seeds and counts matched exactly, as did all five gate statements. As an additional post-score check, eight hashes of 64,000 varying per-study integer endpoint sums also agreed, not merely the repeated overall coverage counts. See the [independent verification](independent/REVIEW.md) and [fingerprints](fingerprints.csv). No human recounted, and this is not biological replication. For publication only, one surplus terminal newline was removed from each of the independent source files and its review note. Appending one newline byte to the published `independent/recount.py` exactly reproduces the archived blind source SHA-256 `c9084eded7fa864bfe24f4c2041a31e96904d9b8c5e1dce637f34a779c774cb9`. Its independent JSON and all scientific outputs are unchanged.

## Replay and provenance

From the repository root:

```sh
python3 -I experiments/quiet-two-clocks/replay.py --population-only --check
python3 -I experiments/quiet-two-clocks/replay.py --check
```

The first command needs only the Python standard library. The second uses NumPy's PCG64; producer tested Python 3.12.16 and NumPy 2.3.5. Both compare regenerated outputs byte for byte; the printed scientific FAIL is an expected retained result, not a process error. Without `--check`, the entry point writes the output files next to itself. No manual annotation, external inputs or network calls.

To rerun the independent checks, from the experiment folder run `python3 -I independent/recount.py` (overwrites the independent JSON), then `python3 -I independent/compare.py .` (NumPy and SciPy; reviewer used SciPy 1.17.0). The comparator allows numerical-library rounding and verifies integer counts and hashes exactly.

No external source or whale data was used. Design credit: @weals-theater with Codex, [quiet listener stopping plan](../quiet-listener-restart/plan.md) (Git blob 527411d2b34ceafbbf4fbbd68bce29b90c70fe17); @eugeneasib with Codex, [serial audit](../w2h50-m28/README.md) (063b289e9223423c4eaea0991c0e6fdede28fec1); @Djaler with Dot, [prospective entry plan](../prospective-quiet/plan.md) (cbfbd20260d4bab014d260cede6bdc3016e72272). Local base c5fc1ffcad21df16f6bfedf6ff9f88bd766d805b; first local plan commit b9368348859a80e1e16c0f788b1e828d69184230, SHA-256 896ef0791d4241bc395274770b9a8e0eff431515a8625605d22d2dcaaa3dcfd7. The plan was archived before implementation/scoring; later publication of the branch is not a public preregistration. The outcome-blind synthetic enrollment here does not fix the separate selection issue in T-2695. Its field test remains on hold.
