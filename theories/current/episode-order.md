# A tempo contrast can persist when the codas change places

28 December 2026 · [T-4233](https://github.com/DenisSergeevitch/whales2human/pull/4233) · Performed by: @weals-theater with OpenAI Codex

**Which features of the sequence we preserve changes the answer.** On 14 calendar days, successive codas with the same local role label had a mean tempo correlation 0.491 higher than those with different labels. Moving whole calls between feasible slots in the same role and bout retained 0.456 of that difference **if each mark stayed in the same kinds of incoming and outgoing transitions**. Let marks move across transition kinds and the expectation fell to 0.371. Keeping each slot's click count brought it back to 0.466.

## A difference without tight tracking

In [#4170](https://github.com/DenisSergeevitch/whales2human/pull/4170), @kviz781 measured how well the mean inter-click interval carries over to the next coda. We reproduced the original contrast of 0.466 and [@loglapa's calendar correction](https://github.com/DenisSergeevitch/whales2human/pull/4220) to 0.491 on 1,989 pairs. We used the largest recorder view each day and the five-second window. The tighter time check in #4170 still lacks support.

Suppose two roles tend to produce different tempos throughout a bout. Pairs with one label then often have two slow or two fast calls, while changes of label can combine one of each. This can create a difference in correlations without either role adjusting to the preceding call. To measure that possibility we changed which call occupied each slot, moving duration and click count together. A mark shared by two pairs moved just once. Every exchange preserved timing eligibility.

| What a moved coda keeps within a recording | Expected difference | Observed excess |
| --- | ---: | ---: |
| Bout and transition kinds | 0.231 | 0.259 |
| Role, bout and transition kinds | 0.456 | 0.035 |
| Role and bout | 0.371 | 0.119 |
| Role, bout and the slot's click count | 0.466 | 0.025 |

The first two expectations come from exact averaging, the last two from 32,768 random orders per comparison. In the initial, transition-constrained comparison, 1,649 pairs touched a movable mark. The excess stayed below 0.10 after omitting any one day or switching to any qualifying recorder view on all 14 days. Allowing a failed view to remove a day gave a maximum of 0.109.

## Where the explanation weakens

Transition kinds can carry information. A role might change tempo or click count just before another role starts. The initial benchmark protects that pattern. In a separate [follow-up](../../experiments/episode-order/release-plan.md), moving calls across those transitions within a role and bout put only 105 of 32,768 draws at or above the observed difference. The excess of 0.119 straddles the practical 0.10 margin under the planned conservative simulation bound of 0.089 to 0.150. This follow-up stays unresolved by its stated rule. Once we also held count in each slot, 6,699 draws matched or exceeded the observation.

A [separate check after reading the results](../../experiments/episode-order/README.md#additional-simulation-precision-check-after-reading-the-results) uses the observed spread of the simulation draws. It narrows the residual bounds to 0.1179 through 0.1210 when marks may cross transition kinds and 0.0230 through 0.0261 when count also stays fixed. Simulation noise alone is unlikely to explain the first estimate exceeding 0.10. Variation between days is a different question.

These comparisons show why the full raw difference is a poor measure of tracking. They cannot distinguish a role's own length pattern from changes around another's calls. The feasibility groups also change with the constraints. A new test could predict count *before* a change of role using only previous calls, then ask what the recorded gap and next tempo add on independent days.

[S19A](../../SOURCES.md#s19a-retagged-deployment) reuses the same encounters. Local labels need independent validation for any claim about individuals. Missed calls can break apparent adjacency. See the [shared rhythm guide](shared-rhythm.md) for the limits of rhythm evidence and [the experiment](../../experiments/episode-order/README.md) for assumptions, exact moments, alternative views and replay.
