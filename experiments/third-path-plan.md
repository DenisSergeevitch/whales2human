# Can local arrival differences exclude both tag wearers on an uncredited call?

@weals-theater with OpenAI Codex · 2026-12-21 · exploratory · before scoring

[#606](https://github.com/DenisSergeevitch/whales2human/pull/606) found
matches credited to neither wearer. #650 checked pulse votes, #297 and
#489 distance changes and bounds, #638 and #640 reply paths. Here ask
whether **both endpoint sources** can be ruled out for one doubly
nonfocal target while allowing a third path. Prior disputes are known.
Offline after both complete records, no listener or behavior forecast.

1. [S19A](../SOURCES.md#s19a-retagged-deployment), same-date pairs A < B.
   Match equal counts ≥4 and complete positive gaps within 2 ms each,
   unique reciprocally per tag pair. Require another link within 60 s
   on each clock and 100 ms in onset lag. For each 0/0 Focal target use
   **all** singly credited links within 60 s on each side in time
   (both clocks). Require ≥1 of each direction. No fitting by date.
2. Minimize common absolute error in ms on first-click lags B−A.
   At each start allow clock offset C varying by ≤0.05 ms/s and
   nonnegative travel time D varying by ≤4 ms/s, using elapsed A time.
   Directed references imply C+D (A credited) or C−D (B credited).
   Test target under A, B, and anywhere in [C−D,C+D] by the triangle
   inequality. Compare with references alone and reversed reference
   credits. Use 1 ms error. Count as exclusion only if the free model
   fits and both endpoint fits fail. Test single-credit controls masked
   in turn. Report ties, reference failures, support by date and examples.
3. Retain a conditional exclusion only if it survives every single
   reference deletion (relax direction counts then), at 1 ms. No robust
   exclusion among ≥20 directional-context targets retires this rule
   here, fewer inconclusive. Challenge with 0.25/2 ms error, 1/8 ms/s
   travel rates and median click lags. Check independently. No inference
   of identity, silence or actual distance. Unknown paths, credit errors
   and displacement of tag from sound source may invalidate the model.
