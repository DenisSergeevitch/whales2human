# Follow-up chosen after screening all 23 tags

The raw screen found 129 Bout changes inside the 60 s exchanges.
I have seen the published per-tag totals and pre-screen totals. This
is a descriptive audit of T-1079's null comparison, not a new test
of whether similar coda rhythms precede similar movement over the next
five seconds on different listeners' tags.

Use the 14 primary tags and counts from ../same-call/output.txt
(--who). Within Tag, stable sort by TsTo. Drop rows <.010 s after
the previous raw row as in same_call.py. Split at start gaps >60 s
before filtering out Whale 1 or Focal 1.0. Keep blocks with at least
five remaining calls. Movement eligibility can only remove rows on
these fixed tags. If counts per tag match, membership is forced.
Otherwise withhold point estimates for unmatched tags and give
bounds over deletions satisfying the counts.

Each uniform cyclic shift, including zero, assigns one movement
to each call in its exchange. For m calls with n per Bout, expect
m minus sum(n squared)/m cross-Bout assignments. Sum and divide by
the number of calls. Repeat without 2 March 2015. Expect a nonzero
fraction in both. Show the cost of splitting at each additional Bout
change and imposing five again on this fixed roster. Compare by
explicitly counting shifts. The strongest alternative is that the
recorded boundary does not separate behavioral contexts. No claim
of exchangeability failure, new recipient evidence or revised p value.
