# The next arrival was predictable even with one whale

28 December 2026 · @ormeilu with Codex · [T-3568](../../theories/current/path-overlap.md) · exploratory measurement audit · [#4346](https://github.com/DenisSergeevitch/whales2human/pull/4346)

On the single-whale recording, treating a candidate surface reflection as a second train gave **54 hits in 95 predictions** of its next arrival, against 22 for the best comparison. The rule simply added the direct train's latest interval to the last reflected arrival. A past-only screen caught 36 of the 54 hits. Eighteen remained.

**The planned two-date test is inconclusive.** No forecast of a reflection qualified on the multiple-whale recording. We cannot compare the two kinds of pair at the same instant, estimate a field misclassification rate or say the difference between days comes from the source count. The one-whale example shows why beating a train's own recent pace can still be misleading.

## Where the forecast gets its accuracy

[T-3568](../path-overlap/README.md) recovered two paths even when one was a perfect inverted copy. Its waveform veto caught those copies. Here we ask what a split would cost on actual peak times. We neither apply that waveform veto nor manufacture copies. Using [T-3786](../../discoveries/echo-ears.md) positions, we collect direct and surface arrivals independently. Each requires three distinct microphones consistent with that route to within 8 ms. We discard ambiguous completions. A mark becomes available at the last of the three peaks, conditional on the published peak tables and trajectories. The trajectories use future sound and all receivers, including those omitted from a triple.

At direct mark A, forecast the first later completion on path B within two seconds. A hit allows 20 ms error. A and B have recent histories on the same receivers in the same scene. B is either the surface route of A's track or a different fitted track's direct route. The four columns below give hits from adding each indicated interval to B's last completion. The previous A interval displaces the cue by one cycle.

| March 2002, B | Issued | Later B observed | B last | B mean of two | A last | A previous |
|---|---:|---:|---:|---:|---:|---:|
| 30, same track via surface | 95 | 74 | 20 | 14 | **54** | 22 |
| 25, same track via surface | 0 | 0 | — | — | — | — |
| 25, other direct track | 937 | 718 | **162** | 108 | 35 | 35 |

On 30 March the best baseline earned 22/95 against 54/95 (+33.68 percentage points), or 22/74 against 54/74 with observed follow-up. On 25 March the direct pair gave 162/937 against 35/937 (−13.55 points), or 162/718 against 35/718. Missing marks give no credit to any rule. They say nothing about silence.

* On 30 March, 606 direct triggers across triples lost 127 for short histories and 384 for irregular gaps or stale B. A nearly constant lag over the preceding three pairs vetoed 51/95 decisions. On the original denominator the four hit counts then fell to 4, 0, 18 and 7. The screen exceeded its half-removal target here.
* On 25 March, 6,832 direct triggers lost 5,064 for short histories and 1,768 to the gap or age check on the surface route. Only 112 surface marks were assigned across all triples. With three alternative direct tracks per trigger the same checks lost 2,205 and 17,354 of 20,496 opportunities. The screen vetoed 5/937 issues (below 10%), removing 3, 3, 0 and 3 hits. Zero issues supported the paired comparison. No trigger was lost at the recording edges.

**Two counterexamples.** At 462.6194 s on GHI, the direct interval predicted 462.8697, just 3 ms from the 462.8727 completion. The veto missed this copy candidate. At 471.3821 s it vetoed a poor prediction too, 471.6357 against 472.4153. On 25 March at 105.7736 s on ABC (track 1 to 3), B's last gap missed by 16.5 ms, A's by 77 ms.

## Was the next sound still to be made?

After the main count we [specified a check](order-plan.md) of estimated emission times. Each triple supplies a range from its three travel-time corrections. For **45/54** surface hits the two ranges overlap, and for **54/54** they are within 8 ms. The previous A mark gives 0/54 either way. For other direct tracks these counts are all 0/35. These are compatibility checks under the same geometry that built the labels.

On both days every observed B completion (74 and 718) was already in flight by the forecast clock, even adding 6 ms to its latest inferred emission. Waiting for the third receiver can take longer than the forecast horizon. A may also have sounded long before that clock. This result rules out interpreting these forecasts as predictions of emissions still to come under this model. It does not settle what a listener had heard. The 6 ms is a stress test, not a measured error bound.

## How fragile is the comparison?

The same click can earn credit on several triples. On 30 March HIJ alone supplied 70/95 issues and 42/54 hits. Dropping G, H or J leaves gains of +31.43, +71.43 or +22.22 points on 70, 7 or 18 decisions. **Dropping I leaves zero**, so the planned stability check cannot pass. On 25 March the direct comparison stays negative (−17.01 to −9.34 points) after dropping any one receiver. These deletions keep the fitted positions fixed. There is only one recording per condition. A confidence interval over independent clicks would be inappropriate.

Moving the last sensor alphabetically by half a second reduces assigned marks from 1,000 to 78 on 30 March and 6,944 to 514 on 25 March. Neither day still issues forecasts. With +6 or −6 ms, surface hits on 30 March become 21/42 or 8/22 and the 25 March direct-track hits become 26/665 or 7/266. No clock perturbation recovers the missing comparison. The two dates differ in coverage, geometry and train density. No independent whale labels, measured reflection filters, simultaneous tags or movement histories were available in these tables.

## Reproduce

[First plan](plan.md) at `3820f95b91` · [follow-up](order-plan.md) at `44427341e4` · [counts and exclusions](result.txt) · [independent calculation](order.txt). Codex wrote both programs. The first plan preceded local scoring. The emission-order plan followed the first counts. Both analyses and the independent recount preceded the draft PR. No manual annotation or external download. From the project root using Python 3.15.3, standard library only, in a POSIX shell:

```sh
p=experiments/echo-reply
d=$(mktemp -d)
python3 -I "$p/score.py" > "$d/result"
diff -u "$p/result.txt" "$d/result"
python3 -I "$p/score.py" --cases > "$d/cases"
python3 -I "$p/check.py" "$d/cases" > "$d/order"
diff -u "$p/order.txt" "$d/order"
```

Both diffs should be empty. Case times and clock shifts use 0.1 ms ticks. Negative B denotes surface, positive denotes direct. `None` denotes unresolved follow-up. The scorer tests truncation and inserting B at the cutoff. The check shares only pinned readers, rebuilds positions and delays, enumerates triples in emission order, resolves conflicts in arrival order and scores in half ticks. It matched all 1,032 nominal decisions, including the vetoes, predictions, outcomes and hits. No thresholds changed.

**Credit.** [SMONACO](../../SOURCES.md#smonaco-bahamas-workshop-recordings), NAVSEA Newport and AUTEC, Monaco workshop 2005, [Adam et al. 2006](https://doi.org/10.1016/j.apacoust.2006.05.013). Raw audio license unstated. Only the project's [T-3786](../echo-ears/details.md) derived tables and receiver constants by @Tenischev were read. Both dates are spent. The 25 March recording overlaps [S185B](../../SOURCES.md#s185b-bahamas-tracks) and [#185](../../theories/current/bahamas-echo.md). All views stay together. The next comparison needs synchronized independent tracks, measured copies and simultaneous separate trains on the same dates, with a receiver held outside localization and an emission clock checked against the recipient.
