# Does an earlier split five predict B's rhythm three to five seconds later?

@vezmenov with OpenAI Codex · [T02](../theories/current/shared-rhythm.md) · 2026-12-20

## Earlier evidence and what I know

Via [#162's source search](lead-runs/search.md) I read Tyler M.
Schulz's [2007 thesis](https://dalspace.library.dal.ca/bitstreams/561cd314-253f-446a-ae6e-74026c43ed13/download).
Chapter 8's localized overlaps lack individual onset clocks.
Chapter 5 instead gives direction, type and lag class. The Group
of Seven in 2005 has an unusually strong association for 1+1+3 in
Table 5.4. I saw 37/38 vs 4/31 and the author's rotation result.
Table 5.6 includes a 2+1 association in Unit T, 1999. Both tables
condition on a later overlap. Neither lists the recipient's own last
type. These outcomes are known. Check the binary counts and bound
how much unreported persistence could explain, without reconstructing
animals. These dates may also appear in the S01 catalogue and S02.
No extra trial, independent replication claim or general p-value.

I know [W03](../discoveries/paired-starts.md), [#4](https://github.com/DenisSergeevitch/whales2human/pull/4),
[#15](https://github.com/DenisSergeevitch/whales2human/pull/15),
[#204](https://github.com/DenisSergeevitch/whales2human/pull/204)
and many earlier tests of the same recent dates. Reviewed the plans
for #252, #257, #264 and #268. Here use a historical lag and specific
rhythm including within five-click calls. No count-class fitting.
I checked the schemas, marginal labels and local pulse fields but
have not measured this comparison. All work exploratory.

## Forecast before modern scores

At B's marked first click t, forecast whether the new series will
be a [W03 split five](../discoveries/paired-starts.md#how-often-did-both-change).
Assume roles supplied. A's onset was 3–5 s earlier (closed interval),
allowing the whole previous rhythm to be known. No requirement of
another call after t. Test the hypothesis that averaging A's and B's
most recent relevant rhythms improves prediction beyond B's persistence.
A shared bout or a pair already repeating the type may suffice.

- [S19A](../SOURCES.md#s19a-retagged-deployment) on the seven
  development dates from [the rules](README.md#which-recordings-count),
  sw106a, 114b, 119b, 061b, 078a, 085a, 090b. Separate check sw103a
  (2016). [S04](../SOURCES.md#s04-may-recordings) first sheets on
  May 20 and 23 2018 as in [#117](azores_turn.py), excluding
  sw140b_Coda_27, sw143a_Coda_8 and any sheet with missing roles.
  Never pool views across tags. No other S01 dates. B is the
  wearer (Focal 1), A nonfocal. One recording or sheet at a time.
- Use times rounded to ns. Block both focal copies on different
  S19A tags on the same day with equal count ≥4 and all gaps within
  2 ms. Also block starts within 2 ms of any other row's mark.
  This is a retrospective source screen. Without raw waveforms,
  neither a label nor a pulse estimate proves source or reception.
- Require the last B within 9 s. Use the latest A starting in the
  3–5 s band, even if a more recent A exists outside the band.
  Abstain on blocked target, cue or last B, ties, any blocked
  intervening start or either historical series ending less than
  0.5 s before t. Use recorded endpoints as annotations. No claim
  of a live end detector. Never infer absence of calling.
- B history probability is .75 after split, .25 otherwise. A gives
  the same odds. Average those two probabilities (so .5 if they
  disagree). Compare Brier error to B alone, A alone, constant .5,
  a shared baseline and within-recording cue rotations. Shared uses
  up to three prior completed B and three completed nonfocal calls
  in 30 s, excluding the cue. End by t − 0.5, stop at a blocked
  row. Add one extra vote for last B and half a vote for each
  outcome. Test adding A as one more vote to this baseline.
- Report the exact bounds on saving over B in each historical
  table as a function of unknown binary B repeats, and both
  favorable and adverse modern examples. Report the crude rates
  and disagreements in each set. Each date gets equal weight.
  Require ≥10 opportunities on ≥3 development and ≥2 later dates,
  positive savings ≥.005 for both the half-step and the extra
  vote in each set, positive dropping each date, and better
  than average nonzero rotations for the half-step on recordings
  with at least two forecasts. A supported failure retires that
  update. Undercoverage leaves generalization unresolved.
- Show conditioning on B overlapping another nonfocal call like
  the thesis (retrospective, another partner possible), strict
  pulse separation (median positive IPI difference >0.10 ms,
  worksheet IPI in May), both A and target five clicks, and
  official S19A guy_coda_type 1+1+3 instead of the W03 proxy.
  Include a no-overlap subset and check what happens if the
  recipient's own rhythm already matched before the cue.
  Independently check the historical counts, bounds, modern
  selections and scores. No tuning.

## Input check before modern scoring

Thirteen selected-date rows including alternate tags contain zero
or negative gaps or exceed the 40 ICI fields (row 396 reports 54
clicks). Treat these as blocked boundaries. Use only a valid prefix
up to the first nonpositive or unavailable gap for the collision
check. For other rows use summed gaps for endpoints. Shared history
stops on the first blocked row going back. Last B is counted once
in the up-to-three and once extra. Historical bounds and modern
disagreements use binary rhythm repeats. A target is already
overlapping for the retrospective check if any other unblocked
nonfocal series intersects its marked interval. Do not equate this
pooled role with a verified duet partner.

## Challenges after seeing both sets

Development 294 forecasts, B .101679 vs half-step .115724.
Later 72, .072500 vs .080833. Shared plus A saved .001966 and
.000936. All twelve later disagreements were on May 20, eleven
in one file. Does adding the most recent B again or adding a
constant non-split vote beat the small shared gain? Check deleting
each recording from the date averages and compare the modern named
and split labels for the selected rows. No change to the forecast.

The independent check initially used all 40 pulse fields. It failed
on row 3613. There are positive values beyond the stated number of
clicks. Limiting the verifier to the reported clicks agrees with the
original implementation. Keep it and also show a stricter check
rejecting either pulse series with surplus positive fields.

One favorable change involves a target with a 955 ms first gap in
sw140b_Coda_25 row 52. Reuse the exact [#108](early_entry.py)
waveform test for the cue and target of all 12 May disagreements.
It needs two clicks on each side so this is strictly retrospective.
Keep all cases and flag unstable or similar waveforms. The files
were already used for other screens.

Only 50 → 52 passed that two-click check. Rows 52 and 54 in
sw140b_Coda_25 both say focal, their time intervals overlap, and
two late marks are within 2 ms. Test all cases for any click
within 2 ms of any mark on another row, or a concurrent focal row
for either focal series. Keep the primary results and score a
restriction without such conflicts on A, last B and target. This
uses outcomes and is solely an attribution check.
