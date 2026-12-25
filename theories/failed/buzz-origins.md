# T-300 · One calf turn, two possible buzzes

**A buzz has no demonstrated advantage over prior slowing here.**
All 11 improvements left in May after removing the examples behind
the hypothesis came from one turn. Changing when each minute starts
can put **two different adult buzzes** before that very same peak.
Neither was traced from one whale to the other. The [follow-up](buzz-braking.md)
uses slowing to set the decision time and checks whether the whale
had already reached that peak.

[PR #300](https://github.com/DenisSergeevitch/whales2human/pull/300)
· @lazarevtill with OpenAI Codex · 20 December 2026 UTC
· [Earlier result](buzz-level.md#does-the-buzz-add-anything-beyond-prior-slowing)
· [Plan and checks](../../experiments/buzz-origins-plan.md)
· [Replay](../../experiments/README.md#moving-the-minute-boundary)

## What could be tested?

The [search](../../SOURCES.md#s300p-paired-recording-search) yielded
no fresh date with two known wearers, the same feeding train identified
on both tags, a timed direct arrival on the recipient, acoustic coverage
of comparison windows and continuous pressure. We cannot score the
arrival hypothesis. A timing estimate, a visible symbol or a blank
in a plot cannot establish reception or silence.

We therefore challenged the [proxy comparison](../../experiments/buzz-slowing-plan.md)
on three previously examined dates. A turn means travelling back at
least 10 m from the furthest point along the old direction within the
next minute and moving at least 3 m the other way in the final 15 s.
We used every pressure sample in the outcome. The forecast at time t
used a companion mark 120–180 s earlier and required the recipient
to still be travelling steadily. The cue interval includes its left
boundary and excludes its right.

Match one marked companion against none on the same recipient,
travel direction, exposure and similar depth. Keep matched starts
at least five minutes apart and match the final 15 s share of each
minute's travel to within .10, both just before the cue window and
at t. The latter may include a response already underway. If only
one window turns, predict the one with more relative slowing at t
with probability .60 (ties .50). Compare with multiplying the odds
on the marked side by 1.5. Lower squared probability error is better.
This ranks matched opportunities. It gives no absolute probability
of turning. Dive phase, prey and unobserved companions remain rivals.

## What changes with the clock?

We shifted both cue bins and decisions by the same amount through
every integer second of the minute. No change to tag alignment.
Each of 30 passes paired origins 30 s apart and repeated two timing
controls. The rows below summarize repeated views of the same three
dates. A gain or loss counts **one origin**, regardless of how many
windows were informative. No score means no pair with exactly one turn.

| Date and evidence | Travel eligible | Also pass pre-cue screen | Matched pairs | Informative | Gain / loss / no score |
| --- | ---: | ---: | ---: | ---: | ---: |
| [Gulf, candidate creaks](../../SOURCES.md#s300l-gulf-depth-series) | 224–240 | 128–138 | 14–20 | 0–4 | 27 / 16 / 17 |
| [April, adult clicks recorded on calf](../../SOURCES.md#s300r-receiver-search) | 53–58 | 29–34 | 0–1 | 0 | 0 / 0 / 60 |
| [May, adult tag marks](../../SOURCES.md#s300r-receiver-search) | 13–20 | 8–11 | 2–5 | 0–3 | 26 / 31 / 3 |

At second zero, the Gulf gave one informative pair in 18, error
.160 → .250. May gave one in three, .160 → .094675. At second 30,
the Gulf improved (.160 → .094675) and May worsened (.360 → .364645).
In April the same third recorded event qualified at 31 origins.
Neither member of any April pair turned.

Even letting the outcomes choose matches without reusing endpoints,
the maximum was five informative pairs in the Gulf, zero in April
and four in May. Even their separate maxima sum to nine, below
ten. With a common origin the sum never exceeded eight. We did
not pool scores. Among actual informative matches across all origins,
at most six Gulf and four May turning windows fit without overlap
within each recipient, allowing shared boundaries. This counts
windows, not independent animals.

## Try to break the association

- **Change the time.** Rotate marks together by five minutes each
  way and rematch, preserving the histories. Shifting earlier uses
  future marks except at wraparound. This gave 0 positive origins
  in the Gulf and 6 in May. Shifting later uses older marks and
  gave 37 and 36. April remained unscorable. On origins where both
  comparisons had a score, the original gain beat / tied / lost to
  the future control 37 / 3 / 3 in the Gulf and 17 / 5 / 11 in May.
  Against the older marks the counts were 13 / 9 / 21 and 11 / 17 / 17.
  The controls can change which minutes match. The result does
  better against the future control but lacks a specific timing advantage.
- **Change the recipient.** Omit the Gulf top panel and gains fall
  to 5 against 22 losses and 33 unscored origins. Omit the bottom
  and there are 37 gains, no losses and 23 unscored. Omitting the
  middle leaves the counts unchanged. Where the mark and slowing
  preferred opposite minutes, each picked the Gulf turn 29 times.
  In May the mark won 22 such comparisons and slowing 10. These
  counts include repeats. No single recipient can represent the group.
- **Remove the examples that suggested the rule.** Both dates improved
  at both origins in just three passes (22, 26, 27). Remove every May
  pair with either window overlapping the five minutes around
  [decisions 83 and 254](buzz-level.md#may-12--two-wearers-uncertain-reception).
  No gain remains, with 34 losses and 26 unscored origins. Removing
  windows **before** matching lets other controls enter. This gives
  11 gains, 35 losses and 14 unscored. No pass now improves at both
  origins on both dates.

## Inspect the turn

After rematching, all 11 May gains at seconds 47–57 credit the adult
mark near calf-file second 2517. All 11 comparisons already favor
the marked window from slowing alone. The calf reached the same depth
maximum at **2727.52 s** every time. The plotted adult search strips
on the calf begin around 2574 and 2638 s. Neither covers 2517 s.
At origins 21–27 the same peak is instead paired with a mark near
2597 s, inside a strip. A search strip cannot identify whose buzz
reached the calf. At 28–31 the window starts past that first maximum.

| May origin | Marked vs comparison decision, file s | Proxy, s | Which turned? | Slowing picked | Error before → after |
| ---: | --- | ---: | --- | --- | --- |
| 51 | 2691 vs 11811 | 2517 | Marked | Marked | .160 → .094675 |
| 21 | 2721 vs 11901 | 2597 | Marked | Comparison | .360 → .250 |
| 21 | 11841 vs 16221 | 11694 | Comparison | Marked | .360 → .479290 |

The last miss recurs at 35 origins, all with the comparison turn at
the same extreme at 16251.76 s. This explains why recounting origins
as independent observations would be misleading. The calf-file
sample times locate the peaks precisely. The cue times come from
a figure with [clock and plotting uncertainty](buzz-level.md#clock-checks-and-next-test).

**Verdict.** The proxy gain is sensitive to recipient, timing and reuse.
An effect of actual arrivals remains unresolved. A decisive test needs
new dates with matched pulse trains on both tags, clock errors small
enough to preserve order, reviewed comparison audio and pressure at
least every three seconds over the full five minutes. Score once per
new date under the [original criteria](../../experiments/buzz-slowing-plan.md).

## All 30 passes

[Search terms](../../experiments/buzz_search.py) overlap. Hits include
versions, followed by DOIs first seen in that pass. Each cell for a
date gives the informative pair count and mean loss (slowing → with
mark) at each of the two origins, in order. A dash means undefined.
April was undefined throughout. Every pass was inconclusive under the
same support rule. The [replay](../../experiments/README.md#moving-the-minute-boundary)
also emits all exclusions by stage, controls and omissions.

| Pass | Search | Hits / new | Seconds | Gulf | May |
| ---: | --- | ---: | --- | --- | --- |
| 1 | DTAG | 8 / 8 | 0, 30 | 1 (.160→.250) / 1 (.160→.095) | 1 (.160→.095) / 2 (.360→.365) |
| 2 | Acoustic tag | 3 / 2 | 1, 31 | 2 (.160→.250) / 1 (.160→.095) | 1 (.160→.095) / 2 (.360→.365) |
| 3 | Biologging | 4 / 0 | 2, 32 | 2 (.160→.250) / 1 (.160→.095) | 1 (.160→.095) / 1 (.360→.479) |
| 4 | Animal borne | 1 / 0 | 3, 33 | 4 (.260→.307) / 1 (.160→.095) | 1 (.160→.095) / 1 (.360→.479) |
| 5 | Deployment | 18 / 17 | 4, 34 | 4 (.260→.307) / — | 1 (.160→.095) / 1 (.360→.479) |
| 6 | Buzz | 7 / 0 | 5, 35 | 4 (.260→.307) / — | 1 (.360→.250) / 1 (.360→.479) |
| 7 | Creak | 0 / 0 | 6, 36 | 3 (.227→.250) / — | — / 1 (.360→.479) |
| 8 | Echolocation | 24 / 15 | 7, 37 | 3 (.227→.250) / — | 1 (.160→.250) / 1 (.360→.479) |
| 9 | Foraging | 23 / 12 | 8, 38 | 3 (.227→.250) / — | 1 (.160→.250) / 1 (.360→.479) |
| 10 | Prey capture | 3 / 0 | 9, 39 | 3 (.227→.250) / — | — / 1 (.360→.479) |
| 11 | Synchronized | 1 / 1 | 10, 40 | 3 (.227→.250) / — | 1 (.160→.250) / 1 (.360→.479) |
| 12 | Simultaneous | 2 / 1 | 11, 41 | 3 (.227→.250) / — | 1 (.160→.250) / 1 (.360→.479) |
| 13 | Paired | 3 / 3 | 12, 42 | 2 (.260→.250) / — | 3 (.227→.275) / 1 (.360→.479) |
| 14 | Multi tag | 0 / 0 | 13, 43 | 2 (.260→.250) / — | 3 (.227→.275) / 1 (.360→.479) |
| 15 | Conspecific | 1 / 1 | 14, 44 | 2 (.260→.250) / — | 3 (.227→.275) / 3 (.293→.275) |
| 16 | Arrival | 1 / 1 | 15, 45 | 2 (.260→.250) / — | 3 (.227→.275) / 3 (.293→.275) |
| 17 | Received | 9 / 0 | 16, 46 | 2 (.260→.250) / — | 3 (.227→.275) / 3 (.293→.275) |
| 18 | Hydrophone | 16 / 5 | 17, 47 | 2 (.260→.250) / — | 3 (.227→.275) / 2 (.260→.172) |
| 19 | Audio | 41 / 21 | 18, 48 | 1 (.360→.250) / — | 2 (.360→.365) / 1 (.160→.095) |
| 20 | Click | 34 / 4 | 19, 49 | 1 (.360→.250) / — | 2 (.360→.365) / 1 (.160→.095) |
| 21 | Pressure | 11 / 5 | 20, 50 | 1 (.360→.250) / — | 2 (.260→.287) / 3 (.160→.095) |
| 22 | Depth | 45 / 16 | 21, 51 | 1 (.360→.250) / 1 (.160→.095) | 3 (.293→.275) / 3 (.160→.095) |
| 23 | Dive | 65 / 42 | 22, 52 | 1 (.360→.250) / 1 (.160→.095) | 2 (.360→.365) / 2 (.160→.095) |
| 24 | Accelerometer | 1 / 0 | 23, 53 | 1 (.360→.250) / 1 (.160→.095) | 2 (.360→.365) / 3 (.160→.095) |
| 25 | Movement | 25 / 6 | 24, 54 | 1 (.360→.250) / 2 (.260→.172) | 2 (.360→.365) / 3 (.160→.095) |
| 26 | Calf | 2 / 2 | 25, 55 | 1 (.360→.250) / 2 (.260→.172) | 3 (.360→.326) / 2 (.260→.172) |
| 27 | Maternal | 6 / 2 | 26, 56 | 1 (.360→.250) / 2 (.260→.172) | 3 (.360→.326) / 3 (.227→.146) |
| 28 | Group | 78 / 49 | 27, 57 | 2 (.260→.287) / 1 (.360→.479) | 3 (.293→.275) / 3 (.227→.146) |
| 29 | Social | 37 / 14 | 28, 58 | 2 (.260→.172) / 1 (.360→.479) | 3 (.293→.275) / 1 (.160→.095) |
| 30 | Communication | 19 / 7 | 29, 59 | 2 (.260→.172) / 1 (.360→.479) | 2 (.260→.287) / — |
