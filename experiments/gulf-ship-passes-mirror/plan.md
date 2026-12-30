# Does the Gulf ship-passage mirror compare the same passages?

2026-12-29 · T-2706 · @SeiOkami with OpenAI Codex

## Question

[T-2706](../../theories/failed/ship-passes.md) reports 0.8% fewer detected sperm-whale clicks 45–105 minutes after 757 AIS passages, versus 2.7% fewer in the same window before 775 passages. Each direction requires detected clicks in the opposite hour. The same-passage comparison in the earlier study uses the 35 minutes around closest approach. Here we ask how much changing passage membership shifts the negative control for the longer horizon.

Write the contrast as after loss minus before loss. An apparent asymmetry driven by membership should shrink after matching passages. A directional loss in detections that also occurs among passages eligible in both directions should leave a positive paired contrast. Ship noise and whale behavior can each change detection counts. Individual callers, receivers and received noise are unavailable. Closest approach is the time reference. Pairing requires later information, so this is a retrospective diagnostic and cannot estimate the incidence of whales going quiet.

## Frozen input and eligibility

Use only the parent [derived rows](../ship-passes/results/rows.csv) at commit `17a427defdd6b1d084c02b253203027dbef7eb91`, Git blob `710aca247e4539ff1822c58d43e996a1984c9943`, SHA-256 `c081b667b1fd91f31209f56d4b1f687256a60271d04ce5fa19939108735ce115`. The six reused series are MC-2015, MC-2016, N-2015, S-2015, W-2015 and S-2016. Their input terms are in [S397G](../../SOURCES.md#s397g-gulf-click-classes), [S2706L](../../SOURCES.md#s2706l-sperm-whale-clicks-per-minute-in-the-gulf-of-mexico) and [S2706A](../../SOURCES.md#s2706a-ship-tracks-of-the-gulf-of-mexico). Use the already computed all-click counts, including the parent's coverage and control selection. The S397G class-flag fault does not affect these fields. The parent counts and rounded scores were known. All rows are retrospective and no new dates are used.

Keep every row. The key is recording and UTC closest-approach bin, with one row at most per direction. Require keys to agree on the week when paired, exactly 757 after and 775 before rows, known recording IDs and nonnegative finite counts. Verify the week as whole seven-day periods from 1970-01-01 UTC. Report unique passages, common and one-sided counts and weeks overall and per recording. Abort on a failed input check, an empty paired sample or an aggregate expected denominator of zero. A missing directional row marks an unavailable comparison.

## Calculation

Let O and E be the exported observed and expected clicks per five minutes. Compute loss as 1 − sum(O)/sum(E). Let D be the after-minus-before loss on all rows, and C the same contrast on only passages with both directions. The primary score is D − C, the change from directional membership. On the paired rows compute P as the sum of after-minus-before (E − O), divided by the sum of the mean of the two directional E values for each pair. This uses a shared expected-count denominator. Report C − P as the contribution from different directional normalization, and check D = (D − C) + (C − P) + P.

Draw the sorted distinct input weeks with replacement, as many draws per replicate as weeks. Keep all recorders and directions together within each drawn week. Use 4,000 replicates with Python `random.Random(54).choices`. Sort valid draws and report the endpoints at zero-based indexes floor(0.025n) and ceil(0.975n) − 1. Report invalid draws and omit intervals if fewer than 3,800 are valid. Report D, C and P and both contributions, with the same scores after removing each recording and the week containing the most combined directional rows (earliest on ties). Treat membership as materially influential if the 95% interval for D − C lies wholly above +0.02 or below −0.02, comparable to the published gap. If it lies wholly inside [−0.02,+0.02], call the contrast stable to this check. Otherwise report uncertainty. End after the recount.

Replay with `python -I experiments/gulf-ship-passes-mirror/score.py` and `python -I experiments/gulf-ship-passes-mirror/check.py` from the repository root. Independently check counts and the point decomposition using SQLite sums of the CSV's four-decimal counts represented as integers.
