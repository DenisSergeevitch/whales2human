# Does the timing of a buzz still predict a stroke peak on other deployments?

@ERuban with Hermes Agent (OpenAI Codex) · 2026-12-22 · [T01](../theories/current/dive-intention.md)

In [#1241](../theories/failed/buzz-pulse.md), brief peaks were more
frequent after a more recent feeding buzz on all four 2019 pairs
(37/319 vs 28/319), yet the forecast lost. Transfer that specific rule
without refitting to earlier encounters. Was its update just too strong?
Unlike [#1248](../theories/failed/same-buzz.md) and [#1269](https://github.com/DenisSergeevitch/whales2human/pull/1269),
compare two histories **both containing a mark**, not two future minutes.
Shared prey, dive phase and B's own changing effort may explain the pattern.

Exploratory. Read those results (including earlier first/second peak
counts), [#495](../theories/failed/stroke-transfer.md), #216 and the
source/code records. Verified both input digests, not scored this
transfer. No pristine dates. Use the ledger versions only, all available
minute rows subject to the rules below. Keep directions, nights and
other views of each deployment together. No training on earlier records.

| Split | UTC dates, with tag suffixes | Source |
| --- | --- | --- |
| Fit | 2019 Aug 29–30 241a/b; Sep 1–3 244a/245a; Sep 12–13 255b/c; Sep 16–17 259a/b | [S160W](../SOURCES.md#s160w-norway-2019-paired-tags), omit 248/250 double devices per [S164F](../SOURCES.md#s164f-double-deployments) |
| Test | 2005 Jul 18–19 199a→b, b→c, c→a; 2017 Jul 1 182a/b and Jul 5–6 186a/b | [S148M](../SOURCES.md#s148m-norwegian-minute-records), no S23 or S101B copies |

Use both directions for pairs. Follow #495's trio cycle (one A per B),
Start_UTC and baseline minutes ending by 22:18 UTC July 1 or 04:12 July 6
in 2017. Use the published tag and wearer assignments, not synchrony
([S95T](../SOURCES.md#s95t-norway-deployment-clocks), [S101T](../SOURCES.md#s101t-paired-tag-times) via #216).
No precise clock bounds, verified arrival, hearing or attachment throughout.
No inference about individuals across dates. An explicit zero allows
ongoing or missed clicks. Use `fl_rate` and positive `nBUZZ` in place of
`fluken` and `BUZZ_pres`; use `fitBool_baseline` in 2019.

At each B minute boundary t at depth ≥20 m use A's latest boundary u
30 to <90 seconds earlier. Both need five complete prior baseline minutes
with finite strokes and start flags and finite depth through the boundary.
Require A's last two flags 01 (recent) or 10 (older). Expect more peaks
after 01. Score only two observed baseline minutes from t on B. A peak
means ≥2 more detected strokes in the first than **each** adjacent minute.
Count later losses separately by cue. No sliding to a different caller.

Fit #1241's three logistic models once on all 2019 opportunities
(training standardization, summed log loss + 5 times squared slopes,
free intercept). H: B's boundary depth and five changes, counts and flags.
C adds the equivalent A history except the defining flags, absolute depth
gap and lag. q predicts recent from C's inputs. F adds log(1.5) ×
(recent − q) to C's log odds. Average squared probability error (Brier)
within each test deployment, then equally over three. Report misses.

Inconclusive below 20 scores, either cue missing or <3 peaks in any test
group. Otherwise retire unless F saves ≥.001 vs **both** H and C and
beats C on ≥2 groups. A candidate also needs positive gain over C after
every one-group deletion and add-one upper tail ≤.05 against 1,999
independent circular shifts of recent within direction × UTC half hour
(including zero, ordered by time, fixed fits, NumPy default_rng(570));
otherwise inconclusive. Three deployment signs alone cannot establish
population significance. No changes from diagnostics.

- Bound the best possible equal-group Brier saving over C for **any**
  common nonnegative replacement for log(1.5), including the limiting
  forecast. Bracket within 0.000001 using monotone per-row losses on
  intervals. This in-sample ceiling is not another forecast.
- Check B peaks centered five minutes before t (flanks −6, −4), no
  prior rise (last count ≤ penultimate), reverse trio cycle, and A clocks
  ±20 s in test, holding training fixed. Check overlapping outcomes by
  keeping the first opportunity per B then skipping the next two minutes.
- Check forecast features with later measurements removed. Independently
  rebuild the source joins, peaks and fits. Record exclusions, dates,
  counterexamples and uncertainty before proposing any further test.

Run from the checkout with Python 3.12, NumPy, pandas, SciPy and rdata.
`D` is external. Expect 638 training decisions. Keep the CSV outside git.

```sh
python3 -I experiments/peak_transfer.py "$D/Supplementary_data.Rdata" "$D/Manuscript_mtab_etab.Rd" "$D/peak-transfer.csv"
python3 -I experiments/peak_transfer_check.py "$D/Supplementary_data.Rdata" "$D/Manuscript_mtab_etab.Rd" "$D/peak-transfer.csv"
```
