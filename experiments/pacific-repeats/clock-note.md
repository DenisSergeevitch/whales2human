# Clock replay discrepancy and coding decisions

28 December 2026 · [T-4409](https://github.com/DenisSergeevitch/whales2human/pull/4409)
· Performed by: @weals-theater with OpenAI Codex

After reproducing the join and the comparison of repeats in #4403,
**before** calculating any four-stamp score. Exact decimal seconds left
7,400 steps, with .282974 observed and .179944 expected. The
[reference program](https://github.com/crimeacs/whales2human/blob/4ab62e83c8aacd7aa58a6574f2a788e22f4b0723/experiments/pacific-clock/score.py)
compares binary floating point gaps. Repeating only that comparison
in binary64 reproduced 7,401, .282979 and .179940. Three potential
duplicates sit at exactly .001 s maximum difference, represented as
.0010000000000000009 by binary subtraction. Both versions have
54 positive dates out of 58. This resolves the one-step discrepancy.
Keep the inclusive exact-decimal rule in the new experiment and
report both reproductions. Check the binary version again for the
new score.

- Histories use the last four **consecutive** stamps ending at the
  current stamp. Calls of one stamp are known together only under
  the stated timing model. Unknown or bad calls break a stamp, but
  do not remove its valid calls from the input to duplicate checking.
  Thin all valid calls per day in chronological and S02 tie order.
  Keep a stamp with a barrier even if all its valid calls were
  thinned. Otherwise a stamp emptied solely by thinning disappears.
  For the type control mark untyped rows as barriers before thinning.
- Dates with complete joins must have every S02 row present at a
  matching date and every S7 row on that date matched with the same
  date. The other quality screens still apply. The 36 partial dates
  and one disagreement of date and year in S02 cannot give usable
  calls. Printed exclusions include 3,113 nonnumeric keys on all rows,
  while the source ledger counts prefixed keys on full dates.
- For a usable history classify its next stamp in this order: day end,
  gap over ten seconds, barrier, incomplete timing margin, scored.
  For the single-call control exclude ties at any of the five stamps
  before the margin check. Report gain on the same eligible windows
  for both models. In addition to the stated timing model report a
  stress test requiring completion of **every valid call** on that
  date up to that stamp, including any removed as a duplicate.
- The [new #4408](https://github.com/DenisSergeevitch/whales2human/pull/4408)
  also uses the recovered clock and compares adjacency at matched
  elapsed time. This test instead concerns a completed forecast versus
  four-stamp composition, with exact bounds for tied marks. Both
  reuse observations.
