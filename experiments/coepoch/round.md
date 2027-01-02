# Rounding can change two of five measurable test cases

The [planned sensitivity check](round-plan.md) leaves two test cases compatible throughout the rounding intervals. One printed success can fail and one printed failure can pass. Both are in georges2023. One failure remains impossible. Even counting every possible case gives at most four of 21, below the required eleven.

| Panel | Total | Measured | Printed passes | Guaranteed | Ambiguous pass / fail | Impossible |
|---|---:|---:|---:|---:|---:|---:|
| Test edges |407|87|78|73|5 / 3|6|
| Test cases |21|5|3|2|1 / 1|1|
| Development edges |196|110|95|90|5 / 2|13|
| Development cases |29|9|3|3|0 / 1|5|

Omitting 2023 or 2024 leaves two printed successes in 19 original test cases, one guaranteed and three possible. Omitting georges2023 leaves two guaranteed successes in 17 cases with no ambiguity. Each of the eight other omissions leaves three printed successes, two guaranteed and four possible. [All denominators](round.csv) include uncovered cases. Only measured cases enter the rounding classifications.

Run `python3 -IB experiments/coepoch/round.py` with Python 3.10+ and the [transfer inputs](transfer-plan.md). The [script](round.py) keeps the original matches and geometry. In microseconds, each company value x allows a common lone value strictly between x−105 and x+105. Intersect these open intervals with the lone value's closed ±5 range. Guarantee requires every printed gap plus 10 to be strictly below 100. Bounds apply per case. Reused tracks may constrain simultaneous outcomes across cases. No probability distribution or allowance for extraction error is implied.

A synthetic assertion initially treated offsets ±100 as jointly impossible. Both can move inward by 5 with the lone value fixed. The corrected boundary check uses ±105 for impossibility and ±100 for ambiguity. The interval rule stayed fixed before scoring.
