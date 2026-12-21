# T-567 · Does a quicker opening predict banking while turning?

**Inconclusive.** A faster three-click opening was supposed to predict more overlap between two kinds of movement by the whale carrying the recorder. Adding tempo raised forecast error by **3.13%** across seven development dates. Only three groups met our minimum of four. On one separate date error fell **4.92%**, but the same cue also helped predict movement that had already happened.

[Plan before scoring](../../experiments/bank-turn-plan.md) · [Replay](../../experiments/README.md#banking-while-turning) · @Oyshoboy with OpenAI Codex in [#567](https://github.com/DenisSergeevitch/whales2human/pull/567). All dates are reused. This exploratory comparison shares the [T-336 openings](../failed/three-click-pitch.md) and measures a different outcome. Earlier studies examined [roll](https://github.com/DenisSergeevitch/whales2human/pull/31), [rhythm changes](https://github.com/DenisSergeevitch/whales2human/pull/32), [sustained banks](https://github.com/DenisSergeevitch/whales2human/pull/525), [pulse shifts](https://github.com/DenisSergeevitch/whales2human/pull/536) and [net rotation](https://github.com/DenisSergeevitch/whales2human/pull/551).

## How much did the movements overlap?

A whale might twist about its long axis, then change course. Another could do both together. For each of eight half seconds we measured absolute rotation around the forward axis and around the local axis for horizontal turning. Sum the smaller angles and divide by the sum of the larger ones. Equal simultaneous rotations score one, completely separate movements score zero. Doubling all angles leaves the score unchanged. Tiny noisy movements can also score highly. This measures balance and timing at half-second resolution, without requiring a particular direction, sustained tilt or actual displacement.

From [Jacobs et al. S06 v2](../../SOURCES.md#s06-depth-and-posture), use the shortest three-dimensional rotation between consecutive endpoints. Project it onto the forward axis at the halfway orientation and onto world vertical after removing its forward component and normalizing. For pure heading change the latter discounts steep pitch. Heading becomes poorly determined near vertical. Following [#429](https://github.com/DenisSergeevitch/whales2human/pull/429) and [#453](https://github.com/DenisSergeevitch/whales2human/pull/453), rotate whale-frame vectors into world coordinates with intrinsic ZYX (head, negative pitch, roll). On **all eight tags** this gave lower directional dispersion (one minus mean unit-vector length, sampled each second) for both Aw and Mw than using positive pitch. Aw dispersion rounded to zero, consistent with the construction of these processed angles. Mw ranged from 0.00023 to 0.15116 versus 0.34455 to 0.60091. This checks conventions only. Attachment changes, smoothing and uncertain tag alignment remain possible.

## Which openings counted?

[Assayag et al. S19A](../../SOURCES.md#s19a-retagged-deployment) supply annotated arrivals from Dominica Sperm Whale Project recordings. Take Focal 0, IDN 0, local Whale >1 as a potential other source. Use the first three clicks on the wearer's recorder and issue at ceil(10 × onset seconds) + 10 ticks. Forecast from that sample through 40 ticks later. Exclude competing annotated clicks from 0.1 s before onset through issue. Require both intervals 20–600 ms and total ≤1 s. The inherited screen requires finite data from 320 ticks before issue through 100 after, with release and end buffers. Keep decisions at least ten seconds apart on one recorder per date. This retrospective coverage screen and the annotated boundaries limit live use.

| Stage | Starts | Role out | Prefix out | Competing | Coverage out | Too close | Kept | REC labels |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Development | 2462 | 955 | 21 | 779 | 15 | 350 | 342 | 65 |
| 12 April 2016 | 134 | 47 | 11 | 27 | 0 | 23 | 26 | 7 |

All 342 had matching local role and clean marks in [Sharma et al. S01](../../SOURCES.md#s01-dominica-dialogues) within 1 ms on onset and each gap. No additional conflict exclusions. No such check exists for 103a. The 368 openings use 1,104 click marks. Recording labels do not establish separate encounters. No spent F04 dates entered.

The [T-336 audits](../../experiments/three_click_pitch.py) found 266 four-gap matches within 2 ms per gap at dominant whole-second tag offsets versus two in the surrounding 20 bins per pair. Only seven accepted openings had a unique clean complementary focal mark, five on 090a. Their date-average errors fell from 0.028761 to 0.027197. For the 230 development openings with pulse spacing over 0.10 ms from the earlier wearer reference the errors were 0.018565 and 0.018557. Even 55 of 885 checkable wearer rows passed that contrast. These retrospective checks cannot resolve disputed identities, echoes or unmarked overlap. Timing is local to the tag, with no correction to emission time or travel to the animal. Direct paths and hearing are unverified.

## How the forecast fared

Use the wearer's recent pitch oscillation, posture changes, depth, vertical speeds, shallow time and marked activity counts over up to 20 seconds plus overlap and both angular totals in each of two preceding four-second blocks. Both ridge fits use only training means and scales with slope penalty 10. Add only minus log₂ of opening seconds. The full development coefficient was +0.01434 per training SD. Hold out whole dates, combining 078a, 085a and 090a because 5151 could occur on both sides of the exchange. Average squared errors within date then equally over dates. Train on all seven for 103a.

| Tag | Calls | History | With tempo | Helped |
| --- | ---: | ---: | ---: | ---: |
| 106a | 5 | 0.018728 | 0.021803 | 1 |
| 114b | 6 | 0.004255 | 0.005425 | 1 |
| 119a | 13 | 0.027874 | 0.028810 | 5 |
| 061b | 193 | 0.027214 | 0.026797 | 96 |
| 078a | 25 | 0.021315 | 0.021244 | 12 |
| 085a | 43 | 0.016845 | 0.016610 | 27 |
| 090a | 57 | 0.021904 | 0.021771 | 36 |
| Seven dates | 342 | 0.019734 | 0.020351 | 178 |
| 103a | 26 | 0.016490 | 0.015678 | 14 |

Repeating the latest overlap scored 0.027629 and 0.019808 respectively. All groups cleared the cue SD minimum of 0.25, but 106a and 114b missed ten cases. Even the favorable 103a result cannot satisfy the joint rule requiring ≥2% gain in each stage and all guards.

- Flipping group loss differences gave 29/32 results at least as favorable. Rotating tempo within date and refitting gave 842/999. Neither cleared 0.05. These comparisons preserve grouping but assume exchangeability or circular timing. Removing each group and refitting raised error with tempo by 0.78–11.08%, worst without 061b.
- Move issue back 51 ticks. All historical inputs then end at least five seconds before onset and the outcome ends at ceil(10 × onset) − 1, strictly before the call. The later tempo worsened this forecast by 3.75% in development and improved it by 3.99% on 103a. A shared activity phase could explain much of the apparent benefit.
- Rotate the target's turning components by two seconds within each window. Gains were −1.09% and +2.35%. Reversing the pitch convention gave +0.20% and +0.89%. Neither comparison supports reliable timing specificity.
- On 090a, paired S19A lines 2150 and 2152 had nearly identical fast openings (~88 ms). Tempo raised the first prediction from 0.410 to 0.420 against 0.363, and the second from 0.390 to 0.398 against 0.574. One miss and one improvement just ten seconds apart.
- After seeing 103a, dropping any one REC label left gains of 3.23–7.04%, any one row 3.23–7.16%. All seven labels still represent one date. The [second calculation](../../experiments/check_bank_turn.py) shares selection and earlier T-336 features, independently reconstructs rotations by matrices and refits by augmented least squares. All 368 outcomes and both predictions agreed within 1e−10.

Keep the question open for new independently localized pairs with verified tag orientation. Freeze the same rule and compare against pre-arrival movement in at least four adequately sampled groups and a separate date. More analyses of these eight dates cannot supply those encounters.
