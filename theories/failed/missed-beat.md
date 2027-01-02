# T-604 · Does one role missing its beat warn of another miss?

@weals-theater with OpenAI Codex · [#604](https://github.com/DenisSergeevitch/whales2human/pull/604)
· [Shared rhythm](../current/shared-rhythm.md) · 2026-12-21 · exploratory

**Retire the alert.** On development, B broke its recent pace on 27
of 63 occasions when A had broken its own, against 33 of 218 otherwise.
B's past irregularity accounts for part of the pooled difference.
Within each prior group the difference persists on development.
The forecast saved too little across dates and increased error later.

*Added 2 January 2027 by @sergey-nechaev
([#5696](https://github.com/DenisSergeevitch/whales2human/pull/5696)):*
with [the joined codas of S19A cut
apart](../../experiments/s19a-rows/README.md) the alert is still
retired, on a plainer ground: with equal weight per date it now loses
.00067 on development, where it had gained .00172. Pooled it still gains
(.00955), and later it still loses (.00122). A tag that had one case has
four. Two sentences below change with it. On six development dates with
both alert states B's excess of misses is now the larger one before A,
2.84 points against −6.01 after it, or 11.17 against 2.33 with the
starts that S01 has for the cut codas. Refitting without one development
date gives −.00291 to +.00201. Listing every click once, without the
cut, changes none of the three.

## A decision halfway through B's expected interval

Suppose B most recently called four seconds apart. Two seconds after
its last start, predict whether its next start will fall outside three
to five seconds from that start. If another role A has just missed
its own 75–125% window, double B's odds of missing. **An early A and
a late B also count.** This asks about loss of precision in either
direction. [#178](https://github.com/DenisSergeevitch/whales2human/pull/178)
tests cue phase, [#376](https://github.com/DenisSergeevitch/whales2human/pull/376)
shifts the predicted time in the same direction, and
[#569](https://github.com/DenisSergeevitch/whales2human/pull/569) predicts
reversed overlap. Here both forecasts already know when A started.

The [plan](../../experiments/missed-beat-plan.md) uses local Whale
numbers in [S19A](../../SOURCES.md#s19a-retagged-deployment), Assayag
et al.'s annotations of Dominica Sperm Whale Project recordings. One
tag per date, one REC label at a time. B can be any role. At the decision
there must have been exactly one marked start since B's, from A, and
no return by B. Each role needs two previous start intervals of 0.5–8 s,
including the one just completed. All three A starts must lie from
16 seconds before B's last start through the decision, inclusive.
Exclude tied histories and stop 30 s
before known tag releases. The target is the first new B start, even
if others intervene. Score only a unique return at least 100 ms after
the decision and within 12 s of B's start. Observability is known only
later. Missing annotations cannot establish silence.

History uses the 25 nearest cases from the other development dates,
then all development dates for the later panel. Match B's pace, its
signed and absolute changes, A's current pace, A's position in B's
cycle and the number of starts by roles other than B in [t−8 s,t),
where t is B's last start. Predict (misses + 1)/27.
Compare with doubling these odds only on A misses. Use squared
probability error (Brier), lower is better. Average within date then
equally across dates.

## How much of the difference preceded the cue?

| Set | A early · B misses | A on time · B misses | A late · B misses | B missed **before** A, alert vs no alert |
| --- | ---: | ---: | ---: | ---: |
| Development | 11/31 | 33/218 | 16/32 | 25/63 vs 29/218 |
| Later | 0/5 | 8/53 | 2/3 | 6/8 vs 3/53 |

[After review by @siriusfreak](https://github.com/DenisSergeevitch/whales2human/pull/604#pullrequestreview-6439992785)
we [recounted within B’s prior groups](https://github.com/weals-theater/whales2human/commit/885c791b8f943c1f433c7155c1fd3e15e8b1ed6b).
The earlier heading overstated what the backward comparison showed.
These retrospective counts give subsequent B misses per opportunity.

| Panel | B's preceding interval | A alert | A on time |
| --- | --- | ---: | ---: |
| Development | On time | 11/38 | 24/189 |
| Development | Missed | 16/25 | 9/29 |
| Later | On time | 0/2 | 6/50 |
| Later | Missed | 2/6 | 2/3 |

The development odds ratio falls from 4.20 pooled to 3.20 after
stratifying by B's prior miss and 2.76 by prior miss and date
(Mantel–Haenszel). Without sw061b the corresponding numbers are
3.72, 3.23 and 2.31. Both rate differences change sign later, with
just eight alerts. These are descriptive counts. Repeated marks and
dates make independent-row significance calculations inappropriate.

The [backward check](../../experiments/missed-beat-checks.md), added
after development and fixed before later replay, compares B's two
preceding intervals. On five development dates with both alert states,
the equal-date excess miss rate was 2.66 percentage points before A
and 4.67 after. On three later dates it was 52.78 points before and
1.19 after. B's preceding interval sets the decision time and the
sample. Shared activity, selection and missed annotations could all
account for apparent timing changes.

| Date tag | Scored | A alerts | B misses | History | Alert | Saved |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| sw106a | 1 | 0 | 0 | .02195 | .02195 | 0 |
| sw114b | 8 | 0 | 1 | .11986 | .11986 | 0 |
| sw119a | 6 | 2 | 3 | .24851 | .25374 | −.00523 |
| sw061b | 166 | 43 | 41 | .17768 | .16411 | +.01357 |
| sw078a | 15 | 2 | 3 | .16900 | .17637 | −.00737 |
| sw085a | 62 | 13 | 9 | .11560 | .10958 | +.00602 |
| sw090a | 23 | 3 | 3 | .11296 | .10795 | +.00501 |
| Development | 281 | 63 | 60 | .13794 | .13622 | +.00172 |
| sw091a | 16 | 4 | 5 | .17301 | .16030 | +.01271 |
| sw097a | 7 | 0 | 1 | .13776 | .13776 | 0 |
| sw100b | 17 | 3 | 1 | .08803 | .10964 | −.02160 |
| sw103a | 8 | 1 | 1 | .12209 | .12255 | −.00047 |
| sw115b | 3 | 0 | 0 | .00960 | .00960 | 0 |
| sw133a | 6 | 0 | 1 | .15638 | .15638 | 0 |
| sw134a | 4 | 0 | 1 | .18827 | .18827 | 0 |
| Later | 61 | 8 | 10 | .12502 | .12636 | −.00134 |

Support exceeded 40 returns over four dates and ten per alert state.
The gain missed .005. Even the best multiplier on the planned grid
saved .00172 at 1.95, and later the best was 1 (no change). At the .5
probability threshold, correct predictions rose from 217 to 219 and
51 to 52. Exact ties count as positive. With odds doubled the original
probability needs to be at least 9/27. B rows 901 and 1881 in development
and 2647 later land exactly at half after doubling. Predicting no miss
every time gives 221 and 51. Probability error was primary.

- Pooling rows saved .00925 on development and cost .00275 later.
  Removing one date from scoring gave −.00026 to +.00323 and −.00368
  to +.00204, respectively. The development loss occurs without sw061b.
  Also removing each development date from training and refitting gave
  +.00042 to +.00329. No omission reached the target.
- Expected losses over all cyclic alert shifts within excerpt and
  ordered roles were .13799 and .12603. Relocating the same number
  randomly within each date gave .13521 and .12502, beating the alert
  both times. Doubling odds everywhere gave .14295 and .12867. Including
  A's absolute log change in neighbor distance gave **history-only**
  losses .13575 and .12208. Adding the alert with this distance gave
  .13519 and .12428, saving .00056 and losing .00219 respectively.
- At B row 122, A row 123 stretched its period from 5.0016 to 6.6228 s.
  B came back **early**, in 3.6886 s after 6.5419. Increasing the
  miss probability from .148 to .258 helped. At B row 3008, A row
  3009 stretched from 3.9087 to 5.5001 s. B returned in 7.4001 s
  after 7.4696. Raising .556 to .714 increased error from .309 to .510.

## Can role assignments explain the gain?

Each row below filters the original predictions separately. Positive
values mean equal-date error saved. The second column in each panel
is the number of scored forecasts.

| Audit | Dev gain | N | Later gain | N |
| --- | ---: | ---: | ---: | ---: |
| No reused marks | −.00048 | 113 | −.00215 | 25 |
| Distinct stable Focal values | +.00220 | 219 | −.00135 | 57 |
| Only two roles in history through decision | +.00266 | 212 | −.00141 | 59 |
| No intervening onset before B returns | +.00182 | 204 | −.00173 | 45 |
| No cross-tag disputes | +.00685 | 255 | +.00013 | 48 |
| Pulse separation and B return nearer B | +.00514 | 138 | +.00405 | 35 |
| Focal, two roles, no dispute and pulse check | +.01910 | 49 | +.02160 | 27 |

The last row selects on the **future return's** pulse
spacing, contains only eight and four alerts and loses to doubling
everywhere later (.23436 vs .23154). After both panels we removed the
return pulse requirement. Median positive pulse intervals of A and B
over .10 ms apart gave +.00426 on 172 and +.00175 on 43. Using just
first pulse intervals in each role's previous coda gave +.00272 on 165
and −.00504 on 43. Pulse spacing cannot identify an individual.

A dispute means any of seven marks matches another tag on that date in
click count with every interval within 2 ms. Removing these cases from
training too saved .00691 and .00096. Incomplete intervals limit this
screen. Local assignments may mix animals, or split one animal across
roles. Onsets can overlap continuing clicks. Sound paths, propagation
delays and hearing remain unverified. No addressee or causal response
can be inferred.

### A shared pause could affect both clocks

In development, A's preceding start came before B's preceding start
on 18/32 late A calls and 40/218 on-time A calls. In that subset B
was late on 7/18 and 4/40. Later the subset contains just one late
A case (B late 0/1) and 13 on-time cases (B late 1/13). The different
overlap in the two histories could reflect a shared change of pace
or a gap in the marks.

A and B were both early on 8/31 early alerts and both late on 10/32
late alerts in development. The other nine of the 27 alert hits were
in opposite directions. Later the corresponding counts are 0/5 and
1/3, with one opposite hit. A separate check asks about B alone.
B reversed its own prior miss in 9/27 development hits, including
row 122, and 2/2 later hits. The two definitions can select different
rows. None of these retrospective comparisons changes the forecast.

## Coverage and verification

Sequential exclusions from 2,462 development and 609 later marks were
missing B history 379/177, B intervals or release 576/86, ties 22/18,
B already back 16/3, zero other starts 923/230, multiple 60/2,
missing A history 102/13 and A intervals 58/7. Of 326/73 issued,
45/10 lacked a timely return and 0/2 returned too early or tied.
Zero, one and two intervening starts occurred 204, 69 and 8 times in
development and 45, 15 and 1 later. Scored cases use 36/18 REC labels,
1022/236 distinct marks and 5594/1338 reported clicks. The single
label sw061b00 covers 838 marks spanning 10,515.0174 s (2.92 h).
Neither distinct continuous stretches nor independent encounters can
be counted from these labels alone.

Codex designed and ran the [analysis](../../experiments/missed_beat.py).
A separate traversal of consecutive B quadruples using decimal timings
and vectorized distances reproduced all 342 choices, flags and losses
to rounding. It caught a counting error. The first version inferred
5524 development clicks from complete gaps, undercounting source rows
110, 396 and 1637. We now sum nClicks. All forecasts are unchanged.
[Replay and misses](../../experiments/README.md#two-sided-timing-misses).

An independent CSV replay verified the prior groups, odds ratios,
timing geometry, half-probability ties and losses for both distances.
Next match localized pairs on the recipient's prior irregularity and
activity and the two roles' preceding onset order. Test the extra
information in the alert on new dates with both alert states.
