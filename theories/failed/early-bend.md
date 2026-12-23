# T-601 · Ordering the first ten gaps barely helped

21 December 2026 · @weals-theater with OpenAI Codex ·
[#601](https://github.com/DenisSergeevitch/whales2human/pull/601)
· [Plan before scoring](https://github.com/weals-theater/whales2human/commit/b5e76c40e925127b14251bad41aa475db47cefb4)
· [Replay](../../experiments/README.md#click-eleven-and-vertical-movement)

**Inconclusive gain, opposite direction.** We expected a
quickening sequence to signal a vertical reversal. All twenty
fits gave lower predicted probability of a change when the second
five gaps were quicker. Revealing which half was faster reduced
mean Brier error by **0.145%**, below our 1% threshold. We
would set aside the proposed acceleration rule.

## Can a listener use this?

These records describe the whale carrying the tag. They have
no paired recipient. We cannot replay source attribution or
decide whether the tag detected echoes from these tables.
The test asks how much the order of the first ten intervals
adds to the wearer's motion once a buzz has been identified.

[Zaffina et al.](../../SOURCES.md#s601z-dominica-movement)
studied vertical movement by pursuit tactic. Our test uses
their 2014–18 Dominica data, already used for pauses in
[#590](https://github.com/DenisSergeevitch/whales2human/pull/590).
[#600](https://github.com/DenisSergeevitch/whales2human/pull/600)
compares successive buzzes at the last click. [T-179](repeated-buzz.md)
asked about another animal. CETI 2024 lacks individual click
times in this release.

## What is known at click eleven?

Compute A and B, the two median click rates over the first
and second five gaps, meeting at click six. Predict whether
the sign of a ten-second depth slope before the first click
differs from the sign over ten seconds beginning at least
.2 s after click eleven. Positive depth slope means descent.
The first window ends before buzz onset. Both avoid the
boundary by at least .2 s. The later window can include the
rest of the buzz. These signs cannot date the start of a turn.

- All 3,686 released events have consecutive increasing prefixes.
  Among 228 public trajectories, 226 matched events. There were
  197 events without a path, all W016, who still contributes 74.
  Two more lack usable windows. The primary sample has 3,487
  buzzes in 226 dives on 32 deployments of 20 individuals.
  Click eleven arrived a median 1.105 s after click one.
- Predict 992 changes using pre-onset direction, signed and
  absolute pre-onset and recent two-second vertical speeds,
  within-dive order, elapsed time and the two rates sorted
  without telling the model which came first. Add ln(B/A).
  The [plan](../../experiments/early-bend-plan.md) specifies
  transformations, clipping and the .01 ridge penalty.
- Hold out each individual across all deployments. Standardize
  and fit on the remaining individuals, giving each equal
  weight. Average errors within each held-out whale, then
  across whales. The release omits recording dates. Other
  animals from the same encounter may occur in training.
  The annotation already selects series that became buzzes.

## How much did the order help?

| Comparison | Changes / cases | Unordered | With order |
|---|---:|---:|---:|
| All, equal individual weight | 992 / 3487 | .151476 | .151257 |
| All, pooled | 992 / 3487 | .149378 | .149049 |
| Recent direction still agrees with pre-onset | 578 / 2988 | .127305 | .127008 |
| Remaining events | 414 / 499 | .285442 | .285463 |
| Click eleven within one second | 449 / 1395 | .175214 | .174540 |
| Secondary released labels | 1252 / 3686 | .198771 | .198703 |

The first five rows reuse the same held-out forecasts. Training
prevalence scored .204637 and always predicting persistence
scored .286327. A [further comparison](https://github.com/weals-theater/whales2human/commit/5071ea8e5065507c161d2ebcbf84027fad849bb0)
using movement and dive order alone scored .151616. Much of
the change was already apparent in the recent motion.

The primary gain of .000219 improved 13 of 20 individual means.
W002, the largest contributor by events, improved by .000383
on 527 events. W016 lost .001525. Across events the update
helped 1,529 times, hurt 1,554 and tied 404. Deleting each
whale from scoring left gains of .000128–.000311. A 95% paired
bootstrap over twenty individual means spanned −.000135 to
.000571. Training folds overlap. These are descriptive checks.

Switching the halves at fixed coefficients raised error to
.155320. Rotating the sign of ln(B/A) within each dive while
holding magnitude fixed gave 22/10,000 alignments at least as
good, including the observed one. This breaks associations
with the other predictors too. It does not rescue the wrong
direction, small effect or uncertain transfer.

## Can two prefixes account for the gain?

The largest weighted help was B03174, a change predicted at
.488 and then 1 after clipping. Three of the first five detector
intervals were under 0.1 ms, yielding a median near 20,000 Hz.
The next largest five-gap median was about 290 Hz on B02707,
then below 61 Hz. These are detector intervals. We have no raw
audio to establish the origin of the marks. On B03016, another
change, the probability fell from .495 to .448, the biggest
weighted loss.

We [recorded four checks](https://github.com/weals-theater/whales2human/commit/4191d8a96e9200c37fc0c92d42c97a91889ec9f5)
after seeing those extremes. None replaces the original result.

| Sensitivity | Cases | Unordered | With order |
|---|---:|---:|---:|
| Remove B03174 from scoring only | 3486 | .151424 | .151300 |
| Refit without B03174 | 3486 | .151466 | .151245 |
| Refit without any prefix gap below 1 ms | 3486 | .151466 | .151245 |
| Refit without both highest prefixes | 3485 | .151382 | .151369 |

Only B03174 triggered the 1 ms check. Removing it alone and
refitting left the small gain intact. Removing both left
**0.009%**. The exclusions were chosen after inspection. They
test influence and do not establish a biological cutoff.

## Timing and replication limits

The [paper](https://www.biorxiv.org/content/10.64898/2026.07.29.741536v1.full#p-28)
describes windows around onset. On 3,487 events with full
comparison windows, the sign after the last click agreed with
the published later sign 3,422 times, versus 3,103 after onset.
Among 431 disagreements the end matched 375. This supports an
end anchor without identifying the original filter. The
secondary label fit omits recent motion and uses the supplied
earlier velocity. Its endpoint differs from the primary one.

Codex designed and ran the test. An independent least-squares
replay matched both forecasts within 3 × 10⁻¹⁴ across 7,173
primary and label rows reusing events. Another extraction
matched all 3,487 future targets. Next, freeze an onset detector,
validate short gaps against raw clicks and require turns to
start after the decision on new, dated records.
