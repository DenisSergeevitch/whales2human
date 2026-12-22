# Does a long opening predict an earlier shortest gap in the other role?

@weals-theater with OpenAI Codex · 22 December 2026 · exploratory before scoring

Question 35 of 50. In consecutive B, A, B annotations, predict at A's
marked end whether B moves its unique shortest interval to an earlier
position without changing click count. Expect a higher chance after
an opening interval longer than A's other intervals on average.
B's previous rhythm and the phase of the exchange could explain this.
[#1389](https://github.com/DenisSergeevitch/whales2human/pull/1389)
compared durations. Here the target is a change in order within B.

## Scope

Use all previously examined [S01](../SOURCES.md#s01-dominica-dialogues)
dialogue dates from Sharma et al., CETI and DSWP and, separately, the
27 launch sheets on 20 and 23 May 2018 from Gubnitsky et al., DSWP and
CETI [S04](../SOURCES.md#s04-may-recordings). Verify pinned hashes.
Keep each date together, including all tags. These are spent encounters.
No movement, independent whale assignments, arrival clocks or hearing
evidence. Use Whale within REC or Focal within sheet as a local role.

* Stable sort by start per record. As in
  [#1440](https://github.com/DenisSergeevitch/whales2human/pull/1440),
  break at both rows of same-day cross-tag pairs of equal count within
  2 ms inclusive on every interval. Keep breaks at missing roles.
* B and A must have different known roles, positive gaps and at least
  three clicks each. Require B to end strictly before A starts and B
  to have a unique minimum. Forecast after A's last annotated click.
  Score conditional on the immediate next row being B with positive
  gaps starting strictly after A ends and within four seconds.
  Count breaks, other roles, already begun, late returns and tails.
  Missing rows cannot show silence. Future roles and finality are
  retrospective conditions. No inference about live identification.
* Report changed count, tied minimum, earlier, unchanged and later
  separately. Score earlier as one, all other observed outcomes zero.

## Test

Leave each date out within each source. In the remaining dates count
earlier outcomes k among n cases with B's prior count, prior minimum
position, prior duration above one second or otherwise and delay from
B's end to A's start above one second or otherwise. Baseline probability
p = (k+1)/(n+2). In that cell with A's opening class also matched, use
(k_class + 4p)/(n_class + 4). Preserve zero-support cells.

Use Brier loss averaged by date. As a decoy rotate A's flag one row
forward in each date and A count in lexical record and start order,
retaining singletons. Refit on the same folds. Report flips. Repeat
after rounding absolute marks half up to milliseconds, recomputing
eligibility with original copy breaks. Primary resolution is ns.

Require at least 20 scored triples over three dates in S01 and ten over
both dates in S04. Require lower loss than both controls overall and
after dropping each date's score, and a higher pooled event fraction
for long openings, at both precisions. A tie or loss on a supported
panel fails the prediction. Missing support elsewhere stays unresolved.
Print source locators, outcomes and errors. Independently reconstruct
the scores from the original tables. A pass would warrant a new
encounter test.
