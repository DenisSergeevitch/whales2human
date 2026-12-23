# T-280 · Why did displaced openings also help?

**Post hoc diagnostic, same recordings.** The [frozen scorer](https://github.com/9yocat-rgb/whales2human/commit/fbd5acc623786b32176f9aac2fec5c3e00a63776)
gave 6.36% and 0.65% savings on 78 and 133 targets, below the planned
2% on each date. The equal-date saving was 8.34051 Hz² but 593/999
within-tag rotations matched or exceeded it. The rule has failed. Keep
the original scores. No replacement forecast will be promoted here.

- Recalculate the expected error across **all** independent circular
  offsets by averaging the error for each case over every distinct cue
  in its tag and 250 m band. This can use later records. It checks
  whether true timing distinguishes the gain from a typical substitution.
- Make the substitution possible with prior records alone. Take the
  immediately preceding marked buzz on A's tag, requiring its end in
  the ten minutes before A started and a valid opening. Do not skip
  gaps. Compare real and older opening rates on that subset only.
  Hold all context, including the prediction for A, fixed.
- Count zero-rate full bins. Check positive openings only on A, P
  and B together, since a zero count need not mean no clicks. This
  target-dependent subset can diagnose sensitivity only.
- Independently reconstruct the original triples and rates from the
  archive using decimal times and a different search. Refit with
  augmented least squares, checking every printed error and the date
  summaries. Reuse does not establish independent replication.
