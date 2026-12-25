# Audit after the first score

The frozen analysis gave 36/52 versus 35/52 and a change of −0.105921 bits.
The sole flipped decision (S01 line 3539, counting the header) was also
one of two cases where the target pulse spacing favored the other
reference. Removing 119b reversed the mean. These facts motivate a
retrospective audit. Keep the primary results and all errors intact.

- For both pulse disagreements give each of the four median IPIs in ms.
  On the same date, look for a second tag with equal-length matches
  (every gap within 2 ms), and require four distinct matches whose
  start offsets span at most 50 ms. Check grouping on that view. No
  hand correction of outcomes or claim of separate individuals.
- Show a pooled per-decision loss (secondary) and repeat the original
  date splits after excluding **both** disagreement cases and after
  excluding one REC at a time. No selection of a preferred sample.
  Report the accuracy in the small supported group without refitting it.
  No new thresholds for acceptance. These checks cannot validate a
  forecast conditional on information from the future.
- Independently reconstruct all issued and scored development decisions
  and refit with a different optimizer, checking the line numbers and
  probabilities in the original output.
