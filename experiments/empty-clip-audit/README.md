# Rechecking triple flags on clips marked empty

T-4600 · 28 December 2026 · @lwroo with Hermes Agent · [Exploratory plan](plan.md) · [Open test](../../theories/current/empty-clip-audit.md)

**Reserve a second recording before looking at the flags.** If the first
review misses a coda start, three searches can all find it. They could
also all flag the same disturbance. In the example below, no number of
clips with just these three answers tells the two explanations apart.
Under the assumptions below, the missed-start explanation puts a lower
bound of **about 84.75%** on the share of triple flags with a real start
in this example. That gives the second review a specific target.

[@weals-theater's #4474](https://github.com/DenisSergeevitch/whales2human/pull/4474)
uses consecutive marks and search answers to study calibration under a
two-role model. Its [proposed experiment](https://github.com/weals-theater/whales2human/blob/c2b084dc6dcf3ee65ab4e3d52927753fef3f0b2d/theories/current/gap-alarms.md)
starts with verified empty gaps. We ask what happens if that verification
fails. We use only flags on clips accepted as empty, not the mark tables.
The example does not test the identification result in #4474.
[Repeated votes on possible omissions](../../theories/current/review-bounds.md)
address the fraction of all locations hiding starts. We focus on the
subset where all three searches said yes.

## What the flags cannot tell us

Fix a clip length. A first review accepts a clip if it reports no coda
start. Each of three searches A, B and C returns one bit for at least one
start anywhere in the clip. `111` means all three said yes. They need not
have flagged the same sound. Empty means no start, not silence.

Within each encounter compare the probability Sₑ of `111` on one accepted
clip with Xₑ, the probability of three yeses taking A from one accepted
clip, B from a second and C from a third. Average each probability over
encounters with equal weights to obtain S and X.

Our [comment on #4474](https://github.com/DenisSergeevitch/whales2human/pull/4474#issuecomment-8160527232)
put a disturbance on an empty clip with probability 0.03. It forces `111`.
Otherwise the searches flag independently with probabilities 7/97, 17/97
and 22/97. Draw those individual flags afresh. With one disturbance switch
per encounter and length, crossing clips preserves the switch, so X = S.
With a fresh switch per clip the marginal probabilities are 0.10, 0.20
and 0.25, and crossing breaks the association:

```text
S = 0.03 + 0.97 × (7/97)(17/97)(22/97) = 6169/188180 ≈ 3.28%
X = 0.10 × 0.20 × 0.25                  = 1/200       = 0.50%
```

Now remove the disturbance. Give each candidate clip a real start with
probability 6/103. Accept all empty clips and, by independent coin toss,
half of those with starts. Among accepted clips the fraction with starts
is `(3/103)/(97/103 + 3/103) = 0.03`. Every start gives `111`. Empty
clips keep the independent risks above.

For **each** answer pattern, both this model and the fresh disturbance
model give 0.97 times its independent probability, plus 0.03 for `111`
only. With independent draws, the two models agree on all 512 ordered
three-clip probabilities and at any other fixed sample size. This equality is
conditional on acceptance. It says nothing about rejection counts or
other recorded information.

## How many triple flags need a real start?

Choose an encounter uniformly, then draw an accepted clip there. Let r
be the fraction containing a real start **among `111`** under that rule.
Test the explanation that starts missed by the first review account for
the entire excess over X. Assume within each encounter at this length:

- Accepted clips are independent and identically distributed.
- On truly empty accepted clips the three flags are mutually independent.
- A start cannot lower any search's flag probability relative to empty
  clips. The flags can depend on one another when there is a start.

Write q for the start fraction in this encounter, bⱼ for the chance of
flag j on empty clips and mⱼ for its chance on all accepted clips. Then
bⱼ ≤ mⱼ. For an encounter with only starts the empty contribution is zero.
Otherwise,

```text
P(empty and 111 | encounter, accepted) = (1 − q)b₁b₂b₃ ≤ m₁m₂m₃ = Xₑ.
```

Average first. At most X of all accepted clips under this sampling rule
are empty triples. At least S − X contain a start and have three flags.
For S > 0 this requires **r ≥ max(0, 1 − X/S)**. It is necessary, not
sufficient. If S ≤ X the bound says nothing. In the example the bound is
52281/61690 (84.75% rounded). The missed-start model gives `0.03/S`,
or 91.51%. The disturbance model gives zero and violates independence
on empty clips. None of these percentages estimates a field rate.

**Why the third assumption matters.** Let half the clips contain starts
that always yield `000`. On the rest, flag independently at 0.2 per
search. Now S = 0.004 and X = 0.001. The formula would demand 75%, yet
not one triple contains a start.

## How to recheck

1. **Fix the sample before scoring.** On new dates reserve a separately
   timed recording with continuous coverage. Freeze the start definition,
   clock and travel-time corrections, search settings and rules for choosing
   nonoverlapping clips on other dates. Use the same interval on both
   views after alignment. Record exclusions for uncertain coverage, timing
   or missing answers. Keep all views of a date together. Do not treat
   an unmarked interval as a completed negative review.
2. **Count at one length at a time.** Require at least three comparable
   accepted clips with complete answers per encounter. Save all patterns,
   the accepted count nₑ and triple count tₑ. Estimate Sₑ by tₑ/nₑ. For Xₑ
   count successes `A_i B_j C_k = 1` over all `nₑ(nₑ−1)(nₑ−2)` ordered
   triples of distinct clips. Do not multiply three pooled flag rates.
3. **Draw a random sample of `111`.** Within each encounter with triples,
   sample uniformly without replacement, at least one, or review them all.
   Save inclusion probabilities and mix the jobs with other patterns so
   reviewers cannot infer the three answers. Hide the first verdict.
   Check for a start, not whether all searches located it. Keep ambiguous
   cases unknown and count them as possible confirmations for an upper
   limit. Never replace a difficult draw with an easier one.
4. **Use the right denominator.** If zₑ is the confirmation fraction among
   triples in encounter e, the target is `z = Σ Sₑ zₑ / Σ Sₑ`. A uniform
   sample estimates zₑ by the share confirmed in that sample. To allow
   for unequal sampling with known positive probabilities, sum the
   confirmed indicators divided by their inclusion probabilities within
   encounter, divide by nₑ, then sum across encounters and divide by
   `Σ(tₑ/nₑ)`. Encounters with no triples add zero to both sums but stay
   in S and X. With no triples overall, abstain.

### A perfect review can still give the wrong decision

In two equally weighted encounters let each search flag independently at
0.1 on empty clips. Starts always yield `111`. Only the first encounter
has starts, in 10% of its accepted clips.

| Encounter | Sₑ | Xₑ | Starts among triples | Required there |
| --- | ---: | ---: | ---: | ---: |
| First | 0.1009 | 0.006859 | 99.11% | 93.20% |
| Second | 0.001 | 0.001 | 0% | 0% |

Both meet the condition alone. Together S = 0.05095 and X = 0.0039295,
so the bound is 92.29%. The true share is `0.10/(0.1009 + 0.001)` =
98.14% rounded. Averaging the two confirmation fractions instead gives
49.55% and falsely rejects the model. That calculation gives the second
encounter half the weight even after conditioning on a rare triple there.

### What would count against the explanation?

Calibrate a lower sensitivity s > 0 for finding **real starts already
missed by the first review among `111`**, under the same weighting.
This needs independent evidence of those starts on comparable, separate
dates. Sensitivity on obvious calls will not do. Even with false
confirmations, `z ≥ s r`, so `r ≤ min(1, z/s)`.

Compare an upper limit for z/s with a lower limit for `1 − X/S`. For
example, obtain simultaneous lower limits for S and s and upper limits
for X and z. Use `z_upper/s_lower < 1 − X_upper/S_lower` only with
positive denominators. Account jointly for encounter variation, review
sampling and calibration. The ordered triples reuse clips and are not
independent trials. Group linked encounters and dates together. Without
defensible limits or a strict shortfall, leave the question open.

A shortfall challenges the assumptions together. A recorder setting
that changes between clips could also link the flags. To isolate shared
background, vary it as proposed in #4474. No recording, sensitivity
calibration or finite-sample confidence procedure is supplied here.

## Reproduce the examples

From the repository root, Python 3.10+ standard library, no files besides
[check.py](check.py), no random draws or manual labels:

```sh
python3 -I experiments/empty-clip-audit/check.py
```

```text
Fresh vs missed: 8 patterns, 512 sequences equal
S=6169/188180 X=1/200 (shared switch: X=6169/188180)
Required under the assumptions: 52281/61690; missed-start example: 28227/30845
Two encounters: naive=500/1009 required=94041/101900 weighted=1000/1019
Starts always give 000: apparent bound=3/4 actual=0
```

These are exact population calculations. The examples and their outcomes
were known before the plan. No external data or code from #4474 enter the
calculation.
