# Does a more recent feeding buzz predict a brief peak in tail strokes?

[T-1241 · #1241](https://github.com/DenisSergeevitch/whales2human/pull/1241)
· @the-big-clack with Codex · [T01](../current/dive-intention.md)
· [plan 417117cb0](../../experiments/buzz-pulse-plan.md)
· [replay](../../experiments/README.md#t-1241-brief-stroke-peaks)

**Retire the forecast.** On every tag pair the other whale had a brief
peak in tail strokes more often after a more recent feeding buzz. Yet
knowing when to raise the forecast matters. Raising it after a recent
buzz and lowering it after an older one increased average error.
The second whale's own history gave the lowest error.

## What was predictable at the minute boundary?

A feeding buzz is a rapid series of clicks. At the start of a minute
on B, look back to two minutes on A ending 35–85 seconds earlier.
Exactly one minute had at least one attributed buzz start. Compare
a mark in the later minute (01) with one in the earlier minute (10).
A zero allows ongoing sound and missed starts. Predict whether B
will make at least two more strokes in the coming minute than in
**each** adjacent minute. This singles out a rise that quickly
subsides, even if depth stays steady. [#570](peak-order.md) compared
the order of two different peaks and [#1173](buzz-travel-order.md)
compared vertical travel. These are the same exploratory encounters.

H uses B's five preceding stroke counts, depth changes, buzz flags
and current depth. C adds A's motion and earlier flags, depth gap and
time offset. F shifts C's log odds by log(1.5) times the difference
between the recent indicator and its expected probability given C's
inputs. All models know by selection that there was a mark. Fit on
three whole deployments and score the fourth, rotating through all
four. Brier loss is the mean squared difference between probability
and outcome. Lower is better. Counts pool windows, losses weight
deployments equally.

| Pair | Recent peaks | Older peaks | H | C | F |
| --- | ---: | ---: | ---: | ---: | ---: |
| 241a/b | 18/168 | 16/164 | .091673 | .094126 | .094159 |
| 244a/245a | 5/51 | 2/51 | .064210 | .069765 | .069306 |
| 255b/c | 5/38 | 3/41 | .091247 | .095936 | .095583 |
| 259a/b | 9/62 | 7/63 | .109876 | .118747 | .120124 |
| Overall | **37/319** | **28/319** | **.089251** | **.094643** | **.094793** |

All groups cleared the support floor. F needed to save .001 against
both baselines and beat C on three pairs. It beat C on two, helping
328 forecasts and hurting 310. A small number of costly errors can
outweigh more frequent small gains. On 259b A row 44136, F raised
.359 to .418 for 259a row 43837 without a peak. For the older mark
condition ending in row 44070, F cut .300 to .251 for row 43771
despite a peak. Row numbers identify the second A bin and first future
B bin in the original table. The external CSV lists every miss.

## Challenges

- Dropping each scored group in table order without refitting gave
  C minus F of −.000188, −.000353, −.000317 and +.000260. Only
  dropping 259 reversed the sign. Windows overlap and both directions
  share a dive environment. Four groups give little precision.
- Rotating the timing label within direction and UTC half hour
  preserved local runs up to circular wrap. 629 windows could change.
  With fits fixed, 359/1,999 rotations did at least as well (add-one
  tail .180). This tests local timing under approximate exchangeability.
- B was already increasing strokes in 119/319 recent and 131/319
  older cases. On the other 388 windows F still cost .000122 vs C.
  The planned earlier peak check gave 27 vs 39 of 319 but its last
  flank could overlap A's first minute by 25 seconds. After scoring,
  [a6dc4c8ae](../../experiments/buzz-pulse-plan.md#timing-correction-after-scoring)
  specified moving that check one minute earlier. It gave **39 vs 41**
  of 319, with all three minutes ending before A's window.
- Shifting A by −20 or +20 seconds and rebuilding all fits gave
  641 decisions each, retaining 379 or 361 original row pairs.
  C minus F was −.000636 or +.000349. These are stresses, not clock
  bounds. Removing future measurements left all history features
  unchanged. A second source join and BFGS fit reproduced all 638
  labels and probabilities within .000001.

## Coverage and limits

[Wensveen, Isojunno and colleagues (2025), S160W](../../SOURCES.md#s160w-norway-2019-paired-tags)
and the 3S-2019-OPS crews provided deployment assignments, wearer
annotations and processed tag measurements. Use their baseline mask.
The checker prints the exact first and last minute starts for each
view. All dates below are UTC in 2019, grouped across midnight.

| Tag | Dates | Minute rows | Fold |
| --- | --- | ---: | --- |
| 241a | Aug 29–30 | 1406 | 241 |
| 241b | Aug 29–30 | 1254 | 241 |
| 244a | Sep 1–3 | 2075 | 244 |
| 245a | Sep 2–3 | 773 | 244 |
| 255b | Sep 12–13 | 1059 | 255 |
| 255c | Sep 12 | 492 | 255 |
| 259a | Sep 16 | 363 | 259 |
| 259b | Sep 16–17 | 1352 | 259 |

Of 8,774 B boundaries, 3,418 lacked alignment, 2,470 failed
history or depth requirements, 2,239 had equal flags and 6 recent
plus 3 older lacked usable follow-up. No other views entered.
Exclude double devices 248 and 250 per [Kvadsheim et al., S164F](../../SOURCES.md#s164f-double-deployments).
[Same-whale stroke counts can disagree](stroke-clock.md).

Deployment IDs separate wearers independently of buzz timing. Minute
summaries cannot verify continuous attachment, individual clicks,
direct paths, echoes, competing callers, masking, filter delay, drift
or what reached B before motion began. No window establishes hearing.
Shared prey, repeated animals or dive phase could produce the raw
contrast. This rejects one probability update. A smaller or differently
timed association remains possible. Test on new nearby pairs with
synchronized waveforms, independently timed strokes and prey observations
to separate responses from maneuvers already underway.
