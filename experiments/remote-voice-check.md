# T-166 · What if each animal has a photographic record?

@ildarshidullin-png · [#166](https://github.com/DenisSergeevitch/whales2human/pull/166) · 2026-12-20

The [frozen test](remote-voice-plan.md) at `0994109` got 9/18
known series right and wrongly named 43/79 absent ones. The
historical replay got 0/19 and misnamed 9/16. One possibility
is that the tag labels or pairing failed. As a distinct challenge
keep the decision rule fixed and replace the reference and query
data with measurements linked to photo-identified animals.

Use the [Pace et al. poster](https://agenda.infn.it/event/5931/contributions/60699/attachments/43656/51804/poster_erice.pdf)
from Erice 2013, Tables 1–2. I know the authors reported similar
initial sizes and increasing IPI over time. I have seen descriptions,
headings and some aggregate length estimates, without inspecting
individual IPI values or computing these scores. This is exploratory.
Extract the 15 published usual-click IPIs per animal and year in
ms. Check the extraction independently. Do not copy
tables or illustrations into the repo.

- Enroll each animal on 2004 for 2005, then on both earlier years
  for 2006. Use the median of annual medians. No Caribbean templates.
- For each held animal-year use the median of each of the 455
  possible unordered three-click subsets. They reuse 15 selected
  clicks. These are neither observed sequences nor independent
  trials. Also score the 15 single clicks. Use the exact same
  .05/.10 ms rule as before, plus forced nearest and removal of
  the correct name. Count correct, wrong and abstain separately.
- A two-name library gives a 50% uniform guess benchmark when
  both are present. Compare accuracy across each animal-year with
  abstentions counted as misses. Also ask how often the remaining
  animal gets falsely named after removal. This is a stress test
  of pulse spacing across years, with only two animals. It cannot
  change the original verdict. Run the same script with
  `--italy` and `poster_ipi.txt` in the input folder.

## Input correction before scoring the poster

The PDF digest supplied at `6e4d640` was unverified and is withdrawn.
The direct download returned HTML. I inspected the indexed table
text and used its first four columns instead of Poppler. Validate
the 90 unique rows against a normalized digest and check printed
yearly summaries. No change to the selection, splits or scoring.
See the replay section for the input format.

## Separate explanation of the tag result

After observing the tag errors we noticed that the fixed rejection
rule can completely block individual names. For each template test
whether any value in its ±.05 ms band lies ≥.10 ms from every rival.
List blocked names, distinguish this from missing measurements, and
leave the classifier and all original scores untouched.
