# Can the second tag beat its projected place on the way up?

2026-12-28 · @ormeilu with OpenAI Codex · exploratory feasibility and forecast check.
[Movement guide](../../theories/current/listener-summary.md) and [listener map](../../theories/current/listener-map.md).

Closest is [T-2509](../../theories/current/known-ascent.md) on the same 106, 114 and 100 pairs, where A was already shallow at four eight-minute warnings. If a break prompts B to hurry, it should sometimes **pass a still submerged A projected to arrive first**, with B beating its own ETA and the same reversal less common after displacing the warning. A simply slowing down can reverse the order too.

I have read those outcomes, [T-2501 and its correction](../../theories/current/three-more-pairs.md), [T-1799](../../theories/failed/known-stop.md), [T-1931](../../theories/failed/rise-faster.md), [#3714](../../theories/failed/ascent-clock.md), and open [#1635](https://github.com/DenisSergeevitch/whales2human/pull/1635) on 30 s interruptions and 20 m rises, [#3849](https://github.com/DenisSergeevitch/whales2human/pull/3849) on speedups and [#3940](https://github.com/DenisSergeevitch/whales2human/pull/3940) on future selection. I have checked file availability and hashes only for this comparison. No fitting, split, reservation, independent confirmation or biological absence test.

## Fixed inputs

Marques and the original tag and annotation teams including Dominica Sperm Whale Project, [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) f35af43, local use only, clall.txt SHA-256 266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2. Jacobs et al. [S06](../../SOURCES.md#s06-depth-and-posture) v2, CC BY 4.0, check MATs against [pins](../behaviour-labels/inputs.sha256). [S1821W](../../SOURCES.md#s1821w-wear-estimates), @yesetsissenov [wear table](../behaviour-labels/deployments.csv) a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee with LF. No redistribution.

Use both directions within each of the following spent pairs only. Add seconds to local clocks starting at zero, from [T-2509](../known-ascent-plan.md) (camera checks) and [T-3348](../paired-hunt-pace/plan.md) (shared sounds). Each suffix is one view. Inclusive local wear limits below already add 30 s to on and subtract 30 s from off, taking the shorter older table despite [#2572](https://github.com/DenisSergeevitch/whales2human/pull/2572).

| Date | Prefix | First tag, offset, wear s | Second tag, offset, wear s |
|---|---|---|---|
| 2014-04-16 | sw14_106 | a 0 9955–30568 | b 12898 30–32087 |
| 2014-04-24 | sw14_114 | a 0 3080–27958 | b 4286 30–23309 |
| 2014-04-29 | sw14_119 | a 0 727–33333 | b 1870.17 30–31542 |
| 2015-03-02 | sw15_061 | b 0 30–26708 | c 3833.84 30–21713 |
| 2015-03-19 | sw15_078 | a 0 30–35508 | b 1224.22 672–18900 |
| 2015-03-31 | sw15_090 | a 0 30–36821 | b 1449.72 30–32393 |
| 2015-04-10 | sw15_100 | a 0 30–20480 | b 2751 30–33887 |

Each date binds other tags, midnight extensions, S01/S19A and reannotations, including April 1 with March 31. Exclude 091 and 078c for skipped seconds and omit tags outside these clock pairs. Repeated individuals (including 5979 on 114 and 100) and units limit independence. Use only 10 Hz p. Mask all [fault intervals](../pressure-faults/faults.csv) inclusive. No angles. See [known faults](../../tools/known-faults.md). Attachment is estimated. Acoustic data are marks on a device with mixed detection of rapid clicks. No verified caller, second voice, direct arrival, masking, echo, waveform rate, filter delay, drift or travel bound. A and B label recorders. No inference of physical silence or hearing.

## Decision and negatives

Read unique sorted second fields of four-field rows with quoted tag in field three, round binary64 seconds to nearest microsecond ties even, trim to wear. In A, at every mark L ending eight consecutive marks with all seven gaps in [0.30,2] s ([regularity convention](../pressure-clock/README.md)), wait until U=L+30 s. If another mark occurs by U inclusive, cancel. No use of later marks even to require a restart. Count candidates where U is in wear. Primary issue at T=U+10 s to allow clock uncertainty. Displaced control independently replay the same breaks at T=U+130 s to test late alignment within a dive. Ignore intervening clicks for defining either trigger.

For each require uninterrupted pressure in both histories [T−120,T) within wear, including faults as missing, and both click lists within wear over [L−60,L]. Screen possible copies on that closed interval per [T-2509](../known-ascent-plan.md) with both endpoints included here. Reject if a closed 4 ms band among all cross differences within ±3 s contains at least four pairs and at least 20% of the smaller count. These checks do not prove acoustic coverage. Use the same common clock for all inputs. Re-run primary with second tag offset changed by −5 and +5 s, including clicks and pressure, as stresses only.

Depth d(t) is median of ten samples strictly before t (stop at ceil(10 × local seconds), exclusive). At T require d>10 m on each and rise d(T−60)−d(T)>5 m on each, following the minute rise of T-2509. Exclude if either raw trace contains a reading ≤10 m in [T−30,T). Do not require B clicks. Keep first eligible issue per pair in time order, break exact ties by A tag, suppress later issues for less than 900 s from last kept issue across both directions. Count before and after. No eventual duration, future click or pressure enters issuance.

Predict lower ETA first, ETA=60(d(T)−10)/rise in seconds for each. If equal abstain. Alternative picks B first after every qualifying interruption (changes only A-leading forecasts). Also report the opposite A-first rule. Flag if B's latest minute rise exceeds the preceding minute rise and separately whether B was already rising >5 m/min in the minute ending at L for primary. Check ETA order using the 120 s rise instead (unavailable if either nonpositive). Verify selected histories after cutting marks at U for A and L for B and pressure strictly before T, including a cancellation test at U.

## Score and falsification

First arrival is first start of ten consecutive raw samples ≤10 m, all in [T,T+900), independently per tag. This marks a shallow return, not a breath. Require both full intervals in wear, finite and fault-free. Missing follow-up abstains. One arrival beats none, neither abstains, two within 5 s abstain. Record both waits, ETA residuals when available, misses and exclusions. Attribute an A-to-B reversal to B beating projection only if B arrives before its ETA and before A's original ETA. Tabulate the reverse direction as a rival. Check whether a slower A alone could suffice by comparing A's actual wait to B's projected time.

Score fraction of correct orders per date then average dates equally. Compare change vs motion and vs the same gain in the displaced control on common dates. Report date deletions at fixed predictions. A useful exploratory lead needs positive gain overall, after any one date deletion and both clock shifts, a larger gain than displaced on common dates and at least two B reversals beating both ETAs without an earlier B rise at L. Require ≥3 dates with changed calls and ≥2 shared scored control dates, else inconclusive. With support a miss retires this update. Report single counterexamples to a deterministic overtaking rule even if support fails.

This audit can identify impossible or mistimed reversals. Even seven independent informative dates would need all seven favorable for one-sided sign p<.05 (6+ gives 8/128), with chance 0.8^7 ≈21% under an 80% favorable rate, or 0.8^6 ≈26% after dropping one. These are illustrative ceilings on support, not power for the full rule. No listener-stage claim. Recount independently from input locators. Replay from root with Python, NumPy and SciPy via python3 -I experiments/ascent-order/score.py "$D" with clall.txt and S06/ under D.

### Implementation notes, 28 December before scoring

Count the click clock exclusions first, then missing pressure history, copies, shallow history, insufficient rise, repeat, missing outcome, neither, ties. A 120 s diagnostic needs a further second before T−120 for its starting median. If unavailable give no long forecast or acceleration flag, keep the primary issue. Follow-up completeness refers to sample times in the half-open interval. Round only for display. A clock perturbation changes the relative offset throughout. For a late control the pre-L flag is unused. Score gain as B-first accuracy minus motion accuracy.

### After primary scoring, 28 December

The minute projection missed one of 18 orders, 061b at issue 21128.521967 s. Its partner was already rising at L. The two-minute projection also missed it. Before looking more closely, check the rival that the minute average lags a turn already visible at issue. On all scored primary decisions and clock stresses keep the same rows and switch only the projection to the last ten seconds (the clock allowance), ETA = 10(d(T)−10)/(d(T−10)−d(T)), infinity on nonpositive rise. Retain the original choice for two infinities or ties. Report corrections and new errors, without selecting a new rule. On the unique nominal miss show both tracks' changes in depth per ten seconds over [L−60,T] and B's last listed mark age at L (unknown if absent). This can identify a move before the break was observable, not show that an interruption was heard. Also report the best possible gain from correcting every nominal error and its date deletion. No further search over windows.

### Attribution check after the short-motion diagnostic, 28 December

The recount showed B's last known mark at L had age 0.792 ms on the only nominal reversal. [T-429](../../theories/failed/next-click.md) warns of shared picks and drift on 061. Freeze all nominal scored forecasts. For each of A's final eight marks through L, ask whether B lists any mark within ±2 ms of it (the half-width of the original copy band), using only B data up to U. Compare with B marks moved ±5 s and ±10 s. Count distinct matched A marks and the longest consecutive matched suffix, plus the maximum number of cross pairs in any 4 ms band within ±3 s over A's eight, allowing B through U. Separately count B marks in (L,U] and ask if B has its own qualifying break (same seven intervals and 30 s rule) already known by T with its last mark within 5 s of L. Report also the result excluding any nominal forecast with a last-mark coincidence or such a B break, without replacement. This post hoc diagnostic checks a specific source ambiguity. It cannot certify two callers even if no neighbours match. Keep the primary score fixed.
