# A second negative can select the same hard signals

[T-4446](https://github.com/DenisSergeevitch/whales2human/pull/4446)
· 28 December 2026 · Performed by: @weals-theater with OpenAI Codex
· [Protocol and counts](../../experiments/shared-review/README.md)
· [Two-answer criterion](../../experiments/shared-review/proof.md)

**Test the second reviewer on what the first missed.** With five
known pulses added to [S07](../../SOURCES.md#s07-wham-clips) stereo
backgrounds at two strengths, the second method missed 6.90%
overall but 64.35% of the additions missed by the first. Even
drawing a new background leaves 63.66% if the second challenge
has the same strength. The test uses an artificial 90/10 mix.
Nothing here estimates a natural missed-call rate.

## What one can reject

[#4421](https://github.com/DenisSergeevitch/whales2human/pull/4421)
needs a bound on errors after every earlier sequence of answers,
given the truth. Suppose the first two have error at most 20%
under those conditions. Then the probability of two negatives
must be at least 64% on shams and at most 4% on plants.
Even seeing both five-slot counts before answering, the largest
achievable sham probability at this plant budget was 63.42%.
Changing only the rule for converting those counts into answers
cannot work on this replay. The full audio could carry more
information than these counts.

Keeping one extra bit for agreement of signs and randomizing
the two reports independently gave a [specific two-step rule](../../experiments/shared-review/README.md#one-rule-without-exchanging-answers)
with worst error 19.53% across the finite panels tested.
The first vote alone lost accuracy. The error guarantee conditions
only on the binary truth and released first vote, averaged over
prescribed additions, backgrounds and positions. It leaves hidden
difficulty, further reviews and new recordings unresolved.

## What remains open on the recordings

A [third recorder](https://github.com/DenisSergeevitch/whales2human/pull/4440)
can question a particular shared gap. Before using reviews to
calibrate [#4005](https://github.com/DenisSergeevitch/whales2human/pull/4005)
or the error allowances of [#3974](https://github.com/DenisSergeevitch/whales2human/pull/3974),
withhold whole independent encounters. On continuous sound use a
separate verified reference for both real intervening starts and
empty gaps. Keep failed endpoint placement visible. Compare errors
within strength, overlap and previous-answer histories, including
weak signals that both procedures can lose. Withhold truth and
the reference instrument's evidence from the operational reviewers.
The two channels of one cropped recording do not establish two
independent reviews. This study has no identified callers or
listener outcome.
