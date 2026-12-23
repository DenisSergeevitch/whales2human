# Plan: one voice or two behind the opposite-credit links of T-297?

Frozen before any pulse interval was grouped by credit direction for this
question. Status: **exploratory audit on reused recordings**. No new
encounters. Owner @egbred. Parent: [T-297 · Pair distance](../theories/current/pair-range.md),
whose "Next test" this implements.

## Question

[T-297](../theories/current/pair-range.md) linked codas heard on two tags worn
by different whales the same day. Codas credited (role 1) to the wearer of
tag a and codas credited to the wearer of tag b reached the two tags with
nearly the same delay. On 090a–090b (31 March 2015, PINCHY on 090a, FORK on
090b) all 70 directed links fit one clock line over 7.9 h with a two-way path
difference q = +0.11 m (se 0.36). T-297 left two readings open:

- **H-two, a close stable arrangement.** The two credit groups are two
  whales. Then their within-click pulse intervals (IPI, a size marker) should
  differ by about the difference between the two wearers' own signatures,
  and each group should sit nearer its credited wearer.
- **H-one, one source credited to both wearers.** Then both credit groups
  carry one IPI distribution, whatever the signatures of the wearers.

Timing alone cannot separate these. IPI is measured on each tag's own
recording and does not use arrival times, so it is an independent check of
the credit. This is an attribution audit for the Hear stage (who made each
call). It has no recipient, behaviour or forecast.

## Data

