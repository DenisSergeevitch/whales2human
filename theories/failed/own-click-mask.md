# T-new · A click hidden under the listener's own click is not a usable natural experiment in S19A

Stage 5 · Cause · exploratory · 26 December 2026 · owner: the contributor (handle added at submission) with Claude Opus 5.5 (Claude Code) · PR: not yet opened · [plan, committed before the score](../../experiments/cause-own-click-mask/plan.md) · [output](../../experiments/cause-own-click-mask/score.txt) · [independent recount](../../experiments/cause-own-click-mask/check.txt) · [widened recount after review](../../experiments/cause-own-click-mask/check2.txt) · [post hoc checks](../../experiments/cause-own-click-mask/posthoc.txt) · [replay](../../experiments/cause-own-click-mask/README.md)

**This natural experiment does not work on the S19A tag table.** We wanted something that hides part of a call from one listener by accident. When another whale's coda overlaps the tag wearer's own coda, some of its clicks land within 20 ms of one of the wearer's own clicks. The wearer probably cannot hear a click that arrives together with its own much louder click. Whether that happens depends on millisecond timing, so it could act like a coin toss. On 673 overlaps from 14 dates, the power bound fails clearly. Balance fails by the planned rule, though a check after review shows it is weaker than that rule says. The count check passes only because of how the table was annotated:

| Check fixed in the plan | Result | Verdict |
| --- | --- | --- |
| A1 · Collisions in the table occur as often as the timing implies | 331 collided overlaps against 335.9 expected from shifting the other coda by 25 to 100 ms. Ratio 0.985 (date-bootstrap 95% interval 0.863 to 1.171) | passes, but see below |
| A2 · Collided and clean overlaps are alike once the expected collision chance is equal | Collided overlaps have 1.02 more clicks in the other coda (p = .0002). They share the wearer's coda type 12.7 points less often (p = .005) | **fails by the planned rule**, but see the review note below: with whole dates resampled, the type gap's interval includes zero |
| F · Is there anything to remove? | The wearer copies the other coda's type in 10.7% of eligible cases, against 8.2% for unrelated codas of the same tag: excess +2.5 points (+0.9 to +6.1). The smallest effect this sample could detect is 15.3 points | **too weak**, by a factor of about 6 |

The outcome was scored as planned but cannot be read. After a collision the wearer copied the other type 21 times in 166, against 9 in 115 without one. The stratified difference is +4.9 points (−11.2 to +11.7, one-sided p = .88). Hearing predicts a fall, but the interval is wide on both sides, and with a 30 ms window the point estimate is −1.2. So the data show no fall. They do not show a rise either. **Stage 5 `found` is not passed. The progress bar does not move.**

## Why A1 passing is not reassuring

The total count matches only because two errors cancel. Mark pairs under 1 ms apart are 7.1 times as common as timing implies (192 against 26.9). Pairs 1 to 5 ms apart reach only 0.39 of the expected number, and 5 to 10 ms only 0.61. A clean listing would have about the expected number in every band. Count only marks 1 to 20 ms apart, or drop the 152 overlaps that hold a mark under 1 ms, and the ratio falls to 0.709 (0.606 to 0.860) or 0.676 (0.579 to 0.854). Both fail. This repeats, for wearer-versus-other pairs, what [T-2524](../current/second-voice.md) found over all 965 overlapping pairs: when two clicks nearly coincide, the annotators often entered one click in both rows. In this table a "collision" is therefore partly a property of annotation, not of what the whale heard. Gaps that look like a dropped click, lying near a wearer click, were not more common than expected (78 against 84.8).

## Why A2 fails

The click-count imbalance is partly an artefact of our coarse five bands of expected collision chance. With 20 bands it shrinks to +0.72 clicks (p = .015). Adjusting for that chance and the date by regression gives +0.53 (−0.02 to +1.07). The type imbalance stays with 10 bands (−0.126, p = .0014), 20 bands (−0.119, p = .0044) and regression (−0.133, −0.215 to −0.016). These checks were chosen after the score. Given the same chance of a collision, overlaps where the other whale used the wearer's own type collide less often. We do not know why. The timing of the two click trains may depend on their types, or shared marks may be entered differently for like and unlike rhythms. Either way the phase of a collision is not as good as a coin toss with respect to the very property the outcome measures. **Post hoc after review.** The planned A2 permutation shuffles collision labels among the cases of one date, as if they were independent. Cases of one date share wearer clicks and bouts, and 2 March 2015 alone holds 263 of the 673. A date-clustered interval for the type gap ([check2.txt](../../experiments/cause-own-click-mask/check2.txt), whole dates resampled) is −12.7 points (−22.6 to +1.5). It **includes zero**. The type gap also fades without 2 March 2015 (−12.0, planned p = .053) and is absent on the later dates (−0.4). So A2 fails by the letter of the plan, but the evidence that the instrument is unbalanced is weaker than the planned p suggests, and it sits mostly in the early dates. The verdict rests on A1's composition and on F below, not on A2 alone. The placebo points the same way as the A2 gap. The wearer's type, chosen before any collision when the wearer started first, matches the other type 14.6 points less often after a collision (−26.8 to +9.7). This is inside the planned limit, but it has the same sign and size as the A2 gap.

