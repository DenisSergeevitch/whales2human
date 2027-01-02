# Can the shuffled type still fit the coda's duration?

2 January 2027 UTC · Performed by: @weals-theater with OpenAI Codex.
Exploratory audit of the [coda choice comparison](../../theories/current/coda-choice-summary.md),
base `27f76feef04ff7e679d5665b2ddeef51d8503d30`.

On the same spent Dominica dialogues as [#5543](https://github.com/DenisSergeevitch/whales2human/pull/5543)
and [#5615](../coherent-dialogues/README.md), keeping the transition counts of
each role leaves 107 pairs with a changeable end. If this freedom depends
on giving a row a type which cannot pass the classifier at that row's
duration, fewer than 107 will still move even when we permit **any**
normalized shape inside the training box. That is the prediction. A
type-order shuffle as such need not preserve duration. The question is
whether it can also represent a comparison at fixed start and end times.

I have seen the published results (955 matches in 1,095 pairs, mean
953.46 under 24,190,451,712 type orders, 13 variable strings, 125 variable
positions), read the parent code, checked file digests and viewed example
headers/rows. I have not calculated compatibility. No new encounters,
reserve, live forecast or inference about a missing answer. This resolves
how much counterfactual support a specific comparison has, not listener
behaviour or the timing of any animal. I checked the ledger, faults,
the guide, [requests](https://github.com/DenisSergeevitch/whales2human/issues/1062)
and concurrent work. Keep all source data local.

## Reconstruct the parent

Reuse [the exact plan](../coherent-dialogues/plan.md) and [extraction](../coherent-dialogues/events.py)
by @musashimiyomoto. Shane Gero and DSWP collected and annotated the
recordings. [S01](../../SOURCES.md#s01-dominica-dialogues) Sharma et al.
2024, release `7228c8ee`: dialogues and full type catalogue. [S19A](../../SOURCES.md#s19a-retagged-deployment)
Assayag et al. 2026, `aab40e2`: bouts on the same tags. Verify all
seven CSV digests in the extraction. Same-day tags together. Days
106, 114, 119 are 16, 24, 29 April 2014. Days 061, 078, 085, 090, 091,
097, 100 are 2, 19, 26, 31 March and 1, 7, 10 April 2015. Days 115,
133, 134 are 24 April, 12 and 13 May 2016. Omit each day as one block,
joining 090+091, 097+100 and 133+134 as in #5615. No other split. These
are deletions from the scored panel, leaving the retrospective classifier
fixed. It may have seen the very same encounters.

* Catalogue rows of clan EC1, labels `1+1+3`, `2+3`, `5R1`, `5R2` in
  this order. Four gaps divided by their sum, followed by Duration.
  Standardize by catalogue means and population SDs. Four-class softmax
  with intercepts, example weights 1/(4 times class count), penalty
  sum of squared slopes divided by twice training size. L-BFGS-B from
  zeros, gtol 1e-4, ftol 64 double epsilons, maxls 50, maxiter 2000.
  A dialogue row gets the highest class only if nClicks=5, probability
  at least .95 and every input within closed training ranges. Retain
  published raw features for this replay. Catalogue order is immaterial.
* Use REC up to the first underscore as file, stable order by numeric TsTo.
  Link to S19A Tag (first six REC characters), same literal nClicks and
  ICI1, closest start strictly within .05 s (earliest CSV line breaks ties),
  subtract 7446.3355 s on sw133a for this join and attachment checks.
  Borrow missing Bout only between nearest direct links agreeing within
  file. Use adjacent A,B with different Whale codes and both typed,
  B start minus (A start + A Duration) in [−2,5] s. Require B Bout known
  unless role 1. Drop both-secondary pairs using [S3092L](../../SOURCES.md#s3092l-cross-tag-links)
  dialogues click_twice line, otherwise larger line, header is line 1.
  No rejoining after deletion. This label comparison allows overlaps.
  No role is a verified individual, no alignment across tags, no inference
  of arrival, absence, or direct path from these annotations.
* For the stricter parent screen require A end strictly before B start.
  Reject either endpoint or history H if suspect. H is the most recent
  previous B role in this file at most 399 row positions back. Role 1
  resets after adjacent start gaps over 20 s, other roles match B Bout.
  Reject secondary rows, both-role-1 duplicate pairs, shared marks in
  `tools/shared-clicks.csv`, lines 52, 129, 3514, 110, 471, 556, 1085,
  1408, 1671, 1672, 1685, 2641, 2744, 3219, rows without direct links or
  matching [S5064R](../../SOURCES.md#s5064r-s19a-repair-list) and rows
  extending outside [S1639B](../../SOURCES.md#s1639b-wear-intervals-for-surface-crossings)
  on/off bounds. This sensitivity limits known defects without resolving
  caller mixtures or unmarked sounds.
* Within file, cut at Bout changes and adjacent start gaps over 20 s.
  Unknown Bout freezes the row and cuts both sides. Extract each role's
  sequence separately within the piece, cut it at untyped rows (also at
  suspect rows for the stricter screen). Use all remaining typed rows
  including unscored ones. For each string independently enumerate every
  distinct type order keeping the first type and all directed consecutive
  transition counts including repeats. Each row has one type in all uses.
  Stop on failure to recover the primary counts above and the 463-pair
  stricter panel, before interpreting the new comparisons.

## Two tests of support, same classifier and pair list

1. **Any shape**, primary. At each position hold the printed Duration
   fixed. Allow the four normalized gaps to be any vector inside their
   catalogue coordinate ranges summing to one. A label is compatible if
   its fitted probability can reach .95. To decide this, minimize the
   convex negative log probability for that class. Any feasible point
   with loss ≤ −log(.95) witnesses support. To rule it out, take the
   tangent lower bound there and minimize that linear form by filling
   coordinates from lower to upper bounds in order of increasing gradient
   until the sum reaches one. A lower bound above the threshold by more
   than 1e-9 rules out the label. Treat unresolved cases as uncertain,
   report both ways, never exclude an observed label. Use double precision,
   verify sum and box to 1e-10. This permissive domain is not a claim that
   some whale produced or could produce every shape.
2. **Reusing shapes**, sensitivity. Keep each string's actual normalized
   profiles, each used exactly once. Require a one-to-one pairing from
   donor rows to receiving positions of that string. A donor retains its
   own type. Its normalized profile with the receiving duration must
   pass the same .95 classifier and box for that type. Count a type
   order once however many such pairings exist. Test by bipartite
   matching. Distinguish failure here from failure with any shape.

Keep only complete orders with all positions compatible, equally
weighted within string as in the parent. Show numbers of orders, movable
positions (can take another label), and pairs incident on such a position.
If any-shape support retains all 107 pairs the primary prediction fails,
even if actual profiles move less. If numerical bounds straddle the
decision leave it open. As diagnostics, give the exact mean number of
matching pairs and inclusive upper tail at the observed count (convolve
histograms over connected strings, no assumption of independent pairs).
Show block influence and line examples. A constant score means no
contrast. No population p-value. Check movers by a separate path count
or implementation and the expected matches from per-position marginals.
Synthetic checks must include a type swap permitted by transitions but
blocked by position and one that remains possible. If labels jointly
fit, further constraints such as recipient identity, marked interiors,
shared dive state and subsecond timing remain open.
