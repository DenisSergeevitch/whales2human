# Plan: does an identity coda bring the other whale's next coda sooner?

Frozen before any reply latency was computed. Status: **confirmatory on the
development dates for this question**, with a transfer check and an
independent-encounter check. A new track.

## Question

Eastern Caribbean sperm whales of clan EC1 use the 1+1+3 rhythm (two long
gaps, then two short ones) as a clan identity coda ([Gero, Whitehead and
Rendell 2016](https://doi.org/10.1098/rsos.150372); see also the symbolic
marking analysis by [Hersh et al. 2022](https://doi.org/10.1073/pnas.2201692119),
source S02). If a 1+1+3 functions as a social signal, a listening whale that
has just been calling might start its next coda **sooner** after hearing
one than after hearing another coda type. That holds even after allowing
for its own recent pace.

- **Acoustic distinction:** the caller's coda is labelled `1+1+3` versus any
  other label (`guy_coda_type` in S19A, assigned by the source authors,
  not by us).
- **Caller:** role *a* of the trigger coda, local to one recording (REC).
- **Recipient:** role *b* ≠ *a* in the same REC whose most recent coda
  **ended** last before the prediction time, provided it ended no more than
  10 s before.
- **Prediction time t0:** the last click of the caller's coda (TsTo plus the
  sum of its intervals). All features use only codas whose last click is at
  or before t0.
- **Behaviour and horizon:** the start time of the recipient's next coda
  that starts after t0. Latency L = start − t0, scored only if
  0 < L ≤ 10 s.
- **Expected direction:** shorter L after 1+1+3.

## Who qualifies, abstentions and coverage

Units are counted at each stage and reconciled to the total number of coda
rows on the chosen tags:

1. One tag per date to avoid double views. Development dates (S01 rule):
   106a, 114b, 119b, 061b, 078a, 085a, 090b (same as the repository's T02
   primary tags). Later dates: the S19A tag with the most rows on each of
   091, 097, 100, 115, 133 and 134. sw103a has no 1+1+3 label and so cannot
   be scored. We count it but do not score it.
2. Exclude a trigger if no other role has a finished coda in the REC before t0
   ("no recipient"). Exclude if the recipient's last coda ended more than 10 s
   before t0 ("recipient inactive"). Exclude if the recipient has fewer than
   two finished codas, or if its last start-to-start interval exceeds 30 s
   ("recipient history short").
3. Exclude if a recipient coda **started** after the caller's coda started
   but before t0 ("recipient already calling"): the response had started.
   Report this count separately by type.
4. If no recipient coda starts within (t0, t0 + 10 s], the outcome is
   **unknown**. S01/S19A are partial annotations, so this is not a
   silence. Unknowns are not scored as negatives. Report their counts by type
   as an *annotated-reply rate*, not as a reply probability.
   A bound places every unknown at L = 10 s and is labelled only as a bound.

## Models, split and score

Response `y = log10 L`. Baseline features use only behaviour that had
finished by t0:
`log10(t0 − recipient's last end)`, `log10(recipient's last
start-to-start interval)`, `log10(caller coda duration)` and whether the
recipient's last coda was itself labelled 1+1+3. The full model adds
`I(caller coda is 1+1+3)`. Ordinary least squares.

- **Split:** leave one development date out. Fit on six dates, score the
  seventh. Every view of a date stays in its fold.
- **Score:** mean absolute error of `y` per test date. Gain = baseline MAE −
  full MAE. Positive values favour the identity cue.
- **Shuffle control:** permute the caller's 1+1+3 label among eligible
  triggers within each date and REC, then refit the identical LODO pipeline.
  Repeat 1,000 times with seed 20261220. This preserves each recording's
  label rate and timing structure.
- **Dominant date:** 061b provides most rows. Drop it from training and
  testing, refit on the remaining dates (LODO over six), and report.

## What would make the prediction fail

The identity cue is **supported** only if all of the following hold:
(a) the date-averaged LODO gain is > 0 **and** above the 95th percentile of
the shuffle gains; (b) the gain is positive on at least 5 of the 7
development dates; (c) the fitted 1+1+3 coefficient is negative in at least
5 of 7 folds; (d) (a) still holds without 061b. Otherwise the prediction
**fails** on these data. If fewer than 20 scored triggers of either class
remain on the development dates, the result is an **evidence gap**.

## Transfer and independent check

- **Transfer (same archive, different dates):** fit once on all seven
  development dates and score each later date that has at least 5 scored
  triggers of each class. These dates were scored for other questions
  in F04 and other PRs. This is a transfer check, not an unseen test.
- **Independent encounter:** S05, the Haifa annotations of 8 July 2023,
  a different year, recorder and annotation team. Roles are local to
  `SegmentWhale` within each recording. S05 has no type labels, so a
  5-click coda is called 1+1+3 when `min(ICI1, ICI2) / max(ICI3, ICI4)`
  exceeds a threshold. The threshold is chosen **only** to match S19A labels on
  the development tags. No latency is consulted. The same eligibility
  rules apply, and the fit is taken from the development dates. Scored by
  recording. All 17 recordings form one encounter, so this is one
  biological replicate.
- **Second implementation:** an independently written recount (separate
  parser, brute-force loops) must reproduce the eligible counts and per-date
  MAEs.

## Strongest competing explanation

1+1+3 codas could cluster in dense, socially active exchanges where every
whale calls quickly (shared situation), or they may simply differ in length.
The baseline includes the recipient's own pace, its time since its last
coda, its own last type and the caller's duration. The within-REC shuffle
preserves each recording's density of labels. Neither can exclude a
shared state that changes within a recording faster than these features
track. Even a positive result would be only *consistent with* a signal
effect.

Recorder position is a further limitation. Latencies are measured at one
tag, so travel time differs depending on whether the wearer is the caller or
the recipient. We report the wearer-as-recipient split descriptively.

## Data already examined

Before this plan: S19A label counts by tag, role and date, the dates of each
tag, S01 row counts by tag, and S05 row counts per recording and segment
track. No latency, reply or timing between roles was computed for this question.
Other runs on this machine analysed S01/S19A for different questions
(matched replies, type switching, run lengths and vowel matching). They did not
calculate latency by caller type.

## Prior work checked

- #45: a change in click count did not elicit a faster reply in S01. It used a
  different cue (click count change, not the identity rhythm) and did not
  control for recipient pace in this way.
- #124, #138, #104: reply-gap shortages and anchors regardless of coda type.
- #178: phase response to a late coda. Timing only, no type.
- #135, #117 and earlier local runs (type switching and copying the last type): the
  outcome there is the next coda's *type*. Here it is *latency*.
- #58, #56, #168: spectral or vowel labels to forecast the next voice. A
  different acoustic distinction.
- No PR in the snapshot conditions the other whale's reply timing on the
  1+1+3 identity coda.

## Sources

S19A (Assayag, Gero, Paradise and Diamant 2026; retagged table) for roles,
REC, start times, intervals and `guy_coda_type`. S01 (Sharma et al. 2024)
defines the development dates. S05 (Aluma et al.; Haifa annotations) for the
independent encounter. Gero, Whitehead and Rendell (2016) and Hersh et al. (2022)
are cited for the identity-coda premise. Hersh et al. is the paper behind S02.
No S02 data are used.