## Why F is decisive even if A1 and A2 were repaired

Suppose a collision hid the other coda completely. The most it could take away is the whole copying excess, +2.5 points. Detecting that at 80% power would need about 10,400 eligible cases, 37 times this sample. That figure is computed in the post hoc file. [T-15](count-copy.md) and the open [#317](https://github.com/DenisSergeevitch/whales2human/pull/317) had already found copying weak beyond the wearer's own history. This study shows that weakness also closes the natural-experiment route for type copying.

## Units, overlap and coverage

- A case is one non-wearer coda (`Focal` 0) that overlaps a wearer coda (`Focal` 1) in one recording. There are 673 cases on 20 tags and 14 dates. sw133b has no `Focal` and is left out (157 rows). No coda was a duplicate or echo listing by the plan's rule (0 excluded).
- The same calls can appear on two tags of one day, then with a different wearer as listener. Every interval resamples whole dates. With one tag per date (585 cases) every verdict is the same.
- One date, 2 March 2015 (sw061b), holds 263 cases. Without it, A2 still fails on click count (p = .005), but the type gap is no longer below the limit (p = .053). F gives 20.7 against an excess of 3.7 points.
- The development dates are the 7 before 2015-04-01. The later dates are the 7 from 2015-04-01 on, including 2016-04-24 (sw115b, 2 cases), which the S01 dialogue file lacks. Both sets were read by earlier studies.
- The plan's pre-count of 674 counted wearer-and-other coda *pairs*. A case is one other coda, and one other coda overlapped two wearer codas, so there are 673 cases with nothing excluded.
- The development dates (before 2015-04-01, 538 cases) fail A2. The later dates (135 cases) pass A2, but they hold only 72 eligible cases: 7 of 51 copies after a collision and 2 of 21 without. That is far too few to test the outcome. Their detectable effect is 32 points.
- Only one table is used, so no clock offset between tables is involved. Wearer and other clicks come from the same tag clock.
- Rows with no wearer coda in the 10 s after the overlap (38 eligible cases) are counted as abstentions, not as "no copy". The table is a partial annotation, and silence is not inferred.

## Sensitivity (all in the output file)

With a 10 ms window, A1 and A2 pass (min p = .070), F is too weak (MDE 16.1 points against 2.5), and the outcome is +2.6 points (−11.3 to +12.5). With a 30 ms window, A2 fails. Neither changes the verdict. The 10 ms window is not a rescue: F alone rules out the test.

## Limits found in review

- The 20 ms window is a guess at how long a whale's own click masks its hearing, not a measured masking time. The 1 to 5 ms band, where masking is most certain, is exactly the band the annotation empties (0.39 of expected).
- A rigid shift of 25 to 100 ms can move the other coda partly off the wearer's coda, so p̂ is only roughly conditional on the overlap.
- With one tag per date, the same physical coda can still appear on two tags of one day under different wearers (585 of 673 cases remain).
- Movement, depth and caller identity were not tested as rivals. The only rivals probed are annotation (A1 splits) and type-dependent timing (A2).
- The widened recount puts the probability boundary p̂ = 0.4 into the lower band; the scorer puts it into the upper band. With the 10 ms window this moves three A2 differences in the third decimal (click count +0.620 against +0.624). The primary numbers match exactly.

## What this does not show

It does not show that whales ignore overlapping clicks, or that copying is not heard. It shows that this instrument cannot answer the question on this table. Assumption 3 (a collision acts only through hearing) was never testable here. Masking itself is assumed from the loudness of a whale's own click, not measured.

## What would reopen it

Audio from two tags of one group, where a collision can be measured on the waveform instead of from listed marks. An outcome with a much larger association than type copying, so that removing it is detectable. Several thousand overlaps.

## Closest work

[T-2524](../current/second-voice.md) (shared marks in overlaps, all pairs). [T-451](../current/click-avoidance.md) and [T-2655](near-collision.md) (no dodge of near-coincident clicks). [T-15](count-copy.md) and [#317](https://github.com/DenisSergeevitch/whales2human/pull/317) (copying weak). Open [#3272](https://github.com/DenisSergeevitch/whales2human/pull/3272) is a different natural experiment on four tag pairs: a call missing from the listener's tag. Open [#3183](https://github.com/DenisSergeevitch/whales2human/pull/3183) concerns coda starts that nearly coincide, not clicks hidden under clicks. All of these use the same S19A recordings or overlapping ones. This study adds no independent observations.

Data: [S19A](../../SOURCES.md#s19a-retagged-deployment), Assayag, Gero, Paradise and Diamant (2026), field recordings by the Dominica Sperm Whale Project, retagged table SHA-256 `17b37605…`.
