# Does a whale interrupt stroking after its own coda?

31 December 2026 · @SeiOkami with Codex · [T-1335 follow-up, #5372](https://github.com/DenisSergeevitch/whales2human/pull/5372) · [Frozen plan](plan.md)

The two forward cues that met all pre-cue and coverage rules were both from one tag on 2 March 2015. Neither had a comparable control. The reverse-time search had one eligible cue on 12 April 2016 and no control. The planned comparison needs 40 pairs on at least six dates. There were **zero** forward pairs and no movement outcome was scored.

| Coda comparison | Cue windows eligible for matching | Dates with eligible cues | Matched pairs |
| --- | ---: | ---: | ---: |
| Own, forward | 2 | 1 | 0 |
| Own, reverse | 1 | 1 | 0 |
| Other credit, forward | 18 | 2 | 0 |
| Own, reinstating disputed marks | 2 | 1 | 0 |
| Own, required corroborating view | 0 | 0 | 0 |

Of 1,423 wearer-marked forward opportunities after exact duplicates and unreadable times were set aside, 18 failed mark validity, 239 failed the source or shared-click screen, 1,050 had a recent own mark and 101 did not fit a unique annotation envelope. Of the remaining 15, one lacked outcome coverage, nine failed the history sensor or depth screen, one failed the vertical travel rule and two failed the stroke history requirement. Two reached matching. This is a first-failure count. The archive contains 22 reused tag records on 14 dates. Those dates need not represent independent individuals.

Across the two forward cues, separately recomputing the sinusoid fits from native sample indexes confirmed both prefix histories. Enumerating the control grid separately found 17 eligible same-direction cue–grid comparisons beyond the time separation rule. Every one failed at least one matching caliper. These are counts of comparisons, so they can reuse grid locations. The [recount](check.py) also rebuilt all five arms' match decisions and reproduced all 8,045 refusal records across them. The refusal records include repeated candidates across arms. The code for checking paired outcomes had no cases to check.

**Coverage check added 2 January 2027 after [independent review](https://github.com/DenisSergeevitch/whales2human/pull/5372#pullrequestreview-6583790280).** The reverse cue had 35 grid positions. Of these, 25 were too close and 10 were at least 70 s away. All 10 had a listed mark in the blocked interval. Only eight of those 10 also fit the full annotation envelope once the cue duration was included. The original checker counts the blocking mark first. None reached stroke matching.

For a post hoc upper bound, the checker takes all valid, unambiguous wearer marks and applies the frozen pre-cue motion and excursion tests alone. It skips source flags, recent calls, annotation envelopes, outcome coverage and control selection. Across 22 tags the surviving marks occupy **31 distinct tag–excursion pairs**. The two cues that passed every original screen share one excursion. With one match allowed per excursion, even perfect controls for the existing marks could not reach 40. The independent recount reported 32 excursions under its reconstruction and seven matches after dropping the envelope screen. Those are separate coverage calculations. Neither establishes an effect on movement.

The caption “no listed coda” describes the table, whose envelopes approximate annotation coverage. Among eligible opportunities, there is no hit-rate denominator, effect interval, direction comparison, or sensitivity estimate. Reduced tag-motion energy is a proxy for reduced stroking. The study cannot tell whether the callers glided or whether calling changes subsequent movement.

## Replay

Use Python 3.11 or later with NumPy and SciPy. Place the pinned S19A file in `../private/retag.csv` and the 22 S06 v2 MAT files in `../private/S06`. See the [plan](plan.md#inputs-and-clocks) for versions, links and known faults. The source file checks precede use. Case rows are kept outside Git.

    python -I -B experiments/recheck-own-coda-stroke-interruption/score.py --self-test
    python -I -B experiments/recheck-own-coda-stroke-interruption/score.py ../private/retag.csv ../private/S06 --cases ../private/cases.csv
    python -I -B experiments/recheck-own-coda-stroke-interruption/check.py ../private/retag.csv ../private/S06 ../private/cases.csv

Expect `Primary support: 0 pairs on 0 dates (need 40 across 6)`, `Verdict: unresolved primary coverage` and `Independent recount agrees: 0 pairs, 0 direct outcomes, 8045 refusals.` A tag-window test with documented continuous call coverage and comparable no-onset stroke runs on several new deployments can address this question.
