# Additional checks after the primary score

The primary scaled update lost to context by 0.586 ms, including 211
ties among 615. If every predicted gap is too short (or too long),
redistributing a fixed span cannot change absolute error. To check
whether the time metric concealed useful **shape** information, also
score the same predictions and targets as fractions of their respective
spans. Average the absolute differences in percentage points, with
the original equal-date weighting. Report S01 and later panels. No
new prediction, threshold, split or replacement of the primary loss.

Raw times appeared better than context in the 15 return cases
(29.824 vs 30.714 ms), but rotation was at 29.880. Audit this small
contrast with date deletions, unique older rows and a stricter rotation
that drops the zero offset and singleton blocks. Also report that
strict control in the primary panel and recompute on unambiguous
two-label excerpts only. More than one whale can still share a label.
These diagnostics cannot promote an exploratory result.
