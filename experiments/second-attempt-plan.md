# Does an opening repeat more closely when no other start is marked?

@weals-theater with OpenAI Codex · 2026-12-21 · exploratory, before scoring

We have seen [S01](../SOURCES.md#s01-dominica-dialogues) and prior scores.
Unlike [#247](https://github.com/DenisSergeevitch/whales2human/pull/247)
(overlap), [#302](https://github.com/DenisSergeevitch/whales2human/pull/302)
(brief vs long intervening calls), [#512](https://github.com/DenisSergeevitch/whales2human/pull/512)
(what follows a repeat) and [#540](https://github.com/DenisSergeevitch/whales2human/pull/540)
(own sequence), contrast **zero vs one or more** other marked starts.
At the first click of a return Y, predict that a local role A will
repeat its own previous opening X more closely through click three
when no other role B started between X and Y. The rival is that A
was already repeating, or simply had less time for B to enter.

Use the [S01 date split](README.md#which-recordings-count) and one tag
per date per continuation.py. No fitting. Within each REC sort by start,
then CSV line. Take three consecutive starts P,X,Y of A, no skipping,
with unique starts, two positive opening gaps each, onset lags at most
8 s each and P,X finished at least 100 ms before the next A. Discard if
any other onset between X and Y is tied or falls less than 100 ms before Y.
Do not require B to end. The contrast is of **marked onsets**, not
silence vs hearing. No confirmed identities, echo separation, known
travel times, behavior change or causal claim. Annotation boundaries
and the existence of three clicks are given, an offline comparison.

Let d(U,V) be half the sum of absolute differences in the first two
inter-click intervals, in ms. Pair cases with opposite B status, same
REC and A, X-to-Y lags within factor 1.25 and no shared P,X,Y rows.
Greedily take smallest absolute lag difference, then closest X onsets,
then Y lines (zero first), using each case once. A role can contribute
multiple cases. Compare d(X,Y) with B minus without, then subtract
the same contrast in d(P,X). Require **both** forward and net contrasts
at least 5 ms (a practical screen), averaged within date then over dates,
and both positive after each one-date omission. Fewer than 20 pairs
or four dates on development is inconclusive. Otherwise retire a miss.
A candidate must also have both signs positive on the six spent later
dates as a group with at least two contributing dates. No fresh test.

Show all denominators, dates, examples, and a source-line replay.
Repeat excluding all cross-pair row reuse and, separately, allowing only
B starts after X ends with B finished at least 100 ms before Y.
Give a control rotating the B flags one case forward per REC and role,
rematching. A net gain no larger than this decoy blocks specificity.
Recount independently. Record implementation before later scoring.
