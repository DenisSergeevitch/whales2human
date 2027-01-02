# T02 · Two caller credits and no paired clock history

2026-12-31 · @SeiOkami with OpenAI Codex · [#5302](https://github.com/DenisSergeevitch/whales2human/pull/5302) · [Plan](plan.md)

**The clock comparison had no estimate.** The two tags both claimed 48 acoustically linked codas. There were 96 receiver nominations because either wearer could be the receiver. None had the two earlier, clean paired marks credited to that receiver that the three clocks needed. The independent recount found that none had even one in the exact pair of recorder sections, at any time among the retained links. A longer history window within those sections cannot supply the missing anchor.

| Date | Clean linked codas | Dual-credit codas | Receiver nominations | With one eligible earlier receiver anchor | Issued |
| --- | ---: | ---: | ---: | ---: | ---: |
| 29 April 2014 | 91 | 37 | 74 | 0 | 0 |
| 31 March 2015 | 193 | 5 | 10 | 0 | 0 |
| 1 April 2015 | 61 | 6 | 12 | 0 | 0 |
| Total | 345 | 48 | 96 | 0 | 0 |

The timing-only inventory found 73, 140 and 44 links with some two-landmark history before imposing the receiver's identity. The clean-link and dual-credit counts here use #3074 and the frozen quality screen. The 51 dual credits reported under earlier matching and credit checks used a different admissible set. For [#3977](https://github.com/DenisSergeevitch/whales2human/pull/3977), 43 of 51 dual credits occurred in sections where local labels gave every coda to the wearer. Here even allowing any time in the exact paired sections still gives no clean, paired, complementary anchor for either candidate receiver. That last check is a coverage diagnosis made after the primary run and includes marks later than the cue. Neither future marks nor a favorable source allocation enter a forecast.

The proposed target was the next clean linked start credited to the same receiver on both views. The personal clock would use the pace of the receiver's two previous marks. The competing clock would reset at the cue's last marked click if the cue were credited to the other whale. A third clock would reset at the cue onset regardless of caller. All would predict the same next start under a given source interpretation. No nomination reached the target gate, so there are no absolute errors, ranking changes, allocation bounds or observed response times to report. The 10 ms timing margin likewise issued zero. Recorder substitution, one-target weighting and the strict intervening-mark comparison have no scored cases. The group and omission comparisons are unestimable.

## Recount

From the repository root, use the pinned S19A retag export of Assayag, Gero, Paradise and Diamant, based on Dominica Sperm Whale Project recordings. The [input record and terms](../../SOURCES.md#s19a-retagged-deployment) give its revision; the plan gives all hashes. The Git objects for the published link inventory, shared-click list and frozen plan must be available locally. Keep the source and both locator ledgers private.

```sh
python -I -X utf8 experiments/recheck-double-credit-next-start-clock/score.py --retag ../private/retag.csv --cases ../private/52-clock-cases.json
python -I -X utf8 experiments/recheck-double-credit-next-start-clock/check.py --retag ../private/retag.csv --cases ../private/52-clock-cases.json
```

The scorer prints `primary coverage X/directions/119/090+091=(0, 0, 0, 0); no estimate`. The independent checker rebuilds the joins, eligibility and outcome rules from source locators using rational seconds and verifies both margins. It prints `Independent recount PASS: 96 nominated directions, 0 scored directions` and `any_same_section anchor counts: [(0, 96)]`. There are no issued real prefixes to test for future-input dependence. The scorer's synthetic controls distinguish coincident and divergent clock predictions and reject pooling incompatible source assignments. The checker separately validates the joint allocation bound against exhaustive synthetic assignments.

The result applies to one pinned annotation cohort and three reused encounter dates. Sections and credits may reflect annotation practice. Missing credit or marks cannot establish the absence of calls, a recipient's response, or a difference between clocks. A new comparison needs continuous paired recordings with independent caller assignment through the history, cue and target. Before predicting, inventory those histories in both receiving directions and reserve fresh encounters.
