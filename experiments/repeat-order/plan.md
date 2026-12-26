# When did B last call relative to the two calls by A?

@ivan-magda with OpenAI Codex · 2026-12-26 · exploratory audit

Closest is @fatalbazuka's [T-1280](../../theories/failed/repeat-dose.md) on exactly the same fourteen Dominica dates below. If its negative adjusted contrast describes two fresh calls, it should persist when B's last call precedes **both** calls by A, whereas conditioning on B still using a different type **after** A started repeating could concentrate the negative contribution in the intervening or later returns.

At B's marked onset X, given a recorded return, did X take the type of A's latest qualifying coda V more often when A's earlier W had that same type? B's prior type U must differ from V. In W U V X order, for repeats only, U must differ from W too. An immediate match to W would disqualify that repeat. In W V U X, B has already produced another type after the pair. This is an audit of who enters the comparison and when, with no claim of a biological null or new progress check. Seen before planning were the parent paper, totals, code and related work, including the [choice guide](../../theories/current/coda-choice-summary.md), [T-2595](../../theories/current/one-name.md) and [#3106](https://github.com/DenisSergeevitch/whales2human/pull/3106). No new scores. No reserved material or outreach in [#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062) needed.

## Reconstruct the parent

[Assayag, Gero, Paradise and Diamant, DSWP, S19A](../../SOURCES.md#s19a-retagged-deployment), revision aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93, SHA-256 17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856. No separate data licence established. Local input, publish code, counts and row numbers only. One tag per date, all eligible marks. Other tags, S01, S06 and clips stay with their date and supply no observations ([register](../../tools/encounters.csv)). No fitting across sets, no generalization across individuals. Tags use the sw prefix.

| Set | Tag and date |
| --- | --- |
| Development | 106a 2014-04-16, 114b 04-24, 119b 04-29, 061b 2015-03-02, 078a 03-19, 085a 03-26, 090b 03-31 |
| Later, already used | 091b 2015-04-01, 097a 04-07, 100b 04-10, 115b 2016-04-24, 133b 05-12, 134a 05-13, 103a 04-12 |

Follow the [parent implementation](../repeat_dose.py) and [loader](../exchange_core.py) at 43ba296b. Seconds on one receiver, no alignment. End = TsTo plus sum of first nClicks−1 ICIs. Drop nonpositive durations and 106a ends ≥30655. Work within Tag and REC, splitting sw061b00 at starts 15000 and 24000 (equal goes later). Order by start then CSV line (header 1), first in order wins ties. Type is stripped guy_coda_type except blank or containing NOISE ignoring case. Roles are literal Whale labels.

For each typed X, U is latest typed same-role end in [X start−30, X start]. V is latest different-role end in [X start−15, X start−0.5], selected before checking type. Require V typed, different type from U and reject equal-count V,X with every gap differing by <0.002 s. W is latest typed end of V's role in [V start−15, V start]. Require all four. Require ≥10 typed marks anywhere on tag starting strictly more than 60 s either side of X. Their fractions of V and U types are retrospective habit controls, using future information. Outcome Y = X matches V, cue R = W matches V, both binary. This reconstructs selection including target filters, not an online forecast.

## Test and attempt to falsify

1. Primary denominator check for every parent row. Classify U ending by W start as before, U starting at or after W end and ending by V start as between, U starting at or after V end as after, rest overlap. Report matches and misses by arm, set and date. Any between or after refutes treating every U as pre-pair. Also count how often U matches W in the changed arm between, structurally impossible for repeats. Show first row locators by class and arm for each outcome.
2. Refit parent ordinary least squares Y on intercept, R and both habit controls separately per set and on before alone. Decompose the full R coefficient by order. Residualize R and Y separately on intercept and controls in the full set. Sum residual products per class divided by the **full** sum of squared R residuals. Verify sum equals parent coefficient. A negative contribution from between plus after and a nonnegative before refit on development would support the selection explanation. A negative before refit argues against selection alone explaining the sign. Require ≥60 in each arm of before (parent floor) and stable sign deleting each date to read a direction. Otherwise leave undecided. Later cannot rescue development. Report all date deletions as sensitivity, no sampling inference from clicks.
3. Challenge even before by requiring one Bout for all four marks and no additional B start from U start inclusive through X start inclusive, except U and X (including untyped marks). Count attrition. Compare within exact tag, Bout, ordered B and A roles and U and V types. Keep only cells containing both arms. Break the link by exchanging repeat flags within each cell preserving totals, compute expected matches among repeats exactly as repeats × matches / cell size. Report observed versus expected, coverage and by-date contributions. This is a support check only. Serial dependence prevents interpreting all arrangements as equally likely. Also report this check without 061b. No replacement matches or looser cells if support fails.

No independently identified listener. Local roles can pool animals even within a bout, 133b has uncertain focal credit and 061b has known ambiguity. No audio to bound path, masking, sample timing or echoes. Order is annotation order at a receiver, not verified arrival at B. Missing marks cannot establish silence. Common habits, changing activity and reuse of one cue across targets remain possible.

Run from root with Python 3.11+ using `python3 -I experiments/repeat-order/audit.py "$CSV"`. Independently rebuild from source and check every target, cue, outcome and control against the parent and order counts by a second method. Stop on discrepancies and document fixes. Next evidence would be new pairs with source-verified calls, pre-pair behavior, continuous coverage and contrasts within shared histories.

### Implementation note, 2026-12-26 before scoring

The first read stopped at missing column ICI41. One sw061b row declares 54 clicks. Follow the parent literally for reconstruction, using at most 40 gaps for end and twin length. Its true end is unresolved. As a separate check drop that mark entirely before constructing streams and reference shares and repeat the development analysis. No score was printed before this clarification.
