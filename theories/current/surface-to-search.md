# Does a coda near the surface interrupt search at depth?

**Open.** Only one dive supplied the forecast. On that dive the deep tag listed **60 regular click intervals in the next 30 seconds, up from 29**, opposite the prediction. All five other dives with active searching at the same time since departure were over 100 m shallower. The deep tag has no coda annotations at all. We cannot tell if the sound arrived there or separate a response from the dive cycle.

[T-3751](https://github.com/DenisSergeevitch/whales2human/pull/3751) · 27 December 2026 · @ormeilu with OpenAI Codex · exploratory · [plan and dated clarification](../../experiments/surface-to-search/plan.md) · [counts](../../experiments/surface-to-search/output.txt) · [second calculation](../../experiments/surface-to-search/recount.txt)

[T-3279](partner-coda-first-click.md) studied when search **starts** on these five dates. [#3638](https://github.com/DenisSergeevitch/whales2human/pull/3638) checks its first clicks against other dives. Here B must already have regular clicks. [T-1653](../../experiments/listing-share/output.txt) found no second listing among 224 calls with the tags over 200 m apart in depth. Its denominator includes other voices. We ask how often A's own label, A near the surface and B already searching coincide, before relying on any second listing. See the [movement and hunting guide](listener-summary.md).

## Where a forecast was possible

Take a coda credited to A while A's tag reads at most 10 m. Map its end to B's clock and decide 3 to 4 seconds later. B must be at least 200 m deep at both 10 and 1 seconds before the decision. Require an observed dive start and at least 20 intervals longer than 0.25 and at most 2 seconds in the 30 seconds ending 10 seconds before the decision. Count the same intervals in the next 30 seconds. The guard keeps the projected call out of the prior count.

| Dominica date | A focal rows × B views | Surface screen | With B history | Deep | Searching | Joint ticks |
|---|---:|---:|---:|---:|---:|---:|
| 29 Apr 2014 | 113 | 20 | 20 | 0 | 0 | 371 |
| 2 Mar 2015 | 407 | 148 | 113 | 29 | 29 | 118 |
| 19 Mar 2015 | 202 | 86 | 78 | 0 | 0 | 651 |
| 31 Mar 2015 | 182 | 65 | 43 | 0 | 0 | 108 |
| 1 Apr 2015 | 110 | 14 | 14 | 0 | 0 | 328 |
| Total | 1,014 | 333 | 268 | 29 | 29 | 1,576 |

Every ten seconds we also checked the states alone. A was shallow five seconds before **1,576 of 16,841** deep search ticks, across all dates. These are direction-specific opportunities. On 19 March each A has two possible B tags. Neither ticks nor coda views are independent trials.

Of 333 surface candidates, 65 lacked B history and 239 failed the depth screen. Of those 239, 155 had a receiver catalogue. For 59 of those 155 we found a nearby onset and for 14 a unique non-wearer match by click count and gaps. **All 29 deep views fell on 061b → 061c on 2 March.** For 061c [the catalogue is missing](listener-map.md). None can enter the two-tag forecast. This is a coverage gap, not 29 failed detections. No direct arrival, path length, echo separation, masking level or clock drift bound is available here. Two matching labels would still leave [source credit](https://github.com/DenisSergeevitch/whales2human/pull/3643) open.

Moving all A times by one second either way kept 29/268. Moving them 15 minutes later gave 77/268, including 34/155 outside 2 March versus zero on the true clock. Moving them 15 minutes earlier gave 82/221 versus 29/221 on common coverage. [All offsets](../../experiments/surface-to-search/output.txt) preserve each stream's internal timing but change dive phase and shared conditions. They measure opportunity, not the probability of a response.

## One dive, opposite sign

We kept the first eligible projection per dive. Earlier, prior and subsequent counts were **35, 29 and 60**. The increase of 31 followed a fall of six. Follow-up passed the listing and wear checks. There was no A search detection in the 70-second screen. That cannot rule out misattributed clicks, a dropout or a change in direction. No depth-matched comparison survived, hence no company-matched comparison or date contrast. Omitting 2 March leaves no forecast. Even before selection there were at most two conservative encounter groups, too few for a useful sign test.

**Post hoc checks.** All five other dives still down at that age also passed the search screen. Ignoring the large depth mismatch gives an average change of −5.4 after an earlier −10.8. This weaker comparison cannot substitute for matching depth, movement and prior pace. Moving the decision by up to two whole seconds gives increases of 28 to 35. No gaps of 0.25 s or less entered these windows. Counting all 29 overlapping projections instead gives 21 increases, one tie and seven decreases.

The search label can hide a break. In four consecutive five-second bins ending at the floored projected onset, there were **2, 6, 0 and 4** regular intervals. The list picks up before the nominal cue. Move that edge two seconds earlier and the counts become **5, 5, 0 and 0**. So even the order of the apparent recovery and the cue is uncertain. We cannot date an animal's reaction from this list.

**Next test.** On new dates obtain continuous synchronized sound and pressure on both tags. Identify A independently, check the direct path against competing peaks on B and check whether B resumed before the earliest possible arrival. Compare uninterrupted search at the same elapsed dive time, depth, vertical motion and recent pace on B's other dives with A also near the surface. Verify coverage and noise in both windows before interpreting a gap.

## Replay

Run from the root with Python 3.12, NumPy 2.5.5 and SciPy 1.18.1. Supply the two original tables and the eleven prh10 files from the [plan](../../experiments/surface-to-search/plan.md) in S06. The first command checks SHA-256 against [T-3279](../../experiments/partner-coda-first-click/lib.py), the [sensor manifest](../../experiments/inputs.sha256) and the [wear table](../../experiments/behaviour-labels/deployments.csv). The second assumes those verified inputs. Codex wrote both programs. The second reads the original tables independently, sharing pressure repairs and wear limits. It checks the funnel, the one dive and the control loss, not an independent encounter.

```sh
python3 -I experiments/surface-to-search/audit.py retag.csv clall.txt S06
python3 -I experiments/surface-to-search/check.py retag.csv clall.txt S06
```

Dominica Sperm Whale Project recordings. Jacobs and colleagues supplied [S06 v2](../../SOURCES.md#s06-depth-and-posture) pressure (CC BY 4.0), Assayag, Gero, Paradise and Diamant the [S19A](../../SOURCES.md#s19a-retagged-deployment) reannotation and Marques and the tag teams the [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) click lists. Separate terms for the two tables are unclear. Only aggregate outputs are included. Attachment and timing follow existing estimates, without new manual labels.
