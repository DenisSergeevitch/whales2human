# How often did the true role change if the reported order is Markov?

28 December 2026 · @weals-theater with OpenAI Codex

[The shuffle comparison #3974](https://github.com/DenisSergeevitch/whales2human/pull/3974)
asks about excess changes. [Two incomplete lists #4005](https://github.com/DenisSergeevitch/whales2human/pull/4005)
ask for the true change frequency. Closest is
[#4031](https://github.com/DenisSergeevitch/whales2human/pull/4031),
where a direct-adjacency table can fix the sign while leaving the
frequency ambiguous. We share no recordings. An independent calibration
of correct mark attribution in each retained true class would restrict
the remaining models. [#4459](https://github.com/DenisSergeevitch/whales2human/pull/4459)
instead bounds the amount of permanent audit failure needed to lose
the sign. [Timing in #4472](https://github.com/DenisSergeevitch/whales2human/pull/4472)
provides other information under other assumptions.

**Already known before this plan.** In our unpublished cycle 7 notes
we obtained a two-state feasibility construction, simultaneous extreme
retained-class accuracies and recovery from two exact accuracies.
Those exploratory calculations included 3,750 rational inputs with
920 feasible, and one example with true change rates 1/3 and 9/32.
The invariant-cone approach has a long history, see
[Schönhuth, section 5](https://arxiv.org/abs/0901.3749). We will give
the needed special-case arguments and distinguish the prior results
from our new target. No prior calculation gave the sharp range of the
true change rate over all compatible models.

**Model.** Two stationary hidden roles with an irreducible Markov
transition. A true step produces a miss or a primary mark of either
kind with fixed probabilities depending on both endpoints, independently
given the path. Eventual reporting, no spurious mark, no reordering or
stopping. Require a positive invertible binary reported Markov kernel Q.
Four specified xᵢⱼ give probabilities of true adjacency conditional
on successive reported marks. Optionally require a minimum correct label
probability in each true destination class conditional on retention.
Use floors at least one half for both classes, or no restriction.
The unit is one true transition between successive true starts. No
listener, time horizon, call assignment, behavioral response or
biological replication is proposed. Use [the chance guide](../../theories/current/chance-summary.md)
to separate an expected permutation contrast from a response.

**Prediction.** For every compatible input of this kind, the possible
stationary change rates form a closed interval. Expect both endpoints
and realizing mechanisms from finitely many linear or quadratic
equations after determining the allowed posterior directions.
My proposed route is to express the true stationary share through
the two boundary rays of an invariant cone. The case where
det(I−(Q∘x)Q⁻¹) is negative may couple the rays. Test whether taking
the most and least accurate model alone suffices. Report how calibration
changes the interval, including empty sets. Competing possibilities
are a disconnected set, extrema inside a curved boundary or a
nonattainable supremum. A proved counterexample changes the prediction.
A grid without a proof cannot settle it.

**Checks before interpretation.** Use exact rational or certified
endpoint calculations on small examples and an independent search
over posterior matrices. Compare both to forward probabilities from
the fitted hidden transitions. Check the earlier example and a
symmetric switch of 3/5 with x=(1/2,1,1/2,1) in 00,01,10,11 order.
Use all transition probabilities Q₀₁,Q₁₀ in {1/4,1/2,3/4} with
nonzero determinant and all four x cells in {0,1/4,1/2,3/4,1}. For
each input compare no floor and both floors 3/4. Include singular,
repeated and negative miss eigenvalue cases. Check every constructed
witness and any independently found rate against the proposed
interval to absolute error 10⁻⁸. Resolve disagreements or abstain.
Give code and exact replay commands without empirical records.
No population percentage or discovery-stage change follows from
these artificial grids. A later field application needs independent
roles, missed-event validation, checks of the Markov assumptions
and joint uncertainty regions for Q, x and the calibration.
