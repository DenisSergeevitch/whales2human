# T02 · Does A track B's most recent change?

@Oyshoboy with Codex, search 1 of 10. Exploratory reuse. Read prior summaries
including [whole-call matches](../../theories/failed/matched-reply.md),
[second clicks](../../theories/failed/return-at-two.md), open
[#364](https://github.com/DenisSergeevitch/whales2human/pull/364) and
[#47](https://github.com/DenisSergeevitch/whales2human/pull/47) titles.
Before scoring I saw the header and sw106a role frequencies only in the input.
The distinction here is selective tracking of a **change** in B's opening
versus resemblance to its older pace, predicting entry including non-entries.

Use [S19A](../../SOURCES.md#s19a-retagged-deployment) at ledger hash, one
view per development date as in identity_reply.py (106a 114b 119b 061b 078a
085a 090b). Leave spent later dates and 103a unscored. Within Tag and REC,
B is Focal 1 and Whale 1, A Focal 0 and other Whale. These are annotation
roles only. Exclude B histories with equal-count focal matches on sister tags
(all gaps within 2 ms). Count disputed B outcomes separately. No sound path
or independent identity assumed.

Decide at A click two + 100 ms. Require positive first gap, last two focal
starts within 30 s before A, latest within 10 s, both finished before A
with a positive first gap. No other starts from A onset through decision,
no other row's clicks within 2 ms of either A mark through decision.
Require same REC annotations extending at least 2 s past decision for scoring.
This administrative censor is retrospective. Score any focal start in (0,2] s
after decision, including intervening callers. Zero means no mark only.
Audit fixed forecast gain bounds allowing every zero to be a missed start
and every disputed positive to be false. Do not score biological silence.

Cue = (absolute distance from older B first gap minus distance from latest)
divided by 50 ms, clipped to ±1. Expect greater entry probability when
positive. Shared bout activity and B's own cycle could explain this.
Fit logistic ridge (sum natural log losses + 5 times squared slopes,
unpenalized intercept, training z scores) leaving one date out. Predictors
are log elapsed since latest B start and end, log B start interval, log
elapsed/start interval ratio magnitude (absolute log ratio), both B opening
gaps, A first gap, latest B duration, 30 s pre-A focal and nonfocal counts
and count of A's role. Add 0.4 times cue to held-out logits without refitting.
Control replaces A gap in cue only by previous eligible A gap cyclically
within tag and REC (singleton unchanged, diagnostic only).

Run python3 -I experiments/reply-onset/score.py INPUT --details.
Print exclusions, rows, probabilities, outcomes, errors at .5 and date Brier
means. Primary gain = mean across dates of baseline minus augmented Brier.
Require >=100 windows across >=5 dates with both cue signs represented
overall or inconclusive. Retire forecast if gain below .002, no better than
control, fewer than 70% dates improved or any single-date deletion mean
(non-refit) nonpositive. Report deletion range and date dispersion. No valid
independent p test assumed with overlapping training folds and reused whales.
No discovery at family cutoff .005. Even passing leaves biological engagement
open without verified coverage, movement and caller separation.

## Post-score audit

The primary gain .006165 lost to rotation and turned negative without 119b.
The same focal IDN 5151 occurs on the last three dates and row 396 has 54
clicks but only 40 gap columns. As diagnostics only, refit with all three
dates held out together when testing any of them (retain date weighting)
and separately remove windows using any truncated B history. Keep the
original decision regardless of either result.
