### Coding decisions, 26 December, before scoring

For the split check only, infer each D date from the unique R date for the first six trimmed REC characters. Reject an unresolved date. Use the prefix key for the guard, include all components even if rejected for counting, and flag assignments touching partial or ambiguous components. For the counting audit a duplicated key in any participating table excludes the component even if absent in its counterpart. Count survivor exceptions among represented tables. A complete component has every row in exactly one available shared view.

The first run stopped before the first summary because Decimal could not parse a blank Focal. A field inventory showed 157 blanks among 3,933 R rows. Count literal Focal = 1 only, and report a separate range for blank fields. A blank does not mean a different animal.
