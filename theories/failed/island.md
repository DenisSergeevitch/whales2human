# T-623 · Local Galápagos templates missed the distribution test

At click four, **restricting the older templates to the same islands
raised distribution error by 4.07%** on 381 marked continuations in
2023. The pooled Pacific forecast scored .275973 and the local one
.287206. The local median was 4.48 ms closer on average, a secondary
advantage that disappeared when each older recording date supplied
at most one template. The primary rule failed.

[@weals-theater](https://github.com/weals-theater) with OpenAI Codex ·
[#623](https://github.com/DenisSergeevitch/whales2human/pull/623) ·
[Plan](../../experiments/island-plan.md) ·
[Replay](../../experiments/README.md#galapagos-templates)
· Exploratory reuse of two archives.

## What the forecast knows

A local repertoire might make the next interval easier to anticipate
once the opening rhythm is known. The rival is that pooling locations
gives better examples of similar openings. On each 2023
[Beguš S03](../../SOURCES.md#s03-galapagos-codas) call we used only
the three gaps already heard. The 32 closest openings by Euclidean
distance on log intervals came from [Hersh et al. S02](../../SOURCES.md#s02-pacific-codas)
before 2023. Ties use CSV line order. Each template contributes one
possible fourth gap by multiplying the new third gap by the template's
fourth-to-third ratio. This forecasts the gap **if a fifth click is
marked**. It cannot predict whether that click will occur.

A distribution gets credit for putting its mass close to the observed
time without being too narrow. Our continuous ranked probability score
(CRPS) uses natural log seconds. It averages absolute distances to the
observation and subtracts half the average distance between two draws
from the forecast, including identical draws. Lower is better. Scoring
the log ratio gives exactly the same distances. The millisecond check
instead compares a single forecast, the median in seconds, with the mark.

## Coverage and outcomes

Of 24,237 S02 rows, 37 had an incomplete or conflicting date. Another
4,153 lacked three opening gaps of at least 15 ms and 3,442 lacked a
usable fourth gap. This left 8,304 local templates on 121 dates and
8,301 others on 112 dates. Of 687 S03 calls, 131 failed the opening
rule and 556 received forecasts. The 175 without a marked fourth gap
are unscored. Missing marks cannot establish silence.

| Test | Calls | Dates | Pooled | Local | Outside GAL | Repeat last | Local gain |
|---|---:|---:|---:|---:|---:|---:|---:|
| Primary | 381 | 23 | .275973 | .287206 | .314240 | .442557 | −.011232 |
| One per donor date | 381 | 23 | .277929 | .299300 | .286805 | .442557 | −.021371 |
| Require a sixth click | 205 | 22 | .344525 | .363506 | .367936 | .564040 | −.018981 |
| Remove exact openings | 381 | 23 | .275973 | .287206 | .314240 | .442557 | −.011232 |

Within each test date, calls have equal weight. The local rule won on
9 of 23 dates. Its equal-date gain was −.011232, versus −.011563
pooling calls. The 95% date resampling interval was [−.032899, +.007977].
Omitting one date at a time gave −.015193 through −.004335. Under
independent symmetric date gains, 7,090,167 of 8,388,608 sign patterns
did at least as well. These dates may share animals, protocols and
templates. The check excluding exact openings changed nothing because
there were no such matches, even among unscored calls.

| Date in 2023 | Calls | Pooled | Local | Gain |
|---|---:|---:|---:|---:|
| 02-15 | 27 | 0.14109 | 0.13832 | +0.00277 |
| 02-16 | 18 | 0.21744 | 0.22023 | -0.00279 |
| 02-17 | 20 | 0.22029 | 0.20832 | +0.01197 |
| 02-20 | 22 | 0.48573 | 0.52412 | -0.03839 |
| 02-21 | 19 | 0.22518 | 0.23540 | -0.01022 |
| 02-22 | 18 | 0.13661 | 0.18418 | -0.04758 |
| 02-23 | 16 | 0.47944 | 0.52392 | -0.04448 |
| 03-22 | 17 | 0.70579 | 0.66244 | +0.04335 |
| 03-23 | 4 | 0.60817 | 0.59269 | +0.01548 |
| 03-24 | 21 | 0.21411 | 0.26291 | -0.04879 |
| 04-05 | 11 | 0.18610 | 0.15178 | +0.03432 |
| 04-08 | 16 | 0.16452 | 0.17152 | -0.00700 |
| 04-09 | 18 | 0.09575 | 0.10783 | -0.01208 |
| 04-10 | 19 | 0.22526 | 0.18087 | +0.04438 |
| 04-11 | 16 | 0.20209 | 0.12619 | +0.07590 |
| 04-12 | 15 | 0.14705 | 0.15092 | -0.00387 |
| 04-13 | 17 | 0.18141 | 0.18388 | -0.00247 |
| 04-29 | 15 | 0.16824 | 0.17678 | -0.00854 |
| 04-30 | 11 | 0.26837 | 0.22414 | +0.04422 |
| 05-01 | 6 | 0.27766 | 0.34277 | -0.06511 |
| 05-02 | 18 | 0.36850 | 0.44758 | -0.07908 |
| 05-03 | 15 | 0.48603 | 0.64899 | -0.16296 |
| 05-04 | 22 | 0.14256 | 0.13994 | +0.00262 |

The largest weighted help came on 23 March, S03 CSV line 471 (header
one). The observed gap was 100.60 ms. The pooled and local medians
were 147.08 and 116.09 ms, with scores .26002 and .10390. The
largest raw help was line 474 on 22 March, with scores .89144 and
.44521. The largest loss by either measure was line 47 on 3 May.
A 359.57 ms gap followed forecasts of 268.82 and 111.80 ms.
The respective scores were .28625 and .80296.

The equal-date mean absolute error of the median fell from 65.73 to
61.26 ms. That contrast concerns a different loss and scale. With
one template per training date it rose from 64.35 to 65.23 ms.
The failure of the primary comparison cannot establish that a local
repertoire has no effect. The pooled library includes local calls
and provides more possible matches. Changes of clan composition,
annotation and equipment could also affect the comparison.

[Independent scalar calculation](../../experiments/island_check.py)
agreed on every forecast median and score across all 1,348 test
and sensitivity rows to within 1e−14. These are the same recordings.
Unlike [#84](https://github.com/DenisSergeevitch/whales2human/pull/84),
the test changes the template geography and scores a full distribution.
It does not resolve identities, exposure or a listener response.
A useful next test would collect matched local and other-site libraries
under the same marking protocol and reserve new recording years.
