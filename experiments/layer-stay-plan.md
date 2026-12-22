# Will the other whale stay near a feeding depth?

@storozhukkk with OpenAI Codex · 2026-12-21 · exploratory follow-up to
[T01](../theories/current/dive-intention.md), [#100](../theories/failed/buzz-depth.md)
and [#179](../theories/failed/repeated-buzz.md). [#347](https://github.com/DenisSergeevitch/whales2human/pull/347)
asks about turning back. Here B is **already in range vertically**.
A feeding opportunity could make staying in this particular band more
likely. Shared prey or dive phase could just as easily make both animals
stay. I read earlier summaries and code, including four-pair counts and
examples of reversals. These deployments are spent. No scores or outcome
rows for this question viewed. No tuning or new biological replication.

## Freeze before scoring

Use Wensveen et al. [S160W](../SOURCES.md#s160w-norway-2019-paired-tags)
at 0a36e4c, SHA-256 as in the ledger. Experiments 1, 3, 8, 9 only
(241a/b, 244a/245a, 255b/c, 259a/b). Use both directions of each field
pair. Trust the team's wearer labels independently of timing, excluding
[double deployments](../theories/failed/two-tags.md). No raw paths here
to check echoes, range or reception. A zero means no marked buzz start.

At B minute boundary t pick A's latest minute ending at least 60 s
earlier (lag <120 s). The guard separates bins without assuming sound
arrival. Use the mean of A's two boundary depths as center L. Require L
and B(t) at least 100 m deep and B(t) within 75 m of L. Fix this broad
band because only minute boundaries are available. Predict that B is
within 75 m of **that same L at both t+60 and t+120 s**, inclusive.
No claim about the path between samples. Require baseline mask from
five minutes back through each anchor (t and A minute end), unbroken
minute clocks, finite boundary depths and five completed minutes of
strokes and buzz flags on each. Require both B future depths in mask,
report unavailable follow-up separately. Never fill a missing mark.

Hold out each whole experiment, including midnight and both directions.
Fit logistic models on the other three, equal training rows, population
standardize there only (constant scale becomes 1), intercept free of
penalty, summed negative log likelihood plus 5 times squared slope norm.
For each tag use anchor depth, last signed and absolute minute change,
five-minute signed change, last and mean stroke count. Include B's last
and five-minute mean buzz flags, A's **preceding four** mean, lag in
seconds, L minus B(t), its magnitude, and absolute distance to L after
projecting B's last signed step twice. From these same predictors estimate
retention p and A's mark probability q. Test adding log(1.5) × (mark − q)
to logit(p), a fixed 50% odds contrast. Compare with unadjusted p on
identical rows. The cue is A's final completed study minute at this lag.

## Decision and attempts to break it

Primary gain is baseline minus updated mean log loss in nats, averaging
rows within experiment then experiments equally. Report every pair with
data. Require at least three pairs each with ≥8 of each mark and ≥8 of
each outcome, else inconclusive. With support, retire this update for
nonpositive overall gain or losses on two or more pairs. Candidate only
for ≥.002 gain, positive on ≥3 pairs, still positive omitting each pair
from the score, and above 95% of 999 circular rotations of the centered
cue within recipient and UTC hour (ordered eligible rows, zero allowed,
seed 241). Otherwise inconclusive. Rotations can cross gaps. Use the
slope of loss at weight zero to see if merely shrinking the update
could help. Show individual misses.

Check specificity by reflecting L about B(t) and repeating the models
for that equally distant band, keeping actual A history. A similar gain
would weaken a layer interpretation. Check whether B was already in
the band at the last two minute boundaries at or before A's cue start.
Rescore unchanged forecasts excluding those already there and on
nonoverlapping two-minute outcomes (earliest first per B). Rebuild with
A's clock ±20 s. These are challenges, never alternate primary scores.

Run `python -I experiments/layer_stay.py /path/to/Supplementary_data.Rdata --details`
to report exclusions, stays / opportunities by mark and experiment,
losses, sensitivity and a row-level forecast table. Check the counts
and losses independently. Freeze implementation before running. A new
test would need synchronized arrivals and measured prey on new pairs.

## Decision after 2019, before opening the earlier minute table

The [first plan](https://github.com/storozhukkk/whales2human/commit/2918382c8ff8f3c4d700b7300aaa1e077fefe9b7)
and [frozen scorer](https://github.com/storozhukkk/whales2human/commit/bfabfab3513c4719d7081182d17656f3d9afcda2)
gave 156/359 stays, loss .51702418 → .52002499. Only groups 1 and 9
met support. The primary verdict stays **inconclusive**. The reflected
band gained .00340841, and a +20 s clock shift changed the sign.
A separate calculation checked the 359 cases. Keep all rules and
thresholds. Ask whether the same correction travels to other deployments,
without pooling them into the first test or fitting anything to them.

For this secondary check train both models on all four 2019 groups,
score [S148M](../SOURCES.md#s148m-norwegian-minute-records) once. I have
read its definitions, related results and code, including [#216](../theories/failed/regular-time.md)
and #179. Different encounters, still exploratory. Use Start_UTC without
an attachment shift, Session = Baseline only, nBUZZ > 0 vs explicit zero,
fl_rate and depth_first. Require the same coverage at every boundary.
Use [#179's](../theories/failed/repeated-buzz.md) single caller per
recipient in the [2005 trio](../SOURCES.md#s95t-norway-deployment-clocks),
199a → b → c → a, and both directions in the two
[2017 pairs](../SOURCES.md#s101t-paired-tag-times), 182 and 186.
Keep each deployment together. The common 2005 clock shift cancels.
Each date must meet the original floor for a transfer verdict. Repeat
the checks above, rebuilding training as well as test data for clock and
reflection challenges. Run both scripts with an additional
`--earlier /path/to/Manuscript_mtab_etab.Rd`.

## Additional tag on 12 September 2019

Follow-up after [both original scores](https://github.com/storozhukkk/whales2human/commit/aff428e7b7686fda13a515c1ad178cfd772bd31d).
I checked archive coverage and read other tests, including
[#333](https://github.com/DenisSergeevitch/whales2human/pull/333)
and [#401](https://github.com/DenisSergeevitch/whales2human/pull/401).
I have not scored the new pairs. The [cruise report](../SOURCES.md#s164f-double-deployments)
lists three wearers in CEE09. The study kept 235 baseline minutes on
255d despite a reported pressure sensor failure. Test 255b with 255d
and 255c with 255d, each in both directions. Exclude the second tag
on b's whale and 254a from a different experiment.

Use the original 2019 rule, masks, score and controls above. Fit on
experiments 1, 3 and 9 only. Keep all of experiment 8 out, including
the original b/c pair. Report each pair separately with no pooling.
Count shared B boundaries across pairs and show the score after
removing any shared with the other two pairings. A common boundary
can have different target bands. Regardless of row counts this is
one previously used date, so it cannot clear the three-group gate.

For sensor sensitivity, separately withhold the final 30 and 60 minutes
of 255d's retained baseline, including any history or follow-up needing
one of those rows. The first cut follows #333. The second tests a wider
margin. Neither can certify when the fault started. Keep the full-mask
result even if it disagrees with both. Run scorer and checker with
`--third-tag 255b` then `--third-tag 255c`, keeping details separate.

### After scoring the additional pairs

[Plan](https://github.com/storozhukkk/whales2human/commit/4b49f7a24cc8dd8d8a13b197719ea0d555015bd1)
and [frozen implementation](https://github.com/storozhukkk/whales2human/commit/02c61c7801fc2417d445e3c0e276d6a8580c9c2f).
The b/d gain of .009451 (29 cases) changed sign at both caller
offsets. The c/d gain was −.016251 (16 cases). Both are inconclusive.
After scoring I inspected contiguous runs. Dropping 255b rows
42006–42008 left +.000575. Report the full leave-one-run-out range
per pair. Also check each ±20 s shift on 255d alone in both roles,
leaving training clocks fixed. This separates a shift on one instrument
from the original perturbation that moved every caller and refitted
the models. Neither diagnostic changes the verdict.

### Episode weighting after inspecting the ascent

Exploratory follow-up to [the pair scores](https://github.com/storozhukkk/whales2human/commit/5b7f196ccb88ee379b701e0d32e238f94dac95e9).
I have seen the b/d time course and its change of sign with equal
run weights. A shared ascent could put several forecasts in range
during a single pause. Reconstruct the lead-in, the marked minutes
on d and the reused checks for b rows 42006–42008. Compare removing
these rows with giving just this run a single forecast's weight.

Apply the same run definition as in the omissions to **both** extra
pairs separately. An episode is a maximal run of eligible boundaries
60 s apart on the same recipient within a pair. Keep singletons.
Average each model's log losses within each run, then average runs
equally. Also show the first and last forecast per run separately.
Keep the original fits, eligibility, outcomes and decisions fixed.
A sign reversal weakens the case for a reliable benefit. The episodes
can share a dive and do not increase the number of independent dates.
