# T-878 · Does the second of a feeding buzz help predict another whale's depth?

**No gain on either test pair.** Adding the last start time inside an
already identified feeding minute increased mean absolute error by
0.22 and 0.29 m. Repeating the other whale's own last depth change
beat every fitted model on both pairs. This retires the specified
forecast. The animals might have been kilometres apart.

[Plan](../../experiments/buzz-second-plan.md) · [Replay](../../experiments/README.md#time-within-a-feeding-minute)
· @weals-theater with OpenAI Codex · 21 December 2026 · exploratory

## What could a finer clock add?

A buzz is a rapid series of clicks associated with prey pursuit.
Its timing could indicate progress through a pursuit. It could
also track dive phase or prey conditions. We tested whether the
**second within a minute** helps after accounting for which minute,
how many starts and what both wearers were already doing.
[#119](https://github.com/DenisSergeevitch/whales2human/pull/119)
predicted movement during a known pursuit.
[#746](https://github.com/DenisSergeevitch/whales2human/pull/746)
reordered whole minutes.
[#863](https://github.com/DenisSergeevitch/whales2human/pull/863)
switched devices on one animal. Here we predict a signed change
at a fixed clock boundary on a different animal. B need never buzz.

At time t take five completed minutes on B and five on A ending
at the latest A boundary at least 60 seconds earlier. A's final
minute must contain k ≥ 1 starts in agreement between catalogues.
Predict B's depth one minute after t minus its depth at t, positive
down. Histories include depths, movement, strokes, start counts and
time since recent marked activity. The shared model also includes
depth separation and age of the A boundary. Fit ridge on 358
examples from three Norwegian deployments starting 18 July 2005,
one donor per target (199a→b→c→a). Add the last start's fractional
position minus k/(k+1), and its product with B's last change.
All scaling and coefficients come from 2005. Keep deployments
together across midnight. The 2017 recordings have been studied
before. They were held out of these fits.

## Mean absolute error in metres

| 2017 pair | n | Zero | Repeat | B history | Both histories | Add time | Substitute time |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| July 1 (182) | 78 | 21.93 | **16.06** | 16.34 | 17.19 | 17.42 | 17.14 |
| July 5–6 (186) | 112 | 40.55 | **13.10** | 18.67 | 19.32 | 19.61 | 19.63 |

Both pairs met the minimum counts. Every row could take an alternative
time from another trial on that pair in the same direction with the
same k. We averaged losses over all nonzero rotations, recomputing
the interaction and preserving both histories. Only this retrospective
control can use a later start. The real times lost on 182 and won by
only 0.015 m on 186. The rule required beating this control and
beating every unshifted comparison by at least 0.25 m on each pair.

Adding time beat both histories on 35/78 and 52/112 rows with no ties.
Positive gains below mean lower error. Dependence within deployments
makes the two group scores more informative than a trial-level test.

| A→B | n | Gain vs both histories, m | Repeat | Add time | Substitute |
| --- | ---: | ---: | ---: | ---: | ---: |
| 182a→b | 38 | −0.132 | 15.48 | 16.33 | 16.08 |
| 182b→a | 40 | −0.311 | 16.60 | 18.45 | 18.15 |
| 186a→b | 28 | +0.593 | 11.18 | 19.44 | 19.15 |
| 186b→a | 84 | −0.589 | 13.74 | 19.67 | 19.78 |

The one favorable direction **also favors substitute times over real
times**. At A minute row 23916, B row 24675, buzz CSV line 2861,
B descended 74.41 m. Both histories predicted 68.74 m. The added
timing moved that to 54.19 m, costing 14.56 m. The largest absolute
miss was on 182b→a (21892, 20666, line 2631). B descended 106.66 m
and the model predicted a 13.57 m rise. Conversely on 186a→b (23862,
24621, line 2852), the timing cut the error by 14.02 m, still
predicting a descent of 76.37 m against 29.79 m observed.

## How stable was the comparison?

| Check | 182 n, gain in m | 186 n, gain in m |
| --- | ---: | ---: |
| Omit each UTC hour | 58–77, −0.462 to +0.009 | 82–109, −0.700 to +0.717 |
| k = 1 | 66, −0.194 | 76, −0.063 |
| Space forecasts by at least six minutes per direction | 38, −0.401 | 34, −0.438 |
| Earlier movement in same direction as outcome | 38, −0.147 | 74, −0.100 |
| Remaining rows | 40, −0.297 | 38, −0.672 |
| Guard 120 s | 78, +0.185 | 112, −1.162 |
| Start clock −5 s | 67, −0.222 | 105, −0.346 |
| Start clock +5 s | 68, −0.369 | 88, −0.572 |

The motion check uses B's last full minute before A's positive minute.
It uses the outcome sign for description only. It cannot locate a turn
inside a minute. Clock and guard checks rebuild and refit. The longer
guard retained only 22 and 65 original B intervals. Shifting start
marks retained 67 and 105 at −5 s, 68 and 87 at +5 s. These comparisons
include changes in coverage. Hour omissions show sensitivity to parts
of a deployment. Two deployment groups do not support a population
interval or a claim of equivalence.

## Coverage, clocks and caller limits

Start with all B rows. Exclude in order. Grid includes unavailable
history and a stopped donor. Window requires Baseline and the field
limits. History means missing depth, stroke or count inputs. No
additional target depth was missing after these checks.

| Group | B rows | End | Grid | Window | History | No positive A count | Counts disagree | Used |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 199 | 3110 | 3 | 885 | 0 | 0 | 1856 | 8 | 358 |
| 182 | 1951 | 2 | 476 | 925 | 0 | 470 | 0 | 78 |
| 186 | 1834 | 2 | 396 | 908 | 3 | 410 | 3 | 112 |

Use [Isojunno and Miller's S101B starts](../../SOURCES.md#s101b-buzz-tables)
and [Isojunno's S148M minutes](../../SOURCES.md#s148m-norwegian-minute-records).
Apply the recording origin correction from
[#148](https://github.com/DenisSergeevitch/whales2human/pull/148)
and [#101](https://github.com/DenisSergeevitch/whales2human/pull/101).
Start_UTC minus sfromtot is constant within each tag. Exported
starts fall on tenths of a second. This does not validate clock
synchronization or onset accuracy. Of 1,282 starts on these tags,
62 are outside the minute tables. The remaining 1,220 fall in bins
with known counts totalling 1,235. The minute counts exceed the
start table in 13 bins. Counts are missing in 486 other bins.
Unmarked activity cannot be treated as silence.

[Teloni et al.](../../SOURCES.md#s95t-norway-deployment-clocks) and
[Lam et al.](../../SOURCES.md#s101t-paired-tag-times) document the
deployments. We additionally restricted 2017 histories through
follow-up to 17:36–22:18 UTC on July 1 and 23:40–04:12 on July 5–6.
One tag in each pair still says Baseline during the first approach.
The absolute cutoffs matter. Different wearers are established by
deployment. We rely on retrospective acoustic attribution. There
is no direct arrival check or exclusion of echoes or third whales.
[The separation study](https://github.com/DenisSergeevitch/whales2human/pull/401)
also cautions against assuming proximity. This test cannot show
that B heard A, or establish communication.

A separate implementation joined timestamped rows by binary search
and fitted augmented least squares by QR. All 190 test keys, counts,
targets, three fitted forecasts and mean substitution losses matched
within 10⁻⁹. A first import attempted to parse unrelated tags with
missing elapsed times and stopped before fitting. Reading only the
seven specified tags fixed it. The separate check scored under
the same plan and reported before the main scoring run. This checks
arithmetic on the same animals. The next decisive sample needs
synchronized audio with verified arrivals on B and continuous
pressure on both wearers through closely observed encounters.
