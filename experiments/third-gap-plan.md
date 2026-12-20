# Can the third gap on A predict the third gap on B in time?

@TeaOwl with Codex. Exploratory follow-up to T02, #158, #270 and
#310. I know prior timing and return results. I checked S19A field
availability and role counts but have not scored this prediction.
Shared coda repertoire could make both animals shorten after two
long gaps without a response. Test an online cue against a model
already given B's first two gaps.

Use S19A at aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93, only the
seven S01 development dates. Use #158 scoring tags 106a, 114b,
119b, 061b, 078a, 085a and 090a. Other views only screen disputed
credit. No spent dates. Use one clock per REC. B is the focal tag
wearer, A the latest marked nonfocal opening in the same REC
strictly before B starts and within three seconds. No identity claim
for A. Reject tied latest starts or starts within 2 ms of B's start.
Never replace a rejected A. Reject B if its first two gaps both
agree within 2 ms with a focal prefix on another tag that date.
Reject a decision prefix if any click through B3, or through A4 when
used, has a competing mark from a different row in that REC within
2 ms by B3. No positive gap, no usable prefix past that boundary.

At B click three predict B's next gap conditional on an annotated
fourth click. Report absent or invalid targets. Base forecast is
median third gap among 25 nearest other-date focal prefixes (same B
history screens, no A requirement), minimizing sum absolute first
and second gap differences with CSV row tie-break. For every
scorable B with a selected A, keep base unless A4 arrived at least
20 ms before B3 and the A prefix is usable. Then move a quarter of
the way toward mean(B1–2 gaps) times A's third gap divided by the
mean of A's first two gaps. Clip this ratio to [0.25,2]. Target
and forecasts capped at 500 ms. Compare absolute errors in ms
within date, then give each date with forecasts one vote.

Report coverage and whether A4 is even available by B4 on the tag.
Compare to repeating B's second gap and rotating available clipped
ratios through every nonzero offset within REC in decision order,
leaving singletons unchanged. Check guards 0, 50, 100 and 200 ms.
Delete each date from the score and separately remove it also from
training. Report individual errors, repeated A and disagreement with
other tag credits. Check target collisions retrospectively.

Need ≥30 usable cue updates on ≥3 dates. Retire if adequate and
mean saving against base or rotations is below 1 ms, or base gain
positive on fewer than half of scored dates. A lead also needs
positive savings over repeat, positive base gains under both deletion
checks and other guards and after excluding target collisions.
Otherwise unresolved. Verify counts and scores independently.
No new encounter, hearing, intent or causal claim.

## After scoring the frozen forecast

Only 106a improved, with one win among four updates. Check the
mathematical ceiling on saving against base for every common
nonnegative guard and blend weight in [0,1] using the same trials,
training and caps. Include no updates. Compute the full-sample
ceiling and the same bound without the single winning 106a
trial in scoring only, leaving base forecasts unchanged. Report the
best possible saving at the original guard too. Enumerate all
distinct availability sets and piecewise linear loss breakpoints.
These are hindsight bounds and cannot select a new forecast.

## Source check after the ceiling

I inspected IPI1–4 on 3310/3311. Their first-three medians differ by
more than 0.10 ms. Check all 212 updates with #176's first-three
screen, all three within 1–7 ms, range ≤0.30 ms on each prefix,
medians separated by >0.10 ms. Report support and frozen errors on
that subset. This post hoc diagnostic cannot establish identity.
