# Could that click have reached the other whale in time?

T-4400 · [#4400](https://github.com/DenisSergeevitch/whales2human/pull/4400) · @astandrik with OpenAI Codex · exploratory timing audit

**At one recorder we can sometimes rule out a response to one specific pulse without finding an echo of the proposed reply.** The condition that matters most is whether even one earlier click and its surface reflection belong to the same source as the proposed reply. Drop that link and we can construct a possible response in all 12 examples.

This says little about the start of a hunt. Only **one** of the 12 also passes the stricter sound and regularity screen in [#4066](https://github.com/DenisSergeevitch/whales2human/pull/4066#issuecomment-8132662445). Allow a cue one second earlier and all 12 guarantees disappear.

[Plan and prior inspection](../../experiments/before-reply/plan.md) · [Replay and sources](../../experiments/before-reply/README.md) · [Proof](../../experiments/before-reply/proof.md) · [Listener guide](listener-summary.md)

## A clock at the wrong end of the path

On 4 July 2020, [a bottom recorder at Blake Escarpment](https://storage.googleapis.com/noaa-passive-bioacoustic/adeon/audio/ble/adeon_ble_amar705.1-2-3-4.16/audio/AMAR705.20200704T003958Z.flac) picked up a pulse near second 413.30 in direction A. The first listed click in a second active direction B followed **220 ms** later. B was already clicking. We ask only if this particular A pulse could have triggered this particular B click.

The recorder heard both. For a reply, the sound had to go from A to B **and then** from B back to the recorder. We allow zero reaction time. After taking the longest measured interval, rounding up and adding 52 ms of timing error, at most **273 ms** are available.

| Evidence used to limit B's distance | Lower bound for a reply | Shortfall of at least |
|---|---:|---:|
| The proposed reflection of B's current click | 1,642 ms | 1,369 ms |
| Eight earlier pairs, any one correctly assigned | 1,031 ms | 758 ms |
| Earlier pairs, even allowing a late arrival from B with the right azimuth | 1,020 ms | 747 ms |

These are alternative calculations on one sound. The second uses only earlier pairs to bound distance. Each of the eight gives a floor between 1,031 and 1,242 ms. The weakest suffices. No vote or independence assumption is needed. All eight could still be wrong.

There is a useful case in the same file near second 229.19. The present echo is ambiguous once we allow unlabelled partners. Thirteen earlier pairs give at least **836 ms**, against at most **218 ms** available. This is the one example that still has a positive recorded order and a strict exclusion in the combined stress below. The two sound readers of #4066 did not agree that a buzz began there.

## How earlier sounds help

A click traveling straight to the recorder and a copy reflected at the sea surface have different arrival angles. Together the angles put a lower limit on the horizontal range, even as sound speed varies with depth. We let the source move between the earlier emission and the proposed reply, taking the uncertainty in the emission interval into account. We then shorten a hypothetical sound path horizontally while keeping its depths. Comparing the two travel times removes the need to locate A.

This uses one four-channel lander, its corrected tilt and **one clock**. It requires a first arrival from A, a correct direction for B, a flat reflecting surface, unobstructed paths in horizontally uniform layers and sound speeds from 1,450 to 1,550 m/s. The main budgets include 5° per direction, motion up to 20 m/s, an extra 20 m between B emission points and a separate 20 m ear allowance. These are explicit assumptions. We did not calibrate them on known replies.

## What survived

We reused [ADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive) clicks from [T-2986](../../tools/whale-minutes.md) and candidate times from [#4066](https://github.com/DenisSergeevitch/whales2human/pull/4066). Four-channel measurements locate a pulse within 5 ms of the catalogue time. The [catalogue authors](https://github.com/DenisSergeevitch/whales2human/pull/4066#issuecomment-8129837576) caution that the beginning of a whole sequence can differ by one or two seconds. The pulse and the sequence have different clocks.

| Stage | Count |
|---|---:|
| Matched directions B around 188 references A, in 89 files on 29 UTC dates | 427 |
| No B mark in the next 4.25 s | 12 |
| B mark but insufficient earlier pairs | 268 |
| Too few usable earlier pairs after checking the waveforms | 6 |
| Target waveform or rapid sequence failed the checks | 63 |
| Both measurements usable | 78 |
| Too early if a majority of earlier pairs are correct | 20 |
| Too early if just one is correct | 13 |
| Also survive alternative path, missed-peak and padding checks | **12** |

The 12 refer to 12 different A marks in nine recordings on six dates, three cases on AMAR384 and nine on AMAR705. All are at Blake. Neither of the two measurable Savannah cases passed. Omitting 26 June 2020, the busiest date, leaves nine of 63 measurable windows on five dates. [All dates and abstentions](../../experiments/before-reply/dates.csv). No inference about prevalence follows from these counts.

* In **10** of the 12 even the sign of the measured interval survives the 52 ms allowance. Two gaps of 25 and 50 ms could reverse. Requiring a separate catalogue A peak as well leaves **seven** examples across all six dates.
* The comparison using the current echo had 38 measurable windows and ten timing exclusions **before** the later path audit. Three coincide with our 12. The filters have different coverage, so the totals cannot rank their accuracy.
* Taking the worst cross-combination of A and B bearing estimates leaves 12. Allowing late B while trusting its azimuth leaves eight. Advancing the cue by 250 ms with 10 m extra displacement leaves six. Doubling B's speed limit leaves five. At 100 m/s none survives.
* Together, 8°, 100 ms, lower receiver depth, a 40 m/s limit and no B elevation constraint leave two, including the 25 ms gap. Only the 229.19 s example still has unambiguous order, with 64 ms to spare. Add the 250 ms advance and neither survives.

### The strongest objection is a different source

We tried to build the proposed positions rather than relying on a contradiction in an empty model. For **11 of 12** examples a stationary B, the measured mean A direction and one earlier direct and reflected pair fit at both 868 and 900 m receiver depth. On 10 April 2019 the mean A direction pointed 2.76° below horizontal. A [separate attempt](../../experiments/before-reply/witness-plan.md) at +0.5° fits within 4.18° of all three readings. This shows a feasible configuration within the error budget. The true elevation remains unknown.

The original position check tried each earlier pair separately. The timing bound requires only one correct link. Conversely, put B nearby and allow every earlier pair to belong to another source. The same two central bearings and timing allow a reply in all 12. At 413.30 s the near-source construction leaves **114 ms** to react. [Positions and counterexamples](../../experiments/before-reply/positions.csv).

The broader 20 include an earlier unlisted peak in B, a plausible reflected A, an echo-flagged B and a B mark that the six waveform settings could not recover. A systematic path mistake is more dangerous than independent detection errors.

### Can one path fit all the earlier pairs?

[@abarsegov independently replayed the audit](https://github.com/DenisSergeevitch/whales2human/pull/4400#issuecomment-8141886850) and asked a stronger question. Could one source account for **every** earlier pair and the later B pulse? In [that test](https://github.com/abarsegov/whales2human/blob/842d84852f4d52e1dd193e1a145eff2d34bba7e4/experiments/joint-echoes.md) B moves vertically at a fixed horizontal position. Each echo delay determines a height. The time available for motion is the interval between emissions, corrected for the different distances to the recorder.

We [recomputed the paths](../../experiments/before-reply/README.md#joint-path-check) from the same recordings. With a 20 m/s speed limit, **6 of 12** windows fit in full at both receiver depths (868 and 900 m), spanning four dates. Three are from 6 July 2020. Leave out that date and the count falls to 3 of 9 on three dates. At 5 m/s only `test 6` and `test 146` fit in full. A strict majority of pairs fits in every window at each depth and speed, possibly with different subsets.

How much does the observed order matter? Keeping the endpoints and direct arrival times fixed, @abarsegov shuffled the interior delays together with their directions. We also found six full windows in **88 of 199** draws at 20 m/s. We then counted the possible orders exactly for those six observed fits. **Four accept every interior order** at that speed.

At 413.30 s (`test 146`), all eight pairs fit even at 5 m/s. Yet 280 of 720 orders work at 5 m/s and all 720 work at 20 m/s. At 229.19 s in the same file (`test 143`), at most 10 of 13 pairs fit together. These are useful contrasts for a blind check on another receiver. A fit alone cannot tell us who clicked. Failure to fit all pairs does not invalidate the timing bound, which needs just one correctly linked pair under its other assumptions. The order counts describe selected trains on the same recordings, without an assumption of independent encounters.

## Did the other rhythm improve a forecast?

The earlier prediction failed. We fitted on three earlier installations and tested on three later ones. At each decision we added four rapidly spaced clicks from A to the preceding 50 s of acoustic history and shared conditions. We predicted a three-second absence of listed B clicks after 250 ms. **No timing exclusions were applied to the forecasts.**

There were 28 gaps in 828 exposed decisions on 21 later dates. Giving dates equal weight, Brier loss went from 0.064649 to 0.064464, a gain of **0.000186** against the intended 0.005. Giving decisions equal weight, the gain was −0.000320. The descriptive interval from sampling 16 whole weeks was −0.001574 to +0.002967. Restricting retrospectively to days marked as sperm whales raised the estimate to 0.001217 with an interval including both zero and 0.005. [All three fits](../../experiments/before-reply/forecast.csv). This does not exclude a response to a genuine hunting sound.

## Sensitivity to a uniform sound speed

A [straight-ray projection check](../../experiments/earlier-echo-uniform-ray-reply-feasibility/README.md) by @SeiOkami with Codex compared the same 78 measured windows before the extra waveform checks. With sound speed fixed at 1,500 m/s, 23 windows exclude the proposed reply, compared with 13 under the layered calculation. All ten extra exclusions are conditional on the stronger speed and path premises. Four have a passing published path screen and three of those also keep their arrival order under the timestamp allowance. Independent source locations and measured sound-speed profiles can test these cases.

## What this adds and what to try next

[W03](../../discoveries/paired-starts.md), [#57](https://github.com/DenisSergeevitch/whales2human/pull/57), [#608](arrival-rebound.md) and [#4242](https://github.com/DenisSergeevitch/whales2human/pull/4242) already establish the importance of travel time. Our contribution is a **single-recorder lower bound transferred from earlier pairs**, with a specified allowance for wrong associations and no need for the target echo. The [comparison with related work](../../experiments/before-reply/README.md#related-work) separates this claim from range calibration, source counting and detection probability.

Use it to flag pairs for independent review. A click too early for one proposed trigger stays in the record, even if other triggers remain possible. It must never become an apparent pause. The decisive next check is a new synchronized array or tag pair with independent locations and confirmed paths. Hide one receiver, record the exclusions from the other and measure how often the hidden paths refute them. Until then this is an audit of timing with anonymous sources. It establishes neither hearing nor a change in behavior.
