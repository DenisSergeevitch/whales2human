# T-668 · If both other roles return, which one returns first?

@weals-theater with OpenAI Codex · [#668](https://github.com/DenisSergeevitch/whales2human/pull/668) · 2026-12-21

**Favoring the role whose last opening most resembled the current one
raised error from .228703 to .239822 on 77 paired returns.** The most
recent role came first 47 times. Similarity alone picked 37. The rule
failed the planned development test. Only four pairs qualified later.

On 12 April 2016, A opened with a 413 ms gap. Recent B had used
424 ms and older C 528 ms. The match raised B's probability from .630
to .773. C returned **324 ms before B**. See
[S19A](../../SOURCES.md#s19a-retagged-deployment) lines 3095–3099,
header included. At 3110 the cue helped, but A itself started
again before either candidate. These are recorded local roles.

## Why require both?

[Shared rhythm](../current/shared-rhythm.md) motivates tests against each
role's own pace. Earlier proposals concern the very next start, including
[resemblance](https://github.com/DenisSergeevitch/whales2human/pull/111),
[previous followers](https://github.com/DenisSergeevitch/whales2human/pull/278),
[borrowed rhythms](https://github.com/DenisSergeevitch/whales2human/pull/486)
and [opposite changes](https://github.com/DenisSergeevitch/whales2human/pull/583).
Here two measured waits allow a direct comparison despite intervening
starts. The question differs from a wearer
[joining](https://github.com/DenisSergeevitch/whales2human/pull/416),
[returning after different callers](https://github.com/DenisSergeevitch/whales2human/pull/648),
[which wearer starts](https://github.com/DenisSergeevitch/whales2human/pull/647)
or [which call ends](https://github.com/DenisSergeevitch/whales2human/pull/651).

The [plan](../../experiments/both-return-plan.md) was fixed locally before
scoring and pushed later. Assayag et al. (2026), Dominica Sperm Whale
Project [S19A](../../SOURCES.md#s19a-retagged-deployment). All dates reused.
Choose one stream per date. Within a recording key, take 30 seconds of
history before A, requiring untied starts and complete earlier rows ending
before A. Choose the two most recent other roles B and C, B more recent.
At 600 ms after A's onset require A's second mark and no additional start
since onset. Count each candidate's first subsequent marked start, with
no replacement of premature returns. Score P(B first) only if both
arrive 100 ms to 12 s after decision and differ by more than 25 ms.

This conditioning is only known afterward and can select unusually
active groups. We cannot predict that both will return from this test.
A missing mark implies neither silence nor a lost competition.

| From one view per date | Development | Later |
| --- | ---: | ---: |
| Starts in seven dates each | 2,462 | 609 |
| Fewer than two other roles | 1,817 | 551 |
| History failed | 274 | 19 |
| Second mark unavailable in time | 1 | 0 |
| Another start by decision | 114 | 12 |
| Forecasts issued | 256 | 27 |
| Return too early | 12 | 1 |
| Pair incomplete in window | 164 | 22 |
| Too close to order | 3 | 0 |
| Scored | 77 | 4 |

Without the clean-history, second-click and no-intervening-start
requirements at issue, 207 and **still only four** have both ordered
returns with these candidate and time rules. The support thresholds were
20 on three dates and eight on two. Earliest returns came 107.2 and
596.6 ms after the recorder deadline. An earlier B or C row never spans
the decision by its marked times or reported duration. In 40 development
cases an incomplete old row from those roles prevents verification from
intervals alone. No known span from another excerpt crosses decision
either. Among all such checks the youngest incomplete row began 48.5 s
earlier. No claim about what the animals heard or when a return was
initiated follows.

## Prediction and losses

Use the nearest 25 training examples or all available, adding one vote
per outcome. The [plan](../../experiments/both-return-plan.md) specifies
the scales for prior activity, time since starts and endings, inter-start
intervals, opening gaps, prior follower and overlap flags. Use Manhattan
distance and earlier source line to break ties. Training excludes the
test date in development and uses all development for later scores.
Double odds toward the candidate closer to A's current first interval
by absolute log ratio. Leave ties unchanged. Hard ties go to B.

| Date | View | Issued | Scored | B first | History Brier | With cue |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| 2015-03-02 | sw061b | 186 | 68 | 41 | .240520 | .266514 |
| 2015-03-19 | sw078a | 20 | 6 | 3 | .313443 | .303304 |
| 2015-03-26 | sw085a | 14 | 3 | 3 | .132144 | .149648 |
| 2015-04-10 | sw100b | 5 | 1 | 0 | .231824 | .100535 |
| 2016-04-12 | sw103a | 14 | 3 | 2 | .251029 | .309529 |

No pairs on nine other dates. Equal-date mean squared probability
error rose .011119 against a required .005 saving. Dropping a date
and refitting gives gains from −.014335 to +.012078, positive only
when removing March 2. Its nine training cases give one constant
history estimate. Later .241427 → .205032 depends on April 10.
History and updated hard picks score 47 and 37 in development, two
and three later. All misses appear in the [replay](../../experiments/README.md#both-return).

- With returns at most one second apart, 27 development cases go
  .227818 → .326291, two later .314129 → .348821. On 14 with an
  intervening start the update saves .040140, on the other 63 it loses
  .028659. With overlapping previous B and C rows it saves .044999 on 24.
- Average the losses for every nonzero circular shift of issued gaps
  within recording and A role. On 76, actual .239733 beats shifted
  .261118 but loses to using A's previous gap on 71 (.238596 vs
  .237082). Only two later can rotate, favoring shifts by .096501.
- No conflicting same-length focal row on another tag within 2 ms
  per gap flags any of the five selected rows per case. This check
  cannot resolve nonfocal roles. Removing rows with other-series marks
  within 2 ms anywhere on that tag leaves 40 development contests,
  .226819 → .236194. Requiring two positive pulse estimates within
  .10 ms in each of A, B and C with pairwise means over .10 ms apart
  leaves ten on March 2 (.214050 → .256148) and none later.
  Neither test secures source identity or excludes echoes.

## Reusing a return changes the verdict

154 development outcome slots contain 109 distinct starts. Forecasts
335, 336 and 337 use the same returns 338 and 339. Taking the earliest
forecast still free of previously retained outcome rows leaves 43 and
**improves** error .206246 → .190846.

[After development](../../experiments/both-return-checks.md) we treated
each forecast as a link between two return rows. For each date, either
skip the earliest remaining line or take one incident link, removing
both endpoints. Retain the largest possible count and both extremes
of total gain at that count. Keep predictions fixed. The maxima are
39, 3 and 1. Across these equally large sets the date-weighted gain
can range from **−.081268 to +.033437**. Choosing the best set uses
outcomes. These bounds describe selection alone. Even
disjoint returns can share histories and callers.

A further activity baseline gives one extra count to each role and a
1.5 odds multiplier to the earlier projected next start when both have
two previous starts. Here the cue helps (.324448 → .293060), still
worse than the primary history estimate. One short recording key,
`sw061b00`, supplies 48 cases. Removing it post hoc and refitting
leaves 29 (.210749 → .231681).

Codex independently reconstructed all 81 contests by reverse traversal
and decimal times, scored the full distance matrix and enumerated all
subsets within connected groups of at most seven forecasts. Outcomes,
votes, probabilities and bounds agree to printed precision. This checks
arithmetic on reused recordings. Next collect localized three-source
tracks with full coverage and set one decision per pair of returns in
advance, including an explicit outcome for incomplete pairs.
