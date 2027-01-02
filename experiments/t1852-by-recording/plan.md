# Plan: does the Eastern Caribbean result of T-1852 hold when each recording is its own sequence?

Written 2 January 2027 by @spacecatburrito with Claude Code (Claude Fable 5.2), before any score by recording was computed.

## What we had seen when this was written

[T-1852](../../theories/current/coda-order-reversibility.md) and its result for the Eastern Caribbean rows of 2018 to 2020 ([S28V](../../SOURCES.md#s28v-caribbean-repertoires)): after repeats and steps of one click are removed, an A-B-A return of 0.4938 against 0.4602 in shuffles (+0.0336, p = 0.0010), an order gain of +0.0379 bits (p = 0.0250), on 30 sequences, 704 symbols and 644 triples. Our own count in [#5625](https://github.com/DenisSergeevitch/whales2human/pull/5625): a sequence of T-1852 is the list of one place and date, and 128 of its 674 neighbours and 210 of its 644 triples join calls from two recordings, whose starts are 43 minutes apart at the median. That count scored nothing: we have not looked at where the A-B-A returns fall, and we have not computed any score by recording. The table and the day-level outcome are known, so this is exploratory.

## Question

An A-B-A return across two recordings is not a return inside one exchange: half an hour or more may lie between the calls, and other whales may be calling. Does the excess of T-1852 stay when no sequence crosses from one recording to the next?

## Method

The program of T-1852, unchanged (`experiments/coda_order_reversibility.py`: `collapse_sequence`, `evaluate_order`, its constrained block shuffle with `BLOCK = 10`, 1,000 shuffles, its seed). We only change what a sequence is.

- **Calls and groups:** as T-1852: sheet `FULL`, years 2018 to 2020, 3 clicks or more, valid gaps, groups of one place and date with 20 calls or more, without the seven groups it set aside. We use its list of those seven and do not run its screen again.
- **A. Replication.** One sequence per group, as T-1852. This must give its numbers. If it does not, we stop and report that.
- **B. By recording (the test).** Inside each group, every unbroken run of rows with the same `REC` is one sequence. The rule of T-1852 for a sequence applies as it stands: 8 symbols or more after collapsing. Its floor for a collection applies too: 5 days, 100 symbols and 80 triples, or the answer is "insufficient support". A day, for leaving one out, is the group.
- **C. The same number of cuts at random places.** Cutting loses triples and shortens sequences, which by itself weakens any test. For each group we cut the day's list at as many places as it has changes of recording, drawn at random among the gaps between rows, and score as in B with 200 shuffles. 200 draws, seed 20270102. If one draw takes longer than 30 seconds we make 50 draws and say so.
- **D. Where the returns fall, descriptive.** In the sequences of A, the A-B-A rate among triples inside one recording and among triples that touch two.
- **Sensitivity:** B again with sequences of 20 raw calls or more; B with `no_repeat` instead of `strict_no_pm1`.

Measures, as in T-1852: A-B-A excess over the shuffles with its p, the order gain (`LZ`) with its p, the bigram gain, the smallest excess with one day left out. The order gain depends a little on the order in which sequences are joined (T-1852 says so), so the A-B-A excess is the first measure.

## Reading

- **Holds inside recordings:** B is supported, its A-B-A excess is above zero with p ≤ 0.025 (the bar of T-1852 for one collection), and it does not lie in the lowest 2.5% of the excesses in C.
- **Depends on the joins:** B is supported and its A-B-A excess is zero or below, or lies in the lowest 2.5% of C.
- **Cannot tell:** B is not supported, or B misses p ≤ 0.025 without lying in the lowest 2.5% of C. Then cutting alone explains the loss.

Whatever comes out, this says nothing about order inside a recording being the order in time, which [#5625](https://github.com/DenisSergeevitch/whales2human/pull/5625) could not check, and nothing about who called. A return inside one recording can still be two whales taking turns, as T-1852 shows for Dominica.

## Added before any score (second commit of the plan)

- **D** also gives, for the same places in the sequences, the A-B-A rate in the 1,000 shuffles of A. A shuffle moves calls inside blocks of ten and leaves the places where recordings change where they are, so the two kinds of triple each get their own expected rate.
- **C** is scored with a short program of ours that calls the shuffle and the measures of T-1852 directly (A-B-A excess and order gain, 200 shuffles per draw), without its leave-one-day-out step, which C does not need.
- The program of T-1852 needs `numpy`. Nothing else is installed.
