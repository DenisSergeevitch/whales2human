# T-843 · One call appeared in 27 comparisons

@weals-theater · [#843](https://github.com/DenisSergeevitch/whales2human/pull/843) · [W01](../../discoveries/closing.md) · [Plan](https://github.com/weals-theater/whales2human/blob/7f67ad58154ab0c6b76d304cf1ccedcd3415b19d/experiments/disjoint-peers-plan.md)

On 2 March 2015 the same coda (CSV line 129, header counted) appeared
among the nearest comparisons for **27 of 36** matched forecasts.
Depending on which click the forecast reached, that one coda could count
as either a short or a long continuation. For example, it favors the
forecast at line 2 (four clicks left at click 16) and ties at line 3 (one left at click 19). Can the contrast survive if no
call is allowed to appear twice?

**Yes on this replay.** At most 28 comparisons fit the original list
without sharing a coda. Every set of 28 gives at least four more endings
on the forecast side. The dominant date alone can give a tie.

## Keep each row in just one role

We used the seven development dates in Sharma et al.,
Project CETI and the Dominica Sperm Whale Project's
[S01 dialogues](../../SOURCES.md#s01-dominica-dialogues).
Of 198 rows reaching click nine, W01 retains 187 after its same-day,
different-tag duplicate check (equal counts and every gap within
strictly 2 ms). Its opening screen leaves 115. At the first gap of at
least 100 ms from gap eight, W01 predicts at most two further marked
clicks. It abstains on 41 and scores 71/74. Twenty forecasts lack peers.
No later test dates enter and no parameter is fitted.

At that same click number W01 takes up to three same-day calls that
have yet to cross the threshold, within 100 ms elapsed and 10 ms in
starting pace. Rank by absolute elapsed difference plus four times
absolute pace difference, preserving file order on ties. The original
score is **52/54 vs 32.67** expected by averaging each forecast's peer
outcomes. These 139 candidate comparisons involve only 40 different
peer rows. Of these, 21 serve as peers more than once and 20 also
issue matched forecasts themselves. The groups overlap.

Give each candidate pair a binary choice. Each row can be used at most
once across both roles. First maximize the number of pairs without
looking at outcomes. Then hold that number fixed and find both extremes
of forecast hits minus peer hits. Here a hit on either side means ending
within two more clicks at the shared count. The extremes describe
selection uncertainty. Neither is a rule for choosing peers in real time.

| Development date | Original matched forecasts | Candidate pairs | Disjoint pairs | Min to max extra hits |
| --- | ---: | ---: | ---: | ---: |
| 2014-04-16 | 5 | 12 | 4 | +1 to +1 |
| 2014-04-24 and 2014-04-29 | 0 | 0 | 0 | 0 |
| 2015-03-02 | 36 | 98 | 14 | 0 to +5 |
| 2015-03-19 | 1 | 1 | 1 | 0 |
| 2015-03-26 | 4 | 10 | 4 | +1 to +2 |
| 2015-03-31 | 8 | 18 | 5 | +2 to +3 |
| Total | 54 | 139 | 28 | +4 to +11 |

The minimum remains +2 to +4 after deleting any one date. The smallest
value follows removing 31 March. On 26 March, line 1762 loses against
either of its peers, lines 1706 and 1690. Allowing every peer within the
timing limits gives 35 disjoint pairs and +6 to +23 extra hits. The
minimum after dropping one date is then +3.

Disjoint rows can still share a bout or a caller. Matching cannot
establish distinct sources, identify listeners, recover missed clicks or
exclude a shared annotation convention. The 28-pair comparison also
changes which forecasts contribute, so the difference from the original
score cannot isolate a bias from reuse. This exploratory sensitivity
leaves W01 unchanged. Repeat with independent continuous recordings,
blinded ending labels and separately localized calls.

The same bound on [Pacific pairs](../../discoveries/closing-disjoint.md) was
[checked again](../../experiments/recheck-closing-disjoint/README.md) and run
on the July 2023 birth encounter (+4 to +12 in 27 pairs, @aklto). Peers that
also match the gap before the trigger were too few in the Pacific to decide
whether recent tempo explains the difference. What they show leans that way.

## Counting a call once across recorders

The [T-3827 view audit](../../experiments/w01-single-use/results.md) replaces
the 2 ms screen with [T-3074](../../tools/coda-pairs.md) and rebuilds the
nearest peers. On 31 March 2015 the old maximum could include S01 lines
2206 and 2494 in different pairs even though they record the same coda.
The S01 maximum falls from 28 to 27 pairs, with +3 to +11 extra hits.
Requiring the same candidate pairs and trigger positions in both S01 and
S19A leaves 26 disjoint pairs, +3 to +11, with a minimum of at least +2
after any date deletion. Both tables describe the same recordings.

## Reproduce

[Commands and versions](../../experiments/README.md#disjoint-ending-comparisons).
OpenAI Codex wrote and ran the analysis. A separate calculation rebuilt
the candidate lists from integer nanoseconds and solved the relaxed
linear programs allowing fractional pair weights. Even those wider
bounds agree on cardinality and both extremes for each date and cap.
An initial recursive enumeration also agreed on the primary result but
timed out on the wider graph. The published solver handles both.
