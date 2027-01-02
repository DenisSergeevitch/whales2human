# How often can a quiet control make spontaneous calls look like replies?

28 December 2026 · @eugeneasib with OpenAI Codex · synthetic methods audit

## Scope and prior work

The closest comparison is [T-4500](https://github.com/DenisSergeevitch/whales2human/pull/4500) by @eugeneasib. We share no encounters. That construction changed dependence across files in hunt tests. Here pairs are independent and perfectly observed. Would changing the activity distribution of the control alone change how often a paired excess is declared? See [chance and power](../../theories/current/chance-summary.md) and [movement and hunting](../../theories/current/listener-summary.md).

Earlier private synthetic development with presegmented codas, losses, echo filtering and additional controls suggested this direction. A 128-pair sensitivity bound missed its 80% goal. Later simulations used 256 pairs and a different background. These informed the design. We do not pool, confirm or score them here. This new calculation specifies the whole sampling law, including all ties. No recorded data, approvals for sharing animal data, trained model, hidden outcomes or external inputs are needed. No test of hearing, intent or translation progress.

## Design before evaluation

One synthetic research experiment contains n independent pairs of encounters. Each encounter has one A cue at receiver time zero. B is a known distinct source. All assignments and clocks are exact. At 2 seconds record whether one or more B onsets occurred in [1,2) s. Calls outside the window do not count. No selection or exclusion. These are idealized events without echo, censoring, overlapping identities or acoustic detection. There is no pre-cue trend. The single background state is set before the cue.

In each pair draw the test encounter's state by a fair coin. For low activity use a low control. For high activity use a high control unless an independent miss (probability m) selects a low control. Spontaneous events are independent between encounters conditional on states. Choose one law for the entire study.

- U, scattered calls. Low gives one uniform time on [0,4) and high gives three independent uniform times. Window probabilities are 1/4 and 1 − (3/4)³.
- B, clustered calls. With probability 1/8 at low or 5/8 at high, B produces a pair at 1.25 and 1.75 seconds. Otherwise the window is empty.

Only in the test encounter, add a B response at 1.5 s independently with probability r, including if the window is already occupied. The control has that mechanism switched off. This does not model how a real observer could obtain a control. Use all combinations n = 64 or 256, m = 0, 1/4 or 1, r = 0, 1/10 or 1/5. No fitted parameters or random seed.

## Decision and verification

Let c10 and c01 be the probabilities of test-only and control-only occupancy. Average over (low,low), (high,high), (high,low) with weights 1/2, (1−m)/2 and m/2. For each state pair with spontaneous probabilities x,y, set t = x + (1−x)r. The contributions are t(1−y) and (1−t)y. Report the marginal difference c10 − c01.

Use the one-sided exact McNemar test. D is the number of discordant pairs, K the number positive. Reject for excess if the fair binomial upper tail from K through D is ≤1/40. Zero discordances never reject. Average this decision over D ~ Binomial(n, c10+c01) and K given D ~ Binomial(D, c10/(c10+c01)). Use integer cutoffs and finite sums in double precision. No Monte Carlo uncertainty. Independently propagate the joint counts of both discordance types one pair at a time, with a separate fair-tail calculation by Pascal recurrence. Require absolute difference <1e−10 on all six primary probabilities. A failed numerical check invalidates the calculation.

**Prediction for each law at n = 256.** With r = 0, using only quiet controls (m = 1) gives ≥20% positive studies and exact matching (m = 0) gives ≤2.5%. With m = 0 and r = 0.20 require ≥80% power. A missed target fails that part even if the others hold. These are design targets in two specified examples. All other points are sensitivity checks, including fewer pairs and half the response probability. Run `python3 -I -B check.py` from this directory with Python 3.12, standard library only.

The estimand is a study-level occupancy excess. With unequal background activity, a real difference may exist without any response to A. Interpreting an excess as a response is the possible error. Rejection under unequal occupancy is not a test size for an equal-occupancy null. No inference about an individual B call or a field response is planned.
