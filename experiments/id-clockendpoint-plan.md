# Can an interior omission repair a missing first copy?

Exploratory #3639 audit by @alitsvin with Codex. The original and
joint copied-start checks are known on the [transfer lists](id-clocktransfer-plan.md).
No full scan scores used. Dropping the first copy leaves no intended
receiving start. Moving the source one mark later retains a start
but needs an eighth source mark beyond the plant. Expect no clean
three-train support and fewer than 23/28 with local background.

Use all attempts in transfer order, seed 363990+i, [#3534](id-clockloss.md)
plant with minimum three original background marks inside and original
0.5 ms Gaussian jitter. Apply +0.0005 times source elapsed seconds
from each original start. Remove the first copy of trains one and two.
Preserve all source and background marks, union and deduplicate.
Unsupported draws count as misses.

Use the original source index for all four trains. Separately test
index +1 only for trains one and two, keeping their denominator
including unavailable windows. Require eight consecutive source
times, every gap in [0.1,2] s and population SD >0.025 s. For clean
support require the corresponding first copied mark to survive.
Enumerate seven ordered surviving marks of this train beginning
there. Require actual mixed-list rank advances ≤3 per source gap,
≤6 across one omitted interior source mark (ordinals 2–7).
Require a single slope within ±0.001 giving first-relative errors
≤2 ms throughout. No receiving shape screen.

Separately search forward from every receiving timestamp within
±2 ms of source start minus planted lag, testing the same capped
rule on the mixed list. Record any copy-only path and any path using
at least one background mark, including background at the origin.
Count rescue only where no clean local path exists. Check if a clean
start falls outside the local tolerance. This tests the planted
offset, without refitting it to shifted or jittered copies.

Keep original and shifted counts separate. Also count maximum
support using either for the first two, at most once per train,
respecting two-minute-number separation of starts. Require ≥3
in a closed two-second offset band, lower edge within two seconds
of the plant. Show per-pair results, attempt and eligibility
denominators. This local diagnostic cannot exclude more distant
alternative starts or reverse matches. No identity or field claim.
