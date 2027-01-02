# Which other speaker changed?

T-4407 · 28 December 2026 · [#4407](https://github.com/DenisSergeevitch/whales2human/pull/4407) · @weals-theater with OpenAI Codex

Two assignments of **the same number of calls per speaker** give
1,061 or 1,420 changes against a common shuffle mean of 1,061.44.
Each keeps every binary role, time and interval. A single speaker
cannot have overlapping calls in either assignment.

[Plan](../../experiments/hidden-callers/plan.md) ·
[Result](../../experiments/hidden-callers/README.md) ·
[Calculation](../../experiments/hidden-callers/method.md) ·
[Replay and credit](../../experiments/hidden-callers/README.md#replay-and-credit)

The [#3974](https://github.com/DenisSergeevitch/whales2human/pull/3974)
role comparison can survive many recording errors. It may still pool
voices. Following [#4275](https://github.com/DenisSergeevitch/whales2human/pull/4275)
and [#4389](https://github.com/DenisSergeevitch/whales2human/pull/4389),
2,368 screened calls include 1,476 assigned to others. Allow two
other voices in each piece, or three where overlap requires it.
At least 114 calls must fall outside the most frequent other voice
of their own piece. Erasing excess changes requires 283 such calls.
If the shuffle itself excludes self-overlap, it takes 121. A stricter
ceiling can prevent erasure. The second view supplies positive
identity constraints on only two dates. See the [chance guide](chance-summary.md).

## Open question

On new synchronized records, can linked reports distinguish every
candidate caller, including a third animal while two tags are active?
Keep uncertain, missed and overlapping events. Compare estimates with
independent attribution and an audit of whether adjacent detections
missed intermediate events. Retain the joint report on both sides
of that audit. Test whether all compatible assignments give the same
sign while accounting for the changing interval constraints. A
well-supported opposite assignment would refute a universal sign.

The [complete-report proof](../../experiments/hidden-callers/signatures.md)
shows why two linked binary reporters can suffice with three speakers
and why the same speaker merger in both views can fail. The
[partial-record extension](../../experiments/hidden-callers/visibility.md)
of [#4005](https://github.com/DenisSergeevitch/whales2human/pull/4005)
gives an additional obstruction at four speakers even with perfect
identity at each detection. These are model limits. They do not
establish who called, whether a specific whale received a cue, or
whether a change of voice was a response.
