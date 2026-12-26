# Does shape yield more correct names at equal within-cell coverage?

Local exploratory replay for @alitsvin by Codex. [#2333](https://github.com/DenisSergeevitch/whales2human/pull/2333)
used different offer counts. Local calf-rejection (5902852bd)
exposed 5 versus 30 pooled mistakes and 12 versus 27 correct named
suggestions. Fourbalance compared historical frequency on shape offers.
This is one offline ranking test on the same recordings. No new
caller, listener, behavioral or age evidence. No live PR search.

Keep that exact 160-query S24G panel, 113 named S01 controls and the
same five dates (2008 May 5, 2009 Feb 11, 2010 Feb 12, Mar 3 and 4).
Use [#1950](caller-truth-screen.md) verified keys (Excel date from
1899-12-30, count, duration and ICI1–9 rounded to four decimals).
Require distinct single matches. Use [#1201 load](id_verification.py)
for named rows, 2005–10, four-digit nonzero IDs, single alphabetic
unit, nonempty non-noise S01 type, 3–10 clicks, positive duration
and gaps, no duplicate same-day gap tuples even with unnamed rows.
Waive the name screen only for the 160 pooled labels, retaining
screen failures as abstentions. No unknown truth rows outside these
two evaluation sets. Never train on pooled or zero-ID rows.

Form cells by date, unit F, S01 type and click count. Templates are
same unit/type/count means of per-date means for each ID over strictly
earlier days. Use gap shares or duration in seconds. Require at least
two IDs and a unique Euclidean nearest ID under both rules. Pool all
supported queries regardless of label, including cells without named
controls. Each rule ranks by distance to nearest template divided by
half that template's nearest-rival distance, ascending. Zero radius
means infinity. Break ranking ties by ascending gap vector. Set K to
the smaller of the two counts with ratio strictly below one, ensuring
neither rule relaxes #2333. Select first K per method without looking
at the true label. K depends on the full batch. No online claim.

Single criterion: shape must give strictly more correct names than
duration overall and after each separate omission of one day or one
type, holding histories fixed. At equal K this minimizes all wrong
suggestions. Report correct, wrong named (separate out-of-gallery),
and wrong pooled (under either ID). For each rule and each outcome
compute exact expected totals and inclusive tails under uniform
selection of K distinct queries per cell with nearest predictions
fixed. Convolve hypergeometric counts over cells. Also use identical
random subsets for the two rules to give the exact distribution of
the paired hit difference, by counting +1, zero and −1 contributions.
This measures random ranking only. No independence of calls or
randomized treatment is assumed. Do not select by tail probability.
Run ../inputs/env/bin/python -IB experiments/id_calfquota.py ../inputs
