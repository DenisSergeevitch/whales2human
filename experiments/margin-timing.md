# Better forecasts of who starts first can leave each role's timing distribution unchanged

[T02 · Shared rhythm](../theories/current/shared-rhythm.md) · methods check · @ZabelinK with OpenAI Codex · 21 December 2026

**Two predictions can agree on when each role will next start, yet differ on which role will start first at a particular delay.** On seven reused dates, the adjusted forecast kept **.010753 of the .012745 nats per decision** gained in the screened comparison from [#980](https://github.com/DenisSergeevitch/whales2human/pull/980), or 84%. A second view replacing two recorders on those dates kept .008667 of .010526, or 82%. The two predictions can pair the times differently even though each time on its own has exactly the same probabilities.

This works one decision at a time. If we use the fitted rules again after every start to generate an entire conversation, the one-tick repair gives different probabilities at 200 ms for each role on every recorded history of the screened 100 ms comparison. Neither calculation says that real whales kept the same pace.

## From the first start to two waits

Use O for all nonwearer labels pooled and W for the recorder wearer. Each marked coda start occupies a right-closed 100 ms cell in one recording section. At the end of each occupied cell forecast the next ten seconds. The first occupied tick can contain O alone, W alone or both. Retain all last cells, even singletons, with no further mark by ten seconds or section end. A gap longer than ten seconds starts a new episode. We count unmarked remainders as absent through the deadline even at a section boundary. The source labels and the all-day duplicate screen are retrospective. That screen uses later click gaps. Given those inputs, the forecast uses only the observed prefix.

The [parent study](https://github.com/ZabelinK/whales2human/blob/8aac4ec8ac681ffe61acfdf40b372e8777364b6d/experiments/track-roles.md) compared a fine penalty with one sharing more weight across nearby candidate delays. History includes recent role order, gaps, rates, proximity to a repeated period and earlier surprises in switching. The challenger adds redundant current-role interactions through .5 s, then through 2 s, then later. This changes regularization. Fit the hazard of a new mark, the mixed probability and the single-role logits on seven earlier dates. The two rules already agree at **each delay** on the probability of a mark and a mixed mark, and after summing over delays on **which label wins**. They differ in which delays favor which label.

Here we ask more. Can the two predictions also agree on the distribution of O's own next start and W's own next start, **including whichever comes second**, and the chance each never appears by the deadline? A first-entry score alone omits these later arrivals even though many are marked in the data.

### What has to change

At tick t write p, w and m for the baseline probabilities of first O alone, W alone and mixed. These are unconditional masses given the observed history. No earlier start can hide a mark at tick one. The original challenger therefore fails immediately on 406/406 histories and 526/526 in the alternate view. The mean absolute discrepancy there was .001382 and .001272 in probability units.

Keep tick one at baseline. Shift the challenger log odds of O given a single starter by one common amount across the remaining ticks to restore the baseline total for O alone first. This minimizes KL from the repaired distribution to the challenger. Differentiating with respect to the O mass at any free tick gives the change in log odds. The sum constraint makes it constant. All entries are interior.

Let d be the resulting change in O mass and δ = λd, for the largest feasible λ from 0 to 1. W changes by −δ. Ties and no mark stay fixed. Using positive and negative magnitudes d⁺ and d⁻, require at every tick t

    λ (sum of d⁺ before t + |dₜ|) ≤ sum of w before t
    λ (sum of d⁻ before t + |dₜ|) ≤ sum of p before t.

For O's full time law to agree, both forecasts need at least m + max(p, p+δ) at each tick. Thus the baseline must fit cumulative δ⁺ through t behind strictly earlier W-only wins. The challenger must fit cumulative δ⁻ through t behind its own earlier W-only wins, whose masses are w−δ. Combining gives the first line. Reverse the roles for the second.

These conditions suffice. Take the larger required mass at each time for each role. Put any shortfall behind unused strictly earlier wins of the other role. Supply never expires. The two allocations use disjoint first winners. Give remaining winners an absent second start, add the ties and keep the no-mark atom. The [code](margin_model.py) reconstructs the joint tables and checks the first events and both margins including absence.

For example, in hundredths let p = (2,8,20), w = (1,30,4), m = (1,1,0) and d = (0,8,−8). At most one unit can be hidden behind W at tick one, so λ ≤ 1/8. At equality the two tables below have the same row sums for O and column sums for W. The last row and column denote absence.

    baseline              adjusted
     1   0   1   1         1   1   0   1
     1   1   0   8         0   1   0   9
     0   0   0  20         1   0   0  19
     0  30   4  33         0  29   5  33

## Scoring the first occupied cell

Compare natural log probabilities against the fine baseline. Average over **all** decisions within each date and weight dates equally. Mixed and terminal results contribute zero. The [plan](margin-plan.md) records the sequence and earlier search. The nominal result was known when this release was prepared. The reference there to work in progress records the state before the completed sweep below. There is no fresh significance test.

| Screened 100 ms | Primary | Alternate |
| --- | ---: | ---: |
| Decisions | 406 | 526 |
| Original gain | .012745 | .010526 |
| One tick held, both margins compatible | .010753 | .008667 |
| Fraction retained | 84.37% | 82.34% |
| Worst single date omitted | .008747 | .007379 |
| Two ticks held | .010219 | .008198 |
| Improved / worsened / unchanged | 229 / 94 / 83 | 308 / 122 / 96 |
| First tick / mixed / terminal | 21 / 7 / 55 | 28 / 12 / 56 |
| Worst to best assignment | .002967 to .014063 | .002065 to .012404 |
| Worst assignment and deletion | .001026 | −.000027 |

The original 75% target and sign checks passed on the recorded grid. For either lock, λ = 1 throughout these recorded panels. The first-tick repair alone sufficed for either single margin and for both together. The original gain at tick one contributed .002348 and .001951. Recentering affects the other ticks too. Of the retained primary gain, .003760 came from ticks 2–5, **.006769 from just 37 outcomes at ticks 6–20**, and .000223 from later. Decisions following O, W and mixed contributed .005534, .004617 and .000602 respectively.

| Date | Issues primary / alternate | Primary | Alternate |
| --- | ---: | ---: | ---: |
| 2015-04-01 | 59 / 60 | .022788 | .012372 |
| 2015-04-07 | 44 / 44 | .011909 | .011909 |
| 2015-04-10 | 46 / 165 | .011331 | .007144 |
| 2016-04-12 | 133 / 133 | .010691 | .010691 |
| 2016-04-24 | 44 / 44 | −.006155 | −.006155 |
| 2016-05-12 | 39 / 39 | .016395 | .016395 |
| 2016-05-13 | 41 / 41 | .008312 | .008312 |

The assignment range uses the completed section to give one local track the wearer label and pool all others. Leave sections with no wearer unchanged. Rebuild histories and outcomes for each designation from [#980](https://github.com/DenisSergeevitch/whales2human/pull/980). Take section minima or maxima before summing since the issue counts do not change. This retrospective stress uses fixed training labels. On screened 200 ms grids the gains were .011801 and .009553. Without the conflict screen the gains were .009161 and .007883 at 100 ms and .010120 and .009102 at 200 ms. The latter comparisons include disputed roles.

**Move the 100 ms grid everywhere together.** Keep recorded labels. Pool onset residues from training and both test views with the endpoints 0 and 100 ms. For a grid shifted by s, a mark at t occupies cell ⌈(t−s)/100 ms⌉. These assignments are constant from each cut, inclusive, up to the next cut, exclusive. Refit and evaluate on all 943 resulting intervals. Every interval retains at least 75% of the gain in both views. The lowest gains are .008708 and .006565, the lowest retained fractions 81.01% and 80.02%, and the smallest gains across shifts and single-date omissions .006714 and .005291. These minima can occur at different shifts.

The nominal repair alone does not always suffice. At least one decision needs λ below 1 by more than 10⁻¹⁰ over 6.4 ms of the 100 ms range for each view. Summing decisions over the 943 fits gives 140 and 279 such cases, with histories repeated across fits. The sweep changes the training grid too. It does not combine alternative role assignments with the clock changes.

## What happens when both actual waits count?

The minimum probability of seeing both roles is the sum of ties plus Σ|δ|. Add the two smallest finite margins and subtract the probability of any mark. The construction attains this minimum. The maximum is the chance of any mark minus last-tick solo mass and |δ| at the last tick. Put all optional later arrivals at the deadline, spending the smaller remaining capacity in each direction. These broad bounds average **3.62% to 90.74%** and **3.32% to 90.50%**. The extreme constructions are poor forecasts of the recordings.

For a separate stress test after seeing the first result we specified a [positive completion](margin-plan.md#completion-rule-specified-before-scoring-the-two-waits). Estimate the missing role's chance to appear at each tick, by current label, winner and elapsed band from the decision, on 1,078 earlier second arrivals in 84,713 risk ticks. Protect the mass required at each tick and use that hazard to allocate a fraction of the remaining available probability. The resulting two forecasts agree on each role's timing including absence. Score both actual next starts even across intervening repetitions by the winner.

| Equal-date means unless counted | Primary | Alternate |
| --- | ---: | ---: |
| Both seen, including ties | 189/406 | 230/526 |
| Observed / predicted fraction | .4873 / .5264 | .4452 / .5006 |
| Extra gain from second time or absence | .001128 | .002168 |
| Gain on both waits | .011881 | .010835 |
| Same comparison at half hazard odds | .014717 | .014391 |
| Same comparison at twice hazard odds | .014608 | .012945 |
| Baseline change vs using its unconstrained hazard | −.004824 | −.005744 |
| Challenger change vs using its unconstrained hazard | −.003695 | −.003576 |

Both forecasts overpredicted participation. The small second component reversed on both views when May 13 was removed. Both constrained rules at the original odds lost to using the earlier hazard directly after the same first prediction. This illustrates one possible pairing. It does not show that enforcing shared timing improves prediction.

**A sequential counterexample.** Take the screened 100 ms comparison with one tick held. If the rules are reissued after every occupied tick, O can first appear at tick two in a mixed or solo first event, or after a W-only start at tick one. In the last case the chance of that earlier W and the probability of O one tick after it are both identical across rules, since the identical first mark yields the same history features. The mixed probability is also identical. The discrepancy for O at tick two must therefore be δ₂, with the opposite discrepancy for W. It exceeds 10⁻¹² in absolute value on all 406 and 526 recorded decisions, averaging .001367 and .001262. The constructed pairs need freedom to change the conditional distribution of what comes after a winner.

## Interpretation and prior work

[Peterson (1976)](https://doi.org/10.1073/pnas.73.1.11) derived bounds for latent event times given competing first events. Here the contribution is a tick-by-tick comparison of two forecasts with ties, a repair and a measured cost on this task. There is no claim of general priority.

[#92](https://github.com/DenisSergeevitch/whales2human/pull/92), [#420](https://github.com/DenisSergeevitch/whales2human/pull/420) and [#943](https://github.com/DenisSergeevitch/whales2human/pull/943) by @weals-theater already address role with delay and restart competition. [#537](https://github.com/DenisSergeevitch/whales2human/pull/537), [#668](https://github.com/DenisSergeevitch/whales2human/pull/668) and [#763](https://github.com/DenisSergeevitch/whales2human/pull/763) by the same contributor study two returns and shared pace. [#581](https://github.com/DenisSergeevitch/whales2human/pull/581) by @apodgaiko preserves two observed margins for buzzes. [#248](https://github.com/DenisSergeevitch/whales2human/pull/248) and [#895](https://github.com/DenisSergeevitch/whales2human/pull/895) by @weals-theater and [#359](https://github.com/DenisSergeevitch/whales2human/pull/359) by @khakhulin highlight pooling, boundaries and alternative roles. [#980](https://github.com/DenisSergeevitch/whales2human/pull/980) supplies the model, comparison, label checks and their prior credits. See also [#512](https://github.com/DenisSergeevitch/whales2human/pull/512) and [#916](https://github.com/DenisSergeevitch/whales2human/pull/916) by @weals-theater on penalties and redundant predictors. The question added here concerns the full next time of each role when a first-event score ignores the loser.

Short delays may reflect ongoing calls, shared activity, missed starts or the way sequences were divided. A section boundary can create an apparent absence. The pool can contain several animals. Recorder labels do not establish detection, an intended recipient, a response or meaning. Independent recordings with identified callers and coverage through both starts would let us test a coherent model for sequences and compare joint timing against common activity.

## Inputs and replay

Use CPython 3.13 with assertions and the standard library. The [#980](https://github.com/DenisSergeevitch/whales2human/pull/980) dependency is explicit. Set `H` to the experiments folder in a separate reviewed checkout at [8aac4ec8](https://github.com/ZabelinK/whales2human/blob/8aac4ec8ac681ffe61acfdf40b372e8777364b6d/experiments/track-roles.md). [Four SHA-256 pins](margin_model.py) check track_input.py, track_roles.py, track_fit.py and track_credit.py before loading the verified bytes. No download step.

* [S19A](../SOURCES.md#s19a-retagged-deployment) from Dominica Sperm Whale Project recordings, retagged by Maor Assayag, Shane Gero, Orr Paradise and Roee Diamant (2026), revision `aab40e2` at `$D/S19A/retagged.csv`. The repository lists Apache 2.0. No separate table license identified.
* [S01](../SOURCES.md#s01-dominica-dialogues) date crosswalk by Pratyusha Sharma and colleagues with Project CETI and DSWP (2024), revision `7228c8e` at `$D/S01/DominicaCodas.csv`. No standalone table license identified. Both tables are link only. The reader verifies both digests.

Use [earlier tag limits and replacement views](https://github.com/ZabelinK/whales2human/blob/8aac4ec8ac681ffe61acfdf40b372e8777364b6d/experiments/track-plan.md) and the [conflict screen](https://github.com/ZabelinK/whales2human/blob/8aac4ec8ac681ffe61acfdf40b372e8777364b6d/experiments/track-credit-plan.md). Restore 061b before truncation following [#366](https://github.com/DenisSergeevitch/whales2human/pull/366). Drop both rows of same-date cross-tag matches with equal click count, every stored gap through the first 40 within 2 ms (blank as zero) and either marked focal. This removes 457 of 3,933 entries before truncation, including plausible chance matches. Earlier 2,210 starts in 90 sections yield 2,170 issues. Later 414 starts in 47 sections yield 406 issues. Alternate tags 091b and 100b replace 091a and 100a, giving 542 starts in 47 sections and 526 issues on the **same seven dates**. No other abstentions. Histories and outcomes overlap. The two views are dependent.

```sh
set -eu
umask 077
: "${D:?set D to the source directory}"
: "${H:?set H to the reviewed parent experiments directory}"
out=$(mktemp -d)
python3 -I -B experiments/margin_model.py --test
python3 -I -B experiments/margin_pair.py --test
python3 -I -B experiments/margin_score.py "$D" "$H" nominal
python3 -I -B experiments/margin_pair.py "$D" "$H"
python3 -I -B experiments/margin_score.py "$D" "$H" sweep > "$out/sweep.jsonl"
python3 -I -B experiments/margin_score.py summary "$out/sweep.jsonl"
```

Allow roughly one to two CPU hours for all shifts on a recent laptop. Expect four nominal JSON lines, six for both waits, 943 for the full sweep and two summaries. Daily score fields are sums before division by n. The optional sweep accepts a zero-based start and exclusive stop. For a smoke test append `0 1` and omit the summary. Codex wrote the scripts and analysis. Separate checks used integer masses for the nominal repair and an independent backward reserve recursion with 5,592 complete probability tables over the two views and three odds settings. No manual outcome choices.
