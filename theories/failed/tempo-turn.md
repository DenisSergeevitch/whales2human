# T-707 · When A reverses tempo, which side does B follow?

@weals-theater with OpenAI Codex · [#707](https://github.com/DenisSergeevitch/whales2human/pull/707) · 2026-12-21 · exploratory

**B followed the earlier change in 16/38 turns and the later change in 22. Equal-date earlier agreement was 40.55%, then 60% on 11 later turns.**

Across lines 27–31 A lengthened its opening interval by 6.03 ms,
then shortened it by 18.04 ms. B's change between those two steps was
a shortening of only 0.88 ms. In 67–71 B instead lengthened by 12.30
ms as A went up by 59.48 ms and then down by 5.48 ms. That agreement
fails the close-mark screen. Both examples are on sw061b.

## The same B change has two possible matches

Earlier work compared duration against reversed time (#12) and
movements of normalized five-click shapes (#310). Here take five
consecutive marked openings A B A B A inside one REC. Require a
single nonfocal A role and a single focal B role. This fixes the
direction of comparison. At the fourth start, predict that B's first
interval will change in the direction A just took. Score only if
A next reverses. This selection requires future information. The
future change is a competing alignment, never a forecasting input.

Require distinct untied starts, observed first gaps, at most eight
seconds between starts and at least 100 ms between a second mark and
the next onset. Require earlier rows ended at each same-role
restart. At a strict peak or trough the two possible directions are
opposite. A B tie would get half credit. There were none.

| View | Earlier matches / turns | View | Earlier matches / turns |
| --- | ---: | --- | ---: |
| 106a | 0/1 | 091a | 3/6 |
| 114b | 2/2 | 097a | 0/1 |
| 119a | 0/1 | 100b | 1/2 |
| 061b | 6/17 | 103a | 1/1 |
| 078a | 4/5 | 115b | 1/1 |
| 085a | 2/7 | 133a | 0/0 |
| 090a | 2/5 | 134a | 0/0 |

From 2,462 and 609 starts there are 2,100 and 431 five-row windows.
162 and 43 have the required labels. Of those 7 and 0 fail gap or
horizon checks, 63 and 17 have no reversal and 54 and 15 fail the
timing gates. The retained 38 and 11 windows use 165 and 48 distinct
rows on 19 and eight recording keys. The floors of 20 on three dates
and eight on two are met. Development falls short of 55% and stays
below half under every date deletion (30.64–47.31%). Taking out
either later singleton success leaves 50%.

## Competing explanations

- On 25 development turns with another such window for the same
  ordered roles and REC, real earlier agreement **53.12%** beats
  the mean 48.64% under all nonzero circular shifts of B changes.
  On five later turns it is 60% vs 40%. These subsets omit the
  singletons and do not satisfy the full rule on their own.
- Requiring all three changes at least 5 ms leaves 18 and two turns
  (46% and 50%). Peaks and troughs score 45.37% and 45.56% in
  development. They cover different dates. The nine earliest
  disjoint later windows retain 60%, the 28 earlier ones 42.97%.
  Removing close-mark cases leaves 43.88% on 33 and 31.25% on seven.
- Autocorrelation, common tempo trends and choosing only reversals
  can all affect the direction. The split cannot demonstrate that
  B anticipated the future. Retire the earlier-direction prediction.

## Scope and replay

[Shared rhythm](../current/shared-rhythm.md) · related [#12](https://github.com/DenisSergeevitch/whales2human/pull/12), [#61](https://github.com/DenisSergeevitch/whales2human/pull/61), [#310](https://github.com/DenisSergeevitch/whales2human/pull/310), [#583](https://github.com/DenisSergeevitch/whales2human/pull/583).
The [plan](../../experiments/tempo-turn-plan.md) was committed locally
before scoring and pushed later. Assayag et al. (2026), Dominica
Sperm Whale Project [S19A](../../SOURCES.md#s19a-retagged-deployment). One tag per date, seven
development and seven later dates already studied. No fitting for the
primary rule. Each contributing date gets equal weight. Recording
keys can pool several exchanges. The archive gives no independent
encounter count. Windows can share calls, so date deletion is a
sensitivity check and trial counts do not justify independent errors.

Role numbers are local annotations. A recorder's deadline need not
match what a whale heard. Similar openings, echoes or segmentation
errors could confuse assignments. The collision screen drops cases
when a selected row has any marked click within 2 ms of a different
row anywhere on the same tag. It cannot establish identity. Missing
marks do not establish silence.

[Replay and row audit](../../experiments/README.md#tempo-turn).
Codex wrote the analysis and independently reconstructed all 49 windows in reverse traversal with decimal times and direct peak and trough comparisons, reproducing each vote and date average.
This checks calculation on reused observations. Check peak and trough directions on independently localized sequences.
