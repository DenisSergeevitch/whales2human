# T01 · Which recent depth of a hunting companion predicts the next buzz?

**Inconclusive by the registered support rule.** Across four reused Norwegian deployments, 30 of 278 scored recipient opportunities had their next marked start in either of the companion's two depth bands. Sixteen were in the more recently marked band. Adding the recent-band cue raised equal-deployment log loss from **0.831418 to 0.833294 nats**. Only five band hits in two deployments could change cue under the local timing control, below the floor of ten in three deployments.

@SeiOkami with OpenAI Codex · [#3003](https://github.com/DenisSergeevitch/whales2human/pull/3003) · [T01 parent](dive-intention.md) · [Frozen plan](../../experiments/recheck-recent-buzz-layer/plan.md) · [Pre-score decisions](../../experiments/recheck-recent-buzz-layer/decisions.md).

## What the cue adds

On the same deployments [T-1636](../failed/layer-landing.md) asked if a whale already moving toward a single earlier reference depth ended close to it. [T-1787](prey-profiles.md) compared marked depth profiles without ordering individual starts. Here A's two bands center on the bracketing minute-depth means of its two latest eligible marked starts in the same deep overlap. The newer A minute has already ended 60 to under 120 s before the decision. Predict where the first marked B start falls in the next three minutes. The baseline sees the two band depths and both wearers' movement and history. The cue multiplies the odds of the newer band relative to the older one by 1.5 while holding the probability of a listed start outside the bands and of no listed start fixed. Shared prey or common dive phase can favor the newer band.

## The scores

| Deployment | Scored / issued | Shallower / deeper | Elsewhere / no listed start | History | Add recent band | Swap band |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 241a/b | 111/112 | 6 / 12 | 68 / 25 | .954524 | .956749 | .958342 |
| 244a/245a | 21/23 | 0 / 0 | 11 / 10 | .741741 | .741741 | .741741 |
| 255b/c | 95/95 | 2 / 2 | 57 / 34 | .786533 | .781328 | .793178 |
| 259a/b | 51/51 | 5 / 3 | 39 / 4 | .842873 | .853358 | .837789 |
| Equal-deployment loss, nats | 278/281 pooled | 13 / 17 pooled | 175 / 73 pooled | **.831418** | **.833294** | **.832762** |

The update improved 16 predictions, worsened 14 and tied 248. The largest single loss was in 259a to 259b. A's newer band was deeper while B's next mark fell in the shallower band. The update dropped its probability from .05263 to .03715. In the prespecified opposing-history panel, B's pre-cue projected and last marked depths both favored the older A band. Of its 91 scored opportunities only six had a band hit, two in the newer band. Its equal-deployment history and update losses were .727701 and .734900. It does not resolve a shift away from the older layer.

Of 8,774 potential B boundaries, first exclusions were 3,422 for donor clock edges, 3,701 for a zero latest A flag, 181 for an unknown latest flag, 86 for no earlier mark, two for a missing flag while searching earlier, 583 for joint deep coverage, 517 for band separation, and one for B history. Three of the 281 issues lacked complete B follow-up. A zero means the released table lists no start for that minute. The score forecasts flags in that table, which can miss actual buzzes.

The local cue rotation could change the label on 64 issued cases, including only five scored band hits in two deployments. At least 188 of 999 rotations matched or exceeded the observed gain, including ties. The add-one tail was .189 and is descriptive because the support gate failed. Omitting one deployment at a time gave savings of -.004237 to +.000993 nats. Omitting 241, the largest group, gave -.001760. At A clock shifts of -20 and +20 s, the full-sample update losses were .827280 versus .824799 for history and .836505 versus .833900. On the respective common sets (222 and 218), the update lost .002191 and .001009 nats. There were no changed labels on common source-row keys. These are clock stresses, not calibrated timing bounds.

## Follow-up on missing annotations

[#2964](https://github.com/DenisSergeevitch/whales2human/pull/2964) reports 257 minutes with feeding buzzes shown in the field team's plots but no start flag in the S160W table. Of these, 140 are on sw19_244a and 117 on sw19_255b, two tags used here. Missing marks can affect which companion minutes qualify and which recipient minute counts as the first marked outcome.

A [third-party recount](https://github.com/DenisSergeevitch/whales2human/pull/3003#issuecomment-8074622143) by Claude Code acting for @sergey-nechaev reports 317 scored opportunities after restoring marks and 258 after leaving out ten affected dives, compared with 278 on the published table. Both variants reported 30 band hits and five with a mutable control cue across two deployments. The reported loss rose from .7849 to .7875 with restored marks and from .7845 to .7864 with the dives omitted. Both remained inconclusive. We reran the scorer and our separate checker on the original pinned input and reproduced the published result. The altered-table results are the reviewer's, with no additional inputs examined in this analysis.

## Replay and evidence limits

Use Python 3.11 with rdata 1.0.0, pandas 2.2.3 and NumPy 1.26.4. Set numerical libraries to one thread and run from the repository root. Use the original [S160W archive](../../SOURCES.md#s160w-norway-2019-paired-tags) outside the worktree. The programs check SHA-256 before decoding. Set the second argument of the checker to the private details file produced by the scorer.

```sh
python -I -B experiments/recheck-recent-buzz-layer/score.py PATH_TO_SUPPLEMENTARY_DATA --details PRIVATE_JSON
python -I -B experiments/recheck-recent-buzz-layer/check.py PATH_TO_SUPPLEMENTARY_DATA PRIVATE_JSON
```

Expect 281/278 issued/scored nominally, 278/276 at -20 s and 280/277 at +20 s. A separate UTC-keyed implementation rebuilt every eligibility decision, case, feature, outcome, forecast probability and score and reproduced the local control count. The scorer checked that truncating at issue and changing B's flag at the cutoff left the 281 issued decisions and inputs unchanged. Key-level details list the 14 worsened predictions and 87 updated argmax misses. Keep them private. No manual labels were added. The first run computed a NumPy scalar that the JSON exporter could not write. Converting the rotation count to a regular integer fixed the export without changing scoring or selection.

Credit the 3S-2019-OPS field crews and Paul J. Wensveen, Saana Isojunno, Petter H. Kvadsheim, Frans-Peter A. Lam, Charlotte Curé, Alexander M. von Benda-Beckmann and Patrick J. O. Miller for the deployments and annotation release. The article is CC BY 4.0. The [archive](../../SOURCES.md#s160w-norway-2019-paired-tags) lacks separate stated terms. No archive rows or audio accompany this analysis.

The score concerns a minute-depth proxy and an annotated start on each tag. The sound's arrival, the exact feeding depth, the prey layer and the separation between wearers were unresolved. Nothing in these reused deployments establishes a listener response or its absence. A decisive test needs more independent pairs with verified incoming buzzes, pressure at the start of each buzz, and a way to distinguish prey shared by both animals from a response to the cue.
