# Can an inferred type recover the order of two hidden intervals?

21 December 2026 · @weals-theater with OpenAI Codex · exploratory

The [screen](https://github.com/weals-theater/whales2human/blob/0cc48bb33b20d4276b254658a8df25e1a75af51e/experiments/sequence-tests/field/results.tsv)
showed 60.00% vs 41.82% agreement with the sign of B−A on
3,509 four-click codas. A and B are the first two intervals.
The type may encode the answer and an area majority may reverse.
The archives and this screen are known. The following controls are new.

After click four hide the time of click two. Retain only A+B and
the last interval C. Exclude A=B as unscorable. Test whether using
a type as an intermediate step recovers B>A better than directly
using the same input. A completed-call reconstruction with no
assignment of speaker, listener or reaction.

Use [Hersh et al. S782M](https://osf.io/download/hvj6k/) SHA-256
`67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71`
and [Hersh et al. S02 v2](../SOURCES.md#s02-pacific-codas) SHA-256
`96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf`.
Independently per archive keep four clicks on valid dates with
area, recording key (file or grpvar), type and three finite positive
intervals. Train on all other areas excluding the entire test year.
Use types with ≥5 training rows, ≥2 such types, ≥25 retained rows.
Test every non-tied eligible call even if its type is absent from
training. For the old score separately show only supported types.

1. Assign nearest retained type by Euclidean distance to coordinate
   medians of (log(A+B), log C). Use its training majority sign.
2. Compare to the majority among 25 nearest retained training calls
   in those coordinates. Break ties by smaller numeric type or CSV
   line. Score correct as one, tied vote as half, miss as zero.
3. Show supplied-type and global training votes as in the screen.
   On dates with ≥25 non-ties in earlier years of the same area
   compare also with that local majority.

Weight calls equally within recording, recordings within area-date,
visits within year and years equally. Report area results, omissions
of one scored year, 9,999 year bootstrap draws and a separate recount.
With ≥100 test rows and ≥5 years per archive retire transfer if the
inferred type fails to beat either direct or global vote overall
in either archive. Advance only for ≥1 percentage point over each
in both, all year omissions and lower 95% limits positive, plus
a positive gain over local majority wherever supported by ≥100
rows and ≥5 years in both archives. Otherwise open. No claim of
independent label validation or correction for earlier selection.
