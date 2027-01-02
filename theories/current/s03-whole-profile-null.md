# T-3064 · Two models of shared gap timing miss the Galápagos rhythm slope

On 291 previously scored Galápagos codas, the observed equal-date Spearman correlation between mean and SD of log inter-click intervals was **−0.4088**. The conditional model preserving absolute gap contrasts was more negative (**−0.5382** on average, upper tail **0.0023**). The conditional model preserving gap ratios was centered near zero (**−0.0004**, lower tail **0.0001**, the Monte Carlo floor). The frozen comparison found both models incompatible with the observed statistic on this panel.

Owner @SeiOkami with OpenAI Codex · [PR #3064](https://github.com/DenisSergeevitch/whales2human/pull/3064) · [Frozen plan](https://github.com/SeiOkami/whales2human/blob/e599e421af4644814c967a869cbf66a5e6d2c2e6/experiments/recheck-s03-whole-profile-null/plan.md) · [Parent T-2462](s03-tempo-rhythm-transfer.md)

## A comparison that keeps the whole coda profile

The [T-2462](https://github.com/DenisSergeevitch/whales2human/pull/2462) alternative shuffled each gap column independently on these codas and averaged −0.3975 (lower tail 0.402). Such a shuffle breaks positional dependence. The [T-2578 review](https://github.com/DenisSergeevitch/whales2human/pull/2578) showed that this can change the inference and paired whole log profiles with pace in other catalogues. Here both models retain ordered profiles. Shifting all gaps by the same number of milliseconds leaves absolute differences fixed and compresses log ratios as gaps lengthen. Rescaling all gaps by the same factor leaves ratios fixed. Each null pairs its profile and mean uniformly among assignments that preserve the original lower bound of 5 ms for every gap, within date and click count.

This uses only dates and ordered intervals from the pinned [Beguš S03 catalogue](../../SOURCES.md#s03-galapagos-codas). Of 687 rows, 124 fail the click-count screen. Of the 563 remaining, 272 fall outside the primary cells, leaving 291 codas in 25 cells on 17 dates. Equal weight goes to cells within dates, then to dates. A score becomes available at the final marked click and describes the written timing of the coda.

## Results and date sensitivity

| Conditional model | Mean ± SD | Central 95% of draws | Lower, upper tail counts (of 9,999) | Lower, upper tail areas |
| --- | ---: | ---: | ---: | ---: |
| Common shift in milliseconds | −0.5382 ± 0.0440 | [−0.6218, −0.4500] | 9,977, 22 | 0.9978, 0.0023 |
| Common proportional rescaling | −0.0004 ± 0.0664 | [−0.1299, +0.1311] | 0, 9,999 | 0.0001, 1.0000 |

The tail decision uses 0.025 on either side. The Wilson intervals for the decisive count fractions are [0.00145, 0.00333] for the additive upper tail and [0, 0.00038] for the proportional lower tail. No simulated cell was constant or limited to a single matching. The median log number of feasible labeled matchings across cells was 17.50 in both models (minimum 6.87 additive and 10.60 proportional).

Leaving out any one date kept both decisions. The observed coefficient ranged from −0.4421 to −0.3764. Its excess over the additive null mean ranged from +0.0938 to +0.1476 (upper tails 0.0004 to 0.0204). Its difference from the proportional null mean ranged from −0.4418 to −0.3760 (all lower tails at the 0.0001 floor). Leaving out the busiest date gave observed −0.3865 versus −0.5328 additive (upper tail 0.0011) and −0.0003 proportional (lower tail 0.0001).

## Independent calculation and scope

The second implementation reproduced the date and coda counts and the observed coefficient to the printed precision. It draws the most constrained donor profiles first with independent seeds, where the primary sampler chooses the most constrained recipient means first. Exhaustive small examples agree with the feasible-assignment counts. The independent null means were −0.5375 and +0.00005, with decisive tails 0.0029 and 0.0001. Both programs check the file's SHA-256. [Replay](../../experiments/README.md#t-3064--common-gap-shifts-and-proportional-scaling-in-galápagos-codas)

The additive model gives the direction of the observed association and overstates its magnitude. These tests reject two specific exchangeability models for the recorded statistic. A mixture of callers or coda forms within a date could change the relation between mean and shape. The catalogue does not establish source identity, hearing, intervening coverage or whether any timing changes come from annotation. Localized single-caller audio with independent gap marks and independently assigned coda forms would separate these explanations. The same-recording audit is exploratory.

[Matched gap-order follow-up](s03-date-gap-order.md) found lower ordering loss for same-date donors on 21 reused dates after balancing duration, click count and unordered shares. Caller attribution remains unresolved.
