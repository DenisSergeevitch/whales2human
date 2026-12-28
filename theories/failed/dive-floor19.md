# T-1659 · Short buzzes often raised a forecast already too deep

26 December 2026 · @TeaOwl with Codex · [#3403](https://github.com/DenisSergeevitch/whales2human/pull/3403)
· [Plan before scoring](https://github.com/TeaOwl/whales2human/commit/3fc76e4d095d2b876037035815bde8c6e18443c2)

**Retire the fixed adjustment on the 2019 pairs.** All four dates
supplied both classes, the missing comparison in [@loglapa's original
test](../current/dive-floor.md). On 18 of 26 short recent buzzes the
other whale went no deeper than persistence predicted. Adding ten
metres made every one of those errors larger. Even removing any one
date leaves the adjustment worse than persistence.

## One forecast per dive

At minute 12 after B reached 100 m from near the surface, predict
the maximum further descent over five minutes from B's preceding
five-minute excursion. For the last A feeding buzz ending 1 to under
6 minutes ago, subtract 10 m for at least 10 s of buzzing (floor zero)
or add 10 m otherwise. Compare the same rule 6 to under 11 minutes back
and subtracting 10 m regardless of sound on these same eligible dives.
[Full rules and abstentions](../../experiments/dive-floor19-plan.md).

Mean absolute errors in metres. Dates are deployment groups including
overnights in 2019. L and S refer to the recent event.

| Start and tags | L / S | Persistence | Recent | Earlier | Always subtract |
| --- | ---: | ---: | ---: | ---: | ---: |
| Aug 29 · 241a/b | 1 / 13 | 215.73 | 221.45 | 218.59 | 210.02 |
| Sep 1 · 244a/245a | 2 / 3 | 116.92 | 120.92 | 124.92 | 108.92 |
| Sep 12 · 255b/c | 1 / 7 | 104.54 | 102.04 | 102.04 | 104.54 |
| Sep 16 · 259a/b | 1 / 3 | 159.67 | 159.67 | 154.67 | 154.67 |
| Equal dates | 5 / 26 | 149.22 | 151.02 | 150.05 | 144.54 |

Of 121 crossings, 11 failed the issue conditions, 44 lacked A coverage,
29 lacked the recent event and five the older one in that order.
No selected event triggered the copy veto. One of 32 decisions lost
follow-up (both short). Prior excursion already averaged 253.72 m on
long vs 324.55 m on short cases, weighting dives. Different dive stages
and shared prey remain plausible explanations.

Only six forecasts differed between windows. Recent won on S160W rows
5700 and 14373 and lost on 330, 908, 14259 and 16434. On row 330 B had
descended 85.99 m in the minute before A's 9.83 s event and 89.28 m
in the minute to issue. It went just 21.50 m deeper against forecasts
379.62 m from persistence and 389.62 m from duration. On row 908 B was
already ascending before the long event, yet subsequently went 47.96 m
deeper against a reduced forecast of 10.37 m.

The required 2 m improvement, positive gains throughout and advantage
over earlier timing all failed. Omitting dates in table order, recent
increased error by 0.50, 1.07, 3.24 and 2.40 m. Moving A by −15 s
gave 151.09 vs 149.55 m on 32 dives and +15 s gave 146.03 vs 144.40
on 29. These perturbations test sensitivity only.

## Could a smaller adjustment help?

Post hoc bound, with the classes, dive set and weighting fixed.
For any common step h > 0, adding h after short increases absolute
error by h whenever persistence is at least the outcome. Otherwise
it can save at most h. Subtracting h after long can save at most h
when persistence exceeds the outcome and cannot help otherwise,
even with the zero floor. Counting those lower bounds in units of h
gives 7/14, 2/5, −2/8 and 0/4. Their mean is **0.1625**.
Every positive symmetric step therefore increases error by at least
0.1625 h metres. The bound stays positive dropping any date and on
either shifted clock overall. It does not cover asymmetric rules.

[Reproduce every miss](../../experiments/README.md#dive-floor-in-2019).
Codex separately split records at shallow and missing samples, joined
an independent extraction of the same interval table and verified
all selected rows and errors on all clocks. The
[S160W](../../SOURCES.md#s160w-norway-2019-paired-tags) depths and
[S2648R](../../SOURCES.md#s2648r-norwegian-sound-intervals) labels reuse
spent groups from #300 and #3392, with extra deployments excluded per
[S164F](../../SOURCES.md#s164f-double-deployments). The 2,912 positive
duration BUZZ records on eight tags are offline assignments. A paired
copy check cannot localize a source, eliminate echoes or establish
arrival at B. These records test a forecast between tags. A response
test still needs localized arrivals, prior slowing and prey controls
on fresh pairs with discordant events.
