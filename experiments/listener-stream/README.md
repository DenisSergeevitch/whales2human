# T-4481 · A bounded, sequential listener-forecast test for future recordings

**Synthetic method gate passed; new whale evidence not collected.** The project has difficulty obtaining independent synchronized encounters. When new groups are acquired a few at a time, inspecting an ordinary fixed-sample p-value after every addition invites an inflated false-alarm rate. We test a completely different approach from the earlier sign-family plan, using a bounded *mean paired Brier improvement*. It can be monitored at every new group under explicit assumptions. It cannot solve hidden confounding or identify the sound's recipient.

[Frozen plan](plan.md) at a932f5f8b6147ef679a46b83a24247ef4c301b75, before any numerical evaluation. Related [T-2340](../../tools/listener-family.md), [T-2937](https://github.com/DenisSergeevitch/whales2human/pull/2937), [T-4396](https://github.com/DenisSergeevitch/whales2human/pull/4396), [T-4420](https://github.com/DenisSergeevitch/whales2human/pull/4420), [T-3793](../../theories/current/answer-budget.md), [chance guide](../../theories/current/chance-summary.md). No external material or actual encounters. No access, reservation, outcome or claim withdrawn.

## Exact bound and error guarantee

Use a frozen recipient-only model p0 and a frozen cue-augmented model p1, with the latter's prediction adjustment capped in advance at d=.10. Both predict the same binary next movement at its own cutoff; source assignment, cue arrival, actual prior motion and shared-state placebo remain separate required safeguards. We use one average paired loss difference per **predefined encounter cluster**, not one per click. All views, overlapping outcomes and scientifically dependent encounters must stay in a group. The cap is a substantive modeling decision (may understate a large true effect), not something chosen on held results.

For any binary y the difference in squared prediction errors is a product:

```
G_case = (p0-y)^2 - (p1-y)^2 = (p0-p1)(p0+p1-2y)
```

For y=0 and a=min(p0,p1), b=max(p0,p1), let t=b-a≤d. Then |G_case|=b²−a²=t(2b−t)≤2t−t²≤2d−d². For y=1 replace p by 1−p. Equality is possible with p0=0,p1=d,y=1. The group mean (including a zero for an unavailable group) lies in [−B,B], B=2d−d²=.19. No cap gives B=1. This bound is deterministic, requires no outcome estimate, and must be frozen. Both synthetic methods below score exactly the same capped forecasts; only the analysis bound changes.

Let H_(i−1) be the information history before planned group i. For a single frozen test, the null is E[G_i | H_(i−1)]≤μ at **every** group; μ=0 for positive mean, μ=.01 for above one Brier point. This is stronger than an unconditional mean or a no-communication claim. It can hold without independence, but correlation alone does not guarantee it; a latent common condition may violate it even when the marginal mean is zero. A missing group is explicitly G=0, with the roster fixed before access.

For each f∈{1/16,1/8,1/4,1/2,3/4,1}, define W_0=1 and W_i=W_(i−1)(1+f(G_i−μ)/(B+μ)). The factor is nonnegative since G_i≥−B; its conditional expectation is at most 1 under the null. Each wealth process and their equally weighted mean E_i are therefore nonnegative supermartingales starting at 1. For the first crossing of 1/α, bounded stopping at n yields expected stopped wealth at most 1 and hence P(crossed by n)≤α; taking the increasing union gives the same bound for any time. The additional minimum 8 groups and ≥80% coverage gate only removes crossing events. This is not a guarantee for selectively removed outcomes or a family of separately tried models. Freeze one threshold and allocate the family error budget before testing. No ordinary p-value after each new block. Do not call an unobserved/failed comparison evidence of absence.

## Exact numerical test

All groups are independent, covered, G=±.06 with P(G=+.06)=p (attainable on 20 cases with baseline .5, augmented .6, positive rate .85 or .25). At p=.5, E[G]=0. Each probability is calculated over all paths by a first-crossing recursion, not simulated. At p=.65 true mean gain .018; below: threshold μ=0, probability of *ever* crossing by the indicated number of planned groups. Primary gate met.

| Groups | Tight bound B=.19 | Generic bound B=1 | Repeated ordinary sign test under p=.5 |
| ---: | ---: | ---: | ---: |
| 12 | 0.00% | 0.00% | 4.88% |
| 24 | 1.93% | 0.00% | 10.13% |
| 48 | 22.99% | 0.00% | 14.48% |
| 96 | 68.02% | 0.00% | 19.01% |
| 192 | **95.54%** | **7.51%** | 23.41% |
| 384 | 99.96% | 96.36% | **27.59%** |

The first two columns concern an alternative; the third is a null false alarm, deliberately shown as a different quantity. At the zero null by 384 groups, tightened test 2.2944%, generic 0.002058%, repeated fixed-sample exact sign test 27.5863%; inspecting the sign test only at group 384 yields 4.6024%. The ordinary sign test is legitimate at one fixed look for this symmetric toy law (not generally a test of expected Brier gain), and can be more powerful than this conservative anytime-valid rule when its null and fixed horizon are appropriate. At the positive-margin boundary p=7/12, μ=.01, tight crossing 2.2666% by 384. At true gain .018, testing above .01 is only 57.73% by 384. At true gain .024, first tested horizon attaining 80% for μ=.01 is 192 (81.41%). This is an important distinction from merely detecting a positive mean.

Under the primary alternative, a single final look at 192 with the tightened mixture crosses 91.93%, vs 95.54% under continuous monitoring; generic 6.98% vs 7.51%. Tight cap achieves specified sensitivity improvement without re-fitting or using outcomes to adjust the bound. **Not a universal optimal test**: six fixed bet fractions are deliberately simple and can be very conservative, and no guarantee of detection follows from the false-alarm proof.

## Synthetic stress tests (12,000 whole panels per world)

Each date has 20 outcomes sharing a drawn Beta-distributed positive probability. All percentages include unavailable groups, no conditional filtering. True uncensored expected gain .2q−.11. Lower κ yields more variation between dates. Primary simulated results for tight bound, μ=0:

| World | Planned groups | Ever crossed | Wilson 95% MC interval |
| --- | ---: | ---: | --- |
| Null q=.55, κ=2, complete | 384 | 291/12000 = 2.43% | 2.16–2.72% |
| +.02, κ=2, complete | 48 | 3752/12000 = 31.27% | 30.44–32.10% |
| +.02, κ=2, complete | 192 | 11754/12000 = 97.95% | 97.68–98.19% |
| +.02 among available, κ=2, independent 80% availability | 192 | 8720/12000 = 72.67% | 71.86–73.46% |
| +.01, κ=2, complete | 384 | 9175/12000 = 76.46% | 75.69–77.21% |

Even the +.02 complete/high-variance case fails the intended 80% sensitivity at 48, reaches 76.77% at 96, and crosses 80% first at 192 of the tested horizons. At 80% random availability the all-group mean is .016 not .02, and at 192 only 51.48% of replicates meet coverage at the final look (the rule may have crossed earlier). By 384, 83.15% ever cross for μ=0, but testing μ=.01 yields just 31.42% (3770/12000) with that loss, vs 77.27% (9272/12000) complete. Zero null and positive margin are different tests. With true +.005 and κ=2, complete, only 22.71% reach even μ=0 by 384. With κ=20, less variation, the same rate is 74.77%. Underpowered failures cannot be interpreted as absent communication.

### Deliberately try to break the guarantee

| Invalid application to true latent marginal-zero world | Crossing by 384 (tight, μ=0) | Coverage at final look | What went wrong |
| --- | ---: | ---: | --- |
| Shared latent q=.35 or .75 for entire series | **50.03%** (6003/12000) | 100% | Future conditional means differ from marginal zero |
| Hide every negative-score group | 0.74% (89/12000) | 0% | Severe selection; coverage gate often blocks even though censored mean positive |
| Hide each negative group with probability .30 | **59.65%** (7158/12000) | 99.98% | Score selection raises observed mean to .00779 despite zero latent mean |

These are not violations of the mathematical guarantee: they violate its conditional-mean null/target estimand. The coverage threshold alone cannot detect selective censoring. A positive result under shared prey or hidden context does not imply receipt or causality. In particular, different recorded dates with the same repeated individuals or conditions are not automatically independent groups; a steward must bind dependent records and this analysis cannot fix that with more clicks.

## Replay and future use

Python 3.9.6, NumPy 2.0.2 (no data or external model required):

```sh
python3 score.py --output replay.json
cmp result.json replay.json
python3 check.py --output check-replay.json
python3 monitor.py --selftest
```

[Full outputs](result.json) include both bounds, all horizons, both margins, exact sign-only comparator, coverage and Wilson intervals; [independent check](check.json) enumerates 65,536 ordered length-16 paths independently for each of five rule configurations using exact rational updates, validates the cap on 191,101 grid probability pairs (max .19), and independently recomputes the primary 192-group comparison and 384-group nulls using a backward 60-digit decimal recurrence. Max full-horizon difference 5.28e-16; exact replay byte-identical. The small local [monitor](monitor.py) was added as engineering tooling after the synthetic score, with self-test, not a new empirical test. It verifies a contiguous prefix of an immutable roster (including explicitly unscorable cases), finite probability bounds and case-level cap; no identity or coverage proof. It supports up to the tested 384 groups, a fixed margin and alpha ≤ .05. It does not open or reserve data, and it does not infer permission from a hash. Only use locally after the steward approves the complete prospective plan and output permissions. Example formats (synthetic opaque IDs):

```json
{"groups":["g1","g2"],"cap":0.1,"margin":0,"alpha":0.05}
```

Records JSONL, one group per line, including unavailable groups:
```jsonl
{"group":"g1","covered":true,"cases":[[0.5,0.6,1],[0.5,0.55,0]]}
{"group":"g2","covered":false,"cases":[]}
```

```sh
python3 monitor.py --roster PRIVATE_ROSTER.json --records PRIVATE_SCORES.jsonl --output PRIVATE_MONITOR.json
```

Freeze roster/config, model, group construction, availability/coverage rule, sample horizon and family allocation *before* outcomes. Monitor if adaptive training is permitted only when its rule is also frozen and truly prequential, no reuse as independent test evidence. Never backfill favorable groups first; do not skip a group pending adjudication; never expose private case rows or identifiers publicly. Even aggregate per-group outputs remain private until allowed. In the examples the monitor does not choose a recipient outcome or evaluate acoustic evidence. It checks arithmetic, not whether a conditional null is credible. If the project wants to test a different cap or optimize the mixture from development data, do so before consuming an independent batch; don't use power estimated here as a biological sample requirement.

**Next decision:** do not consume a new listener batch with this procedure until the modeled effect, score distribution, dependence and coverage have been calibrated by the entire frozen pipeline on development controls; request blinded independent-cluster and coverage counts first. No project progress-bar or discovery change. The method is a transparent, conservative way to spend corroborating evidence when it exists, not a substitute for new recordings.