- [S01](../SOURCES.md#s01-dominica-dialogues) `sperm-whale-dialogues.csv`
  and `DominicaCodas.csv`, [S19A](../SOURCES.md#s19a-retagged-deployment)
  retagged table at `aab40e2`. Hashes checked against
  [pair-range.sha256](pair-range.sha256). Standard library only.
- The link set is exactly T-297's: `link()` and `direct()` from
  [pair_range.py](pair_range.py), unchanged. 152 directed links, of which the
  three pairs with links both ways are 090a–090b (57/13), 091a–091b (24/24)
  and 119a–119b (7/15).
- Each S01 row is joined to S19A on REC, TsTo rounded to 1 ms and nClicks
  (the T-297 date join), and the join is accepted only if every inter-click
  interval agrees within 0.1 ms. Unjoined rows abstain and are counted.

## Measurements

- **Coda IPI on one view.** Median of the click IPIs of that S19A row that are
  finite, positive and not the 65535 missing code, from IPI1 to IPI*n*
  (n = nClicks, at most 40). At least three valid clicks, else the view
  abstains.
- **Link IPI.** Mean of the two views' coda IPIs. Both views required. Under
  H-two each link has one near view (caller's own tag) and one far view, and
  under H-one the same holds for both groups, so a near/far bias cancels in
  the comparison. Per-tag (single-view) values are reported as a sensitivity
  check.
- **Wearer signature, same day.** Median coda IPI of the wearer's own-tag
  role-1 codas (S01 `Whale` = 1) that are not in any candidate link of the
  pair (equal click count, every interval within 2 ms, any offset), so that
  no linked coda enters a signature. At least 10 codas, else no signature.
- **Contrast** E = sig_a − sig_b.

## Primary statistics per pair

- n_a, n_b: valid links credited to the wearer of tag a and of tag b.
- Δ = median(link IPI, credited a) − median(link IPI, credited b).
- agree_a: share of a-credited links with |L − sig_a| < |L − sig_b|.
  agree_b likewise for b. Ties count as disagreement.
- Permutation p: shuffle the credit labels among the pair's valid links,
  20,000 draws, `random.Random(0)`, one-sided for Δ·sign(E) ≥ observed, and
  two-sided for |Δ| ≥ observed.

## Decision rule (per pair)

1. **Inconclusive, no contrast** if |E| < 0.10 ms, either signature has fewer
   than 10 codas, or n_a < 5 or n_b < 5.
2. **Two voices** if agree_a ≥ 2/3 **and** agree_b ≥ 2/3 **and**
   Δ·sign(E) ≥ 0.5·|E| **and** one-sided p ≤ 0.01.
3. **One voice** if |Δ| ≤ 0.05 ms **and** two-sided p > 0.05.
4. **Mixed** otherwise.

The primary pair is **090a–090b**, the case T-297 could not resolve. Its
verdict decides between the two readings for that day. 091a–091b and
119a–119b are secondary and are reported with the same rule.

**Method check fixed in advance.** On 091a–091b timing already separates the
two directions (q = +1.91 m, se 0.27, and the two arrival clusters of
[#395](https://github.com/DenisSergeevitch/whales2human/pull/395)). If the
IPI rule returns "one voice" there while |E| ≥ 0.10 ms, the IPI measure is
not trusted and the 090 verdict is reported as inconclusive.

## Guards (fixed now, reported whatever they show)

- **Time drift.** Credits cluster in bouts, so a slow change in measured IPI
  over the day could mimic a voice difference. Repeat agree_a and agree_b
  with time-local signatures: the same wearer codas within ±15 min of each
  link on that wearer's own tag clock (tag b time = t_a + d), at least 5
  codas per wearer, else that link abstains. If a share crosses from ≥ 2/3 to
  ≤ 1/3 or the reverse, the pair is reported as inconclusive.
- **Label-independent reference.** FORK also wore 078a (19 March 2015) and
  085a (26 March 2015). TBB also wore 097a (7 April 2015) and 119b or 091a.
  Report other-day signatures (same definition, all of that tag's role-1
  codas) and which one each credit group's median lies nearest. Descriptive.
- **Single views.** Report Δ on tag a only and on tag b only.
- **Third voices.** Report the IPI of T-297's links with role 1 on neither
  tag, descriptively, to show what other voices were present.
- One link is one coda counted once. Bouts and dates are not independent
  encounters. The 091 and 119 days were used before. No date is unseen.

## What would count against each reading

- 090 "two voices" contradicts H-one for that day: the arrangement reading
  stands and q ≈ 0 must come from geometry.
- 090 "one voice" contradicts H-two: one source made the linked codas credited
  to both wearers, so at least one credit direction is wrong and the timing
  says nothing about the pair's geometry.
- Mixed or inconclusive leaves T-297's ambiguity open.

## What was already seen

- T-297's link counts, bouts, q values and third-voice residuals (published).
- [T-71](../theories/current/voice-marker.md) published signatures: PINCHY
  3.44 ms, FORK 3.27 and 3.32 ms on other deployments and 3.30 ms on
  31 March, TBB 2.92 ms, SAM 3.09 ms, and two clusters for SALLY. It also
  published the IPIs of S01 rows 2100 and 2152 (3.30/3.33 and 3.26/3.26 ms),
  credited to PINCHY; both are likely among the 57 a-credited 090 links.
- #395's arrival clusters on 1 April 2015 and #348's note that companions on
  2 March 2015 share one IPI.
- Before writing this plan I printed only wearer names and counts per tag
  and checked that IPI fields parse. No IPI was grouped by credit.

Because the recordings, the links and two of the 090 link IPIs were seen
before, the result is exploratory. A confirmation needs new paired tags.

## Independent check

A second implementation, written separately, rebuilds the links with its own
matching (dictionary on click count and rounded gaps, then the offset
window), joins S19A by REC and the full gap vector, and recomputes n, the
medians, Δ, the agreement counts and the verdict for the three pairs.

## Revision after review (2026-12-21, [#747](https://github.com/DenisSergeevitch/whales2human/pull/747))

Added after all verdicts were known; rule 3 above is kept as frozen. A
reviewer pointed out that two-sided p > 0.05 is a failure to reject a
difference, not evidence that the two credit groups sound alike: with five
links per direction a sizeable difference can still give p > 0.05, and
|Δ| ≤ 0.05 ms bounds only the observed median, not its uncertainty.
Revised rule 3:

3. **One voice** if |Δ| ≤ 0.05 ms, two-sided p > 0.05 **and** the 90%
   bout-bootstrap interval of Δ lies inside ±0.05 ms (an equivalence test,
   TOST at 5% per side). Whole T-297 bouts are resampled with replacement,
   10,000 draws, `random.Random(0)`; a draw with no link of one credit is
   invalid, and fewer than 95% valid draws fails the check. If the first two
   conditions hold but the interval does not, the verdict is
   **inconclusive, no detectable contrast**.

No pair reached rule 3 under either version (two voices, two voices,
inconclusive), so no verdict here changes and the default output is
byte-identical. The method check still fails only on a "one voice" reading
of 091a–091b, which is now harder to obtain. The second implementation does
not run the bootstrap; where the old rule 3 would hold it prints the
inconclusive label and defers to `pair_voice.py`.

## Neighbour control after #768 (2026-12-21, before running it)

Added after all verdicts and the per-link `--details` lines were known, so
this control is post hoc. Its rule is fixed here before its numbers were
computed. Open [#768](https://github.com/DenisSergeevitch/whales2human/pull/768)
found that a second receiver's pulse decision is preserved almost as often
when the coda is replaced by another linked coda from the same excerpts
(120/139 against 117.43). If that holds here, agreement with the credited
wearer may show which whale dominated a stretch of time, not who made each
credited coda.

- **Substitution.** For every valid link of 090a–090b and 091a–091b, keep its
  credit and the same-day signatures, and replace its link IPI by the link
  IPI of each other valid directed link of the same pair in the same T-297
  bout (gaps ≤ 120 s), one at a time. Its substituted agreement is the share
  of those substitutes that lie nearer the credited wearer (ties at the
  midpoint count as disagreement). This equals the mean over all nonzero
  rotations in time order within the bout, as in #768. A link alone in its
  bout cannot be substituted and is listed.
- **Statistics.** Actual agreement count A and expected substituted count S
  on the substitutable links, gain (A − S)/n in percentage points, per credit
  and pooled. Within-bout permutation: shuffle link IPIs within bouts with
  credits fixed, 20,000 draws, `random.Random(0)`, one-sided p for a pooled
  agreement count ≥ A. Also the share of those draws in which both
  agreements are ≥ 2/3 and Δ·sign(E) ≥ |E|/2 (the frozen two-voice
  conditions other than p).
- **Informative links.** Links whose bout holds at least one valid link of
  the other credit. Only these can separate the credited coda from the
  credit that dominates its bout.
- **Decision per pair.**
  1. Fewer than 10 informative links, or fewer than 3 of either credit:
     **bout-level only**. The day's agreement shows which wearer's IPI
     dominated each bout, not that each credited coda carries it.
  2. Otherwise, gain on informative links ≥ 20 points and permutation
     p ≤ 0.01: **coda-specific**.
  3. Otherwise, gain on informative links < 5 points: **bout-level only**.
  4. Otherwise: **weak coda-specific evidence**.
- **Reported, not deciding.** Adjacent links only (previous and next valid
  link in the bout); same REC pair on both tags instead of the bout; near
  views only (each substitute's view on the tested link's credited tag);
  views beyond ±25% of the signatures' mean dropped; and the pool widened by
  T-297's links credited to neither wearer (third voices) within the bout's
  time span. 119a–119b is reported descriptively (no frozen contrast).
- **Known before freezing.** Bout structure from T-297 and the review round:
  on 31 March FORK's credits sit in one pure bout plus one coda in the only
  mixed bout (one FORK and three PINCHY links). Rule 1 will therefore apply
  to 31 March whatever the IPIs show. On 1 April both bouts are mixed.
- The default output and `--checks` stay byte-identical. The control runs
  in a separate script, `pair_voice_neighbours.py`, and is recounted
  separately from the `--details` and `--checks` lines.
