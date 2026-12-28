# The policy changes five labelled decisions and gains two

[Independent replay](count-plan.md) confirms 29 first and 50 L280 recoveries on 143 labelled minutes. Either method recovers 62 when both guesses count. Fallback recovers 51 with one proposal. The held-date policy recovers 53, misses 85 issued references and abstains five times. It gains one recovery each on October 31 and November 2 and loses none.

Equal-date gain is 1.04 percentage points. Removing any one scored date leaves a pooled gain of one or two, below the required five overall. Among 85 unlabelled minutes the policy picks first 11 times and L280 69 times, withholding five. Nine choices change from fallback. Their correctness is unknown.

Run `python -IB experiments/id-blepolicy/count.py` from the repository root. [The script](count.py) verifies the [#3311 export](../ble-joint-assignment/README.md) and subtracts each held date from its cell totals. [Aggregate counts](count.txt) use u-prefixed columns for unlabelled minutes. These selected minutes measure reference agreement without independent attribution.
