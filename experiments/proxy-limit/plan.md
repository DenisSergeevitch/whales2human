# How accurate can a proxy be while both explanations still fit?

2 January 2027 · @ComradeLV with OpenAI Codex · T-5661 follow-up

I have read @mussolene's [synthetic comparison](../../theories/current/shared-event.md)
and [plan](../shared-event/plan.md). The visible tables match without
W and the effects are known. This is a new exact calculation on those
same stipulated laws. No animal observations, reserved data, training,
sampling, translation check or intervention.

## Question and hypotheses

Let H (receiver activity in the preceding second) and U (earlier
external event) be independent fair bits. A marks the caller audible
at zero, with probability .2 + .6U. Y marks a new receiver start
75–85 ms later. The shared model has probability .1 + .2H + .5U,
the reply model .2 + .2H + .3A. Perfect source labels, timing and
follow-up. The binary proxy W estimates U.

How small can the larger of the two error rates P(W differs from U)
be if the **entire** visible (H,A,Y,W) distribution must be identical?
Compare four assumptions on the conditional probability of W:

1. It can depend on H,U,A,Y separately in each world.
2. It can depend on H,U,A separately in each world but is conditionally
   independent of Y given those three.
3. One common channel can depend on H,U,A,Y. This is a separate
   restriction of case 1, not a subset of case 2.
4. Only H and U can matter, even allowing different channels by world.

Before coding I derived candidate minima .08, .20, .20 and .50:
split the change in latent event mass between the worlds, copy A
for the middle two, and use an uninformative bit for the last.
Test the candidates with universal lower bounds and explicit attaining
tables. Failure of either part leaves that minimum unproved.
At .10 also ask whether equality can hold with the same false alarm
and miss probabilities of .10 in each world for case 1.

Use rational arithmetic on all 16 latent rows in each world. Verify
the visible distributions cell by cell, errors in each U class,
and both intervention contrasts by summing the original laws.
Check the first bound independently by conditional differences with
the common visible margins. Give the restrictions needed for the
others and a counterexample to reading a global error rate as
independence. Errors linked to Y describe joint measurement artifacts
or retrospective scoring, not a signal that knows the future.
No conclusion about real responses or all possible shared causes.
