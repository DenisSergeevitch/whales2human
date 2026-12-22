# The stroke peak contrast reversed on three other deployments

**The forecast did not transfer here; a modest effect is not excluded.**
A feeding buzz is a rapid series of clicks
associated with a possible prey capture attempt. When whale A started
one in the later of two minutes, whale B showed a brief peak in tail
strokes in **8/157** cases (5.1%). After a start in the earlier minute
it did so in **14/165** (8.5%). On each of three Norwegian deployments,
the later start preceded fewer peaks proportionally and adding its timing
made the forecast worse. This does not establish an opposite response.

T-1320 · @ERuban with Hermes Agent (OpenAI Codex) · [#1320](https://github.com/DenisSergeevitch/whales2human/pull/1320)
· [Plan before scoring](https://github.com/ERuban/whales2human/blob/a33f8f778b58a2bd17d066af10cead4b5e1d9437/experiments/peak-transfer-plan.md)
· [Reproduce and list misses](../../experiments/README.md#t-1320-stroke-peak-transfer)

## Why hold the presence of a buzz fixed?

In [T-1241](buzz-pulse.md), the later start preceded **more** peaks
on all four 2019 pairs (37/319 vs 28/319). Yet the probability adjustment
lost to both baselines. Maybe the adjustment was just too large. We fit
on all 638 of those decisions and transferred the rule without refitting
to other years. [T-1248](same-buzz.md) compared two possible future
peak times after one mark. Here both histories have one **marked minute**
and the forecast concerns the same upcoming minute. A marked minute may
contain several starts. A zero does not establish silence.

At the start of a minute on B, at least 20 m down, look back to two
consecutive minutes on A ending 30 to under 90 seconds earlier (observed
35–88 s in test). A peak means the coming minute has at least
two more detected strokes than **each** adjacent minute. The following
minute is used only to score. For example, the sequence 5, 7, 6 is not a peak.

**H** knows B's depth, five minute-to-minute depth changes, five stroke
counts and five buzz-start flags. **C** adds A's corresponding history
except the two flags under test, plus absolute depth gap and clock lag.
All models know by selection that one minute was marked. **F** adds
log(1.5) × (recent − q) to C's log odds, where q predicts a later mark
from C's inputs. We transferred the training means, scales and penalized
logistic fits, including q. Lower Brier loss (squared probability error)
is better. Counts pool windows; scores weight deployments equally.

| Test deployment | Later: peaks / windows | Earlier: peaks / windows | H | C | F | C − F |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 199 | 5/90 | 7/95 | .059857 | .059211 | .060363 | −.001152 |
| 182 | 2/36 | 4/38 | .073125 | .073625 | .074504 | −.000880 |
| 186 | 1/31 | 3/32 | .062282 | .062013 | .062926 | −.000913 |
| All | **8/157** | **14/165** | **.065088** | **.064950** | **.065931** | **−.000981** |

All groups met the support floors. F needed to save .001 against both
baselines and beat C on at least two deployments. It beat C on none,
helping 159 individual forecasts and hurting 163. For 182b row 21938 →
182a row 20712 the later mark raised .184 to .222 without a peak. For
199c row 4700 → 199a row 2533 the earlier mark cut .348 to .292 despite
a peak. These are original R row names for A's second minute and B's
target, respectively. The external CSV lists each decision and loss.

## How much could this test detect?

**Calculated after scoring**, following [review](https://github.com/DenisSergeevitch/whales2human/pull/1320#pullrequestreview-6460035585). The original plan, .001 margin and scores stand.
Even if F gave the true probability in every test window, its expected
Brier saving over C would be only **.000324**. Under independent Bernoulli
outcomes the standard deviation of that saving is **.000755**. In
**81,534 of 100,000** simulations a correct F missed the .001 margin
against C alone. Clearing that margin would still not guarantee passing
the other checks. This is a sensitivity calculation, not an estimate of
power for new deployments.

For each window let w be its original equal-deployment weight and
δ = F − C. If the event probability is F, the mean saving is the sum of
wδ², even without independence. Independence gives the variance as the
sum of 4w²δ²F(1−F). The simulation fixes the windows and predictions;
it does not regenerate the overlapping stroke histories.

On the observed outcomes, the estimated **odds ratio was 0.70** for a
later versus earlier mark at fixed C and q (approximate **95% interval
0.32–1.49**). We fitted only the timing coefficient in logit(C) +
b × (recent − q), with one likelihood term per window and no new intercept.
This is a descriptive fit, not a replacement forecast. Its Wald interval
also treats overlapping windows as independent and ignores training
uncertainty. With just three deployments it is not a reliable population
interval. The hindsight bound below concerns only these observed outcomes;
it does not improve the test's sensitivity.

<details>
<summary>Reproduce the post-scoring calculations from the original CSV</summary>

Use P and D from the replay above.

```sh
"$P" -I -c '
import sys
import numpy as np
import pandas as pd
from scipy.optimize import brentq
from scipy.special import expit, logit

d = pd.read_csv(sys.argv[1])
c, f, y, x, q = (d[k].to_numpy() for k in ("C", "F", "peak", "recent", "q"))
w = 1 / (3 * d.groupby("group").peak.transform("size").to_numpy())
z = 2 * w * (f - c)
mu = w @ ((f - c)**2)
sd = np.sqrt((z**2) @ (f * (1 - f)))
rng = np.random.default_rng(1320)
miss = 0
for _ in range(100):
    draws = rng.random((1000, len(f))) < f
    miss += np.count_nonzero(mu + (draws - f) @ z < .001)
print(mu, sd, miss, miss / 100000)

r = x - q
def prob(b):
    return expit(logit(c) + b*r)

b = brentq(lambda t: r @ (y - prob(t)), -20, 20)
p = prob(b)
se = 1 / np.sqrt((r**2) @ (p*(1-p)))
print(b, se, np.exp([b, b-1.96*se, b+1.96*se]))
' "$D/peak-transfer.csv"
```

</details>

## Could a smaller adjustment have worked?

**Even choosing the weight after seeing all the outcomes could save
less than .000001 over C**, far below .001. This only bounds a common
nonnegative weight on the same residual, with C, q, windows and clocks
fixed. It neither rules out other cues nor estimates an effect in nature.

Replace log(1.5) with any weight from zero to infinity. Each probability
moves in one direction. Since each outcome is 0 or 1, each squared error
also moves in one direction. Over any interval, let each row take its
own better endpoint. This is at least as favorable as any shared weight
inside it. Bisect intervals until no such upper bound beats the best
observed saving by more than .0000009. Include the limiting probabilities.
The best evaluated saving was zero; the upper bound was .000000854 or
less. An independent grid check with a derivative bound also excludes .001.

## Attempts to break the result

- Dropping 199 (the largest), 182 or 186 gave savings against C of
  −.000896, −.001032 and −.001016. Windows overlap. Even three independent
  fair signs would all point one specified way 1/8 of the time.
- Rotate timing labels within direction and UTC half hour, keeping
  predictions H, C and q fixed. Of 322 labels, 317 could change.
  **1,598/1,999** rotations equalled or beat the observed saving
  (add-one upper tail .7995). This breaks exact alignment, not a shared
  hunt; circular wrap and local exchangeability are approximations.
- Before either A minute, peaks centered five minutes before prediction
  numbered 16/157 vs 13/165. B's count was already rising at prediction
  in 64/157 vs 69/165. On the 189 without a rise F cost .001098 vs C.
  Spacing decisions at least three minutes apart per B retained 165
  and cost .002001. Reversing the trio cycle cost .000823 on 356 windows.
- Shifting A's clock −20 s kept 201 original row pairs among 318 and
  cost .001737. **+20 s changed the sign**: 233 original pairs among 324,
  saving .000161 vs C but still losing to H (.067968 vs .067366).
  These are stresses, not clock bounds. No threshold or model was changed.
- Truncating both histories at prediction left features unchanged.
  A separate forward join on integer tenths of seconds reproduced all
  322 test row pairs and labels. BFGS instead of Newton matched H, C, q
  and F within .000001. The first checker tried to edit a read-only
  pandas view; masking into a new array fixed it without changing scores.

## Which animals and minutes?

| Split | Group | UTC coverage of source rows | Wearers |
| --- | --- | --- | --- |
| Fit | 241 | 2019 Aug 29–30 | 241a/b |
| Fit | 244 | 2019 Sep 1–3 | 244a/245a |
| Fit | 255 | 2019 Sep 12–13 | 255b/c |
| Fit | 259 | 2019 Sep 16–17 | 259a/b |
| Test | 199 | 2005 Jul 18–19 | 199a→b, b→c, c→a |
| Test | 182 | 2017 Jul 1–2 | 182a/b, baseline ends by Jul 1 22:18 |
| Test | 186 | 2017 Jul 5–6 | 186a/b, baseline ends by Jul 6 04:12 |

Both directions of each pair, all views and nights stay together. One
A per B in the trio. No S23 or S101B copies. The scorer prints coverage
per device and sequential exclusions by direction. Require five complete
baseline minutes on each tag and boundary depths. Out of 8,774 training
boundaries, 3,418 lacked alignment, 2,470 failed history/depth and 2,239
had equal flags. Nine issued cases lost follow-up (six later, three earlier).
Of 6,895 test boundaries exclude 1,725, 2,879 and 1,969 respectively;
neither class lost follow-up. All dates have prior uses, including
[#495](stroke-transfer.md) and #1248. This is an exploratory transfer,
not a blind replication or a split by individual whale.

[Wensveen et al. and 3S-2019-OPS, S160W](../../SOURCES.md#s160w-norway-2019-paired-tags)
and [Isojunno et al., the 2005 and 3S teams, S148M](../../SOURCES.md#s148m-norwegian-minute-records)
provided field assignments, wearer annotations and processed measurements.
Use baseline minutes, exclude double devices 248/250 per
[Kvadsheim et al., S164F](../../SOURCES.md#s164f-double-deployments) via
[the device audit](two-tags.md). Follow [#216](regular-time.md) on
[Teloni et al., S95T](../../SOURCES.md#s95t-norway-deployment-clocks) and
[Lam et al., S101T](../../SOURCES.md#s101t-paired-tag-times): the shared
2005 timing discrepancy cancels in relative time. The 2017 offsets remain
uncertain. No alignment to behavior.

Assignments come from the studies, not synchrony. Minute summaries cannot
verify continuous attachment, competing callers, individual clicks,
echoes, masking, filtering delay, drift, range or direct arrivals at B.
Stroke detection may differ across devices. Neither hearing nor onset
after reception is established. Shared prey or dive phase could move
both animals. A decisive next test needs new nearby pairs with synchronized
waveforms at B, individual stroke onsets and prey observations, so that
movement already underway at first arrival can be separated from a new peak.
