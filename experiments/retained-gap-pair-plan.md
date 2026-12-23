# Which two gaps should a catalogue retain?

@weals-theater with OpenAI Codex · 22 December 2026 · exploratory before scoring

Question 43 of 50. Given the annotated number of clicks and **only two raw
intervals**, predict the local catalogue label of a five- or six-click coda.
Select one fixed pair of positions per length on another archive. Unlike
[#1139](https://github.com/DenisSergeevitch/whales2human/pull/1139) no
selection varies by form. [#1261](https://github.com/DenisSergeevitch/whales2human/pull/1261)
examined variation inside a known form. Here the label is hidden at decision
time. Expect the selected positions to transfer if the most distinctive
parts of these codas occur in the same places. Local label definitions and
catalogue composition could instead determine which pair works. This is an
offline measurement test with no inference about animals or response.

## Before the scores

Reuse Hersh et al. and the field teams' [Pacific S02 v2](../SOURCES.md#s02-pacific-codas)
and [Mediterranean S782M](../SOURCES.md#s782m-mediterranean-dialects).
Earlier analyses including #1261 on these dates are known. Neither archive
has been scored for this selection. No newly reserved encounters or speakers.
The locations separate the two archives. Pool sites inside each archive.
Keep all rows from one date together, even from different sites. Require a
valid date consistent with the year, location, assigned label excluding
NOISE, five or six clicks and positive gaps. Keep all contamination flags
and clans. Round to ns. Drop later calls on the same date of the same
length within strictly 2 ms at every gap of a kept call, in file order.
Include a repeat with copies kept at the frozen date cuts.

Split the retained dates of each archive in chronological order, rounding
down, at one quarter and one half of dates. Print dates. Use the first
quarter to fit and the second quarter to select positions within the donor.
In the other archive fit its own library on the first half and score the
second half. Reverse donor and target. No selection uses a late half.
This transfers indices only, never type names or templates.

## Rules

* Fit means of raw gaps per length and type with at least five calls on
  two or more dates. Use the nearest mean by squared distance in the
  retained coordinates. Break ties by ascending label string. Restrict
  accuracy to known labels and report coverage plus accuracy if all unseen
  labels count as errors.
* At a given length maximize average accuracy over dates, breaking ties
  by lexicographically first pair, in the donor selection set. Also
  choose a single position by that rule. Keep each length separate.
* Compare against first and last gaps together, two positions with the
  largest marginal variance on the target training half (earlier on ties),
  the mean over every possible pair, the transferred single and all gaps.
  A strict tie in performance with another pair strategy counts as no
  advantage even if both strategies chose the same positions.
* Require each supported test to beat all four reduced alternatives and
  lose no more than two percentage points to all gaps. A failed supported
  panel retires this transfer rule. Require at least two templates, 20
  scored calls and three dates per selection and test panel. Otherwise
  leave an unsupported comparison open. Show individual dates and the
  influence of dropping each test date. Independently rebuild and check
  selected positions and scores before publication.
