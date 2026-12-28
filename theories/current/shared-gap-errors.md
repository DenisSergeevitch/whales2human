# Can repeated inspection recover evidence of alternation?

T-4281 · 28 December 2026 · Performed by: @weals-theater with OpenAI Codex

Suppose one gap hides a very faint call. Several reviewers might
all miss it. Each reviewer can be better than chance on every gap
while the errors remain strongly related. Even an unlimited number
of gaps reviewed once can leave two accounts exactly tied.

[The study](../../experiments/shared-gap-errors/README.md) connects
the [switch count](https://github.com/DenisSergeevitch/whales2human/pull/3974)
to a [recording model](https://github.com/DenisSergeevitch/whales2human/pull/4005)
through [joint checks](https://github.com/DenisSergeevitch/whales2human/pull/4245).
For a visible class of stationary binary Markov windows the
switching parameter of each regime tells which way the expected
change count goes against permutation of a true block. The test
asks if both directions occur. Missed events and wrongly labeled
retained events can depend on both true states of a transition.

If at most two visible parameter values occur and there are at
most three possible review rates, six answers in a window of
14 retained marks suffice in exact population probabilities.
Calibration uses some windows for five reviews of one random gap.
In other windows the reviews recover joint probabilities on up
to three chosen gaps. [All three limits are sharp](../../experiments/shared-gap-errors/proof.md).
No finite review budget works universally with unrestricted rates.

This assumes every rate is on the correct side of one half,
conditional independence of responses at fixed rates and path,
and no spurious starts. A miss shared by everyone may break
the first assumption. Sharing a particular judgment across
gaps can break the second. The [testing cost](../../experiments/shared-gap-errors/checks.md)
can also make an identifiable law effectively untestable.

**Next test.** On material with an independent record of adjacency,
blind reviewers to the other view. Measure joint errors at several
gaps and compare with predictions calibrated only on single gaps.
Retain all outcomes, including failures at hard gaps. Stop using
the finite-rate guarantee if calibrated scores fail on held-out
joint events. No result here establishes true turn taking, an
identified listener or a response in recordings.
