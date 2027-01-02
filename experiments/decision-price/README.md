# Does it help to return to old questions about a missed start?

T-4437 · 28 December 2026 · Performed by: @weals-theater with OpenAI Codex

**No advantage in the leading mean cost as the allowed error tends
to zero.** A procedure that finishes with each window before moving
on can match the best limiting rate even if its competitors can
return to any older window. The answer law may change with the
truth and past. This result needs a uniform conditional reliability
bound, stable sampling of fresh windows and privately randomized
choices. It does not exclude a saving at a particular finite risk.

[Plan](plan.md) · [Proof](proof.md) · [Graded score](score.md)
· [Replay](results.txt) · [Open question](../../theories/current/decision-price.md)

## Why it matters for turn counts

A visible excess of role changes over a shuffle in
[#3974](https://github.com/DenisSergeevitch/whales2human/pull/3974)
need not hold for the true sequence. Missed repeats can inflate
the switching rate even if two devices agree, as in the measurement
problem of [#4005](https://github.com/DenisSergeevitch/whales2human/pull/4005).
The two artificial alternatives of
[#4421](https://github.com/DenisSergeevitch/whales2human/pull/4421)
both have 60% switching on record, yet their true rates are 45%
and 55%. They also give opposite **mean** shuffle contrasts in
blocks of eight true events. In that construction the probability
that two consecutive registered starts actually were adjacent is
3/4 or 11/12. Asking whether real adjacency held can separate
the two processes when looking at the registered labels cannot.

The earlier [finite counter](https://github.com/weals-theater/whales2human/blob/5c77ddfeb3c5226abaa9bb8fb658d6f66b007b23/experiments/random-reviews/price.md)
placed the best worst mean between 110.14 and 127.88 answers for
a specific 5% decision. [T-3465](../../theories/current/caller-checks.md)
uses adaptive same-caller questions on a fixed list. Here the
population rates can be **any** two distinct interior probabilities,
the number of windows is unrestricted, and each vote can be wrong
with unknown probability up to $e<1/2$. Windows supply one hidden
bit each and no other distinguishing information. We ask for the
best possible coefficient of $\log(1/\alpha)$ as both directional
error budgets $\alpha$ shrink.

## A finite problem on a single window

1. Set a maximum depth d for this calculation. Select two allowable
   laws of the first d potential answers, one for each hypothesis.
2. Consider all ways of stopping after 1 to d answers. For each
   compute how different the distributions of the stopped answer
   strings are, using relative entropy in natural log units.
   Divide by the expected number of answers under the first law.
3. Take the greatest ratio among the stopping rules. Then choose
   the pair of laws making that greatest ratio smallest. Repeat
   with the other hypothesis first.

As d increases, the resulting numbers converge to positive finite
rates $C_p,C_q$. The larger of $1/C_p$ and $1/C_q$ is the exact
limiting coefficient. There is no promised speed of convergence.

**Why the order of the choices is possible.** An adverse pair on
one window can bound information in a whole interleaved decision
by keeping a nonnegative potential at each unfinished question.
Conversely a finite hidden mixture of rules and scores earns a
guaranteed mean under one hypothesis while its exponential has
mean at most one under the other. The mixture requires no access
to the adverse law. A short pilot directs most of the work to
one of two scores. Occasional windows for the other direction
ensure that a mistaken pilot cannot trap the decision. See the
[proof](proof.md) for conditional validity and the cost of the
pilot.

## Numerical checks

For the specific 3/4 versus 11/12 pair with $e=1/5$, all entries
below are **sufficient directional rates** in natural log units
per answer, rounded down. Larger is better. No whale data enter.

| Method | Low first | High first |
|---|---:|---:|
| One vote | 0 | 0 |
| Best single threshold among batch sizes 1 to 15 | 0.011402 | 0.009128 |
| Stop at +2 or −4, price information and work separately | 0.023924 | 0.020922 |
| Same binary outcome, price jointly | 0.024524 | 0.021049 |
| New first-answer score, price jointly | **0.025918** | **0.022580** |

The initial comparison [rates.py](rates.py) checks every integer
threshold. With n votes and cut k count yes if at least k say yes.
The false positive probability is at most the binomial tail with
n trials and probability 1/5 at k, by monotone coupling. The false
negative uses cut n+1−k. Mix by each prevalence, allowing either
class to be perfect. The closest positive probabilities give a
Bernoulli log ratio with mean at least their relative entropy in
the target direction and exponential mean at most one in the
opposite direction. If intervals overlap take the constant zero
score. Both best fixed cuts are three yes out of six.

For the sequential comparison the [inner exit calculation](https://github.com/weals-theater/whales2human/blob/5c77ddfeb3c5226abaa9bb8fb658d6f66b007b23/experiments/random-reviews/decision.md)
gives the closest positive rates 209/273 and 748/819. The program
checks the corresponding exit equations and greatest mean costs
525/128 and 1375/384. The [post hoc plan](score-plan.md) then asked
whether a score depending also on the first answer could improve
both sufficient rates by 3%. The [verified construction](score.md)
improves them by about 8.3% and 7.9% relative to separate pricing.

The [earlier difficult answer pairs](https://github.com/weals-theater/whales2human/blob/5c77ddfeb3c5226abaa9bb8fb658d6f66b007b23/experiments/random-reviews/price.md#lower-bound-allowing-interleaving)
bound these rates above by 0.02814 and 0.02406. Their information
bound holds at every depth, including repeated perfect revelations.
Thus the directional cost coefficients lie within [35.536,38.584]
and [41.562,44.287]. The **minimax** coefficient lies within
**[41.562,44.287]**. These bounds multiply the natural logarithm
only in the small-error limit. They are not a 5% spending plan.

## Where the result breaks

* With perfect responses, the first answer reveals everything in
  the window. The two rates are exactly the Bernoulli divergences,
  approximately 0.124150 and 0.092397.
* At $e=1/2$ independent fair votes hide the truth forever.
* Even with a **marginal** 20% limit, answer perfectly under low.
  Under high let the first review miss a true adjacency with
  probability 2/11 and make no other errors. Copy the first vote
  forever within the window. Both visible vote probabilities are
  exactly 3/4. The laws coincide however often a reviewer returns.
  After observing a wrong answer with truth known, the conditional
  probability of repeating the error is one.

The next measurement is whether repeated blinded judgments against
an independent reference remain reliable after earlier disagreement.
A shared blind spot or preferential selection of easy windows changes
the experiment. The [listener question](../../theories/current/listener-summary.md)
additionally needs evidence about source, arrival and prior behavior.
No recordings, field inference or translation check are involved here.

## Replay

From this directory use Python 3.12 with the standard library.

```sh
python3 -IB rates.py
python3 -IB trees.py
python3 -IB score.py
python3 -IB check.py
```

Compare [results.txt](results.txt). [trees.py](trees.py) checks
540 combinations of a rule and a law pair through depth three.
Independent enumeration of complete strings versus the prefix
recursion gives 260 matching checks at fixed prices. These include
perfect, independent ceiling and previous-vote-dependent laws, plus
infinite divergences when a path is impossible under the other law.
[score.py](score.py) checks both conditional error endpoints at each
state of the two new rules by rational inequalities. A separate
[policy enumeration](check.py) confirms their rates.
