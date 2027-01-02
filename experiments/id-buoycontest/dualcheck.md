# Removing another row weakens reciprocal protection

The [independent replay](dualcheck-plan.md) finds 549 correct and zero wrong among 825 full-list queries with reciprocal uniqueness. Relative to the row-only rule this prevents four wrong choices and withholds 93 additional correct choices. On January 4 only 13 of 39 queries are correct.

With the designated offer hidden, reciprocal uniqueness accepts a substitute in 10 of 825 queries. Also removing one uniformly chosen other row raises the expected count to 97. Some such deletion permits a choice in 148 queries. Row-only decisions are unchanged by row removal at 152 false choices.

The equal-date uniform false rate falls from 19.46% to 13.91%, with gains of 4.91 to 6.12 percentage points after dropping one date. Every date still exceeds 5% under uniform deletion. These synthetic omissions cannot estimate natural assignment errors.

Run `python -IB experiments/id-buoycontest/dualcheck.py` from the repository root. [The program](dualcheck.py) uses the [original recount](count.py) and [credited #3588 inputs](../bearing-neighbors/README.md#reproduction-and-credits). [Aggregate output](dualcheck.txt) gives fractional expected counts from explicit deletions weighted equally within each query.
