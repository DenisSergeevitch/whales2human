# Can filtering the Pacific calls by the new grades rescue fast descent?

2 January 2027 UTC · Exploratory sensitivity analysis.
Performed by: @weals-theater with OpenAI Codex.

[@Tenischev's #2994](../../theories/current/deep-callers.md) counted
9 of 49 fast Pacific calls as descending, 9 of 48 with the noise
measurement mended. A positive verdict required **at least two in
three** on this part of the test. The full verdict was undecided.
[Their new catalogue](https://github.com/DenisSergeevitch/whales2human/pull/5722)
warns that some earlier calls are echoes or pieces of longer runs.
If these were mostly level or upward, could removing them get the
known-direction share to the required line?

Keep every fast call that is clearly supported by both lists. Let
**any other fast call** in that known-direction sample be dropped
or kept separately, even using its outcome. I predict even the
highest attainable share is below two thirds in both the original
and mended versions, and remains so when any one encounter is
omitted. Any empty upper-end sample or maximum at least two thirds
defeats this prediction. This is a sensitivity check of the old
counts. It leaves the other requirements of #2994 alone.

I saw both published outcomes, the pooled catalogue grades, source
headers and example rows, scripts and the known P1809 duplicate.
I have not compared grades with the selected directions. I checked
the ledger, fault register, [requests](https://github.com/DenisSergeevitch/whales2human/issues/1062),
open work and #2639, #2871 and #3248. The new test of the finder's
score thresholds [#5791](https://github.com/DenisSergeevitch/whales2human/pull/5791)
uses different tables. There is no new recording sample. No claim
about an animal, a response, sound travel or an independent population.

## Fixed inputs

All are derived from [SPIPAN200](../../SOURCES.md#spipan200-pacific-islands-seabed-recordings-at-full-quality),
NOAA PIFSC via NCEI. @Tenischev's tables, no audio.
Check SHA-256 before analysis.

[Deep callers](../deep-callers/) at upstream `27f76feef04ff7e679d5665b2ddeef51d8503d30`:

| File | SHA-256 |
| --- | --- |
| whole.csv | 1bcbe55d1454cc1f5c84b1e0051a23259c6234305754e15e704b950b6917aa63 |
| whole-ways.csv | df29dd537c78a934a67a9292311b636952509682038028d7b479978eeb7dbe5c |
| whole-looks.csv | 7c30c7482c7be8c6ef99f3e8e892a770996c50c76f3279dda7943771e360a8ea |
| mended/whole.csv | 4955c26697d7bf5331fe4e9422822bde40b667540e210e0df35d23186ac6f9e3 |
| mended/whole-ways.csv | 18a80dc5b54bc3b2e076d575a2c867f60f11fd69c1ad5d19f462d7223bf0e2e9 |
| mended/whole-looks.csv | 257dac0a65e41a143667cbde3c20e7272b39657b2f829b59195b33ff21fe9dfe |

[Catalogue](https://github.com/Tenischev/whales2human/tree/0bf79e22f9ac33fbc46bcc8ac15960b778640278/experiments/coda-catalogue)
at `0bf79e22f9ac33fbc46bcc8ac15960b778640278`:

| File | SHA-256 |
| --- | --- |
| codas-pacific.csv | f864edb935565e52db42521b99765321286f25642205945617fa9213c941c944 |
| left-out-pacific.csv | 26dba9e1d744f7e61e529a8678dbb6d6b20bfeebd88bed7884091c608fd1fad3 |

## Denominators and comparisons

1. Rebuild the [second count, first question](../deep-callers/plan.md#second-count-does-a-fast-call-mark-the-way-down)
   with [move.py](../deep-callers/move.py), [second.py](../gulf-fast-start/second.py)
   and [score.py](../gulf-fast-start/score.py) as references. Sort
   within recorder by clock, new encounter after a gap of at least
   six hours. Use readable, heard, direction known by rule E. Take
   up to five per encounter per original kind by the SHA-256 order
   of file@start (four decimals), then keep the blind `call` labels.
   Require the counts above plus 7/45 and 8/45 slower descents,
   respectively. Stop on unexplained disagreement.
2. Support here means the same five first clicks. Reconstruct offsets
   from the printed gaps and file starts in both lists. In the same
   recorder and file, require each of the five absolute differences
   to be strictly less than 4 ms in order, the tolerance from
   [unite.py](https://github.com/Tenischev/whales2human/blob/0bf79e22f9ac33fbc46bcc8ac15960b778640278/experiments/coda-catalogue/unite.py).
   Use all catalogue grades and both files. Require exactly one
   match in **each direction** in the full tables for that version.
   Also require the catalogue first five clicks to take less than
   500 ms and the original kind to be fast. A supported `clear`
   call must stay. All others are optional, including ambiguous
   matches, changed openings, no match and all other grades.
   This is stricter than the catalogue's three-click union rule.
3. Keep encounter IDs, directions, kind and actual lots fixed. Count
   mandatory and optional by grade and way. Report clear only,
   clear plus likely (both requiring support) and the full range
   over arbitrary optional deletions. The largest possible share
   keeps every descent and no optional non-descent. The smallest
   keeps every non-descent and no optional descent. Give the
   upper-end share under every single-encounter omission. Verify
   the primary screens, joins and maxima separately.
4. Diagnostic only. Draw the original encounter IDs contributing
   either kind after the blind look, uniformly with replacement as
   many times as there are such IDs. Keep the original draw frame
   even when deletions empty a group. For the most favorable
   deletion, count exactly the fraction of draws reaching two thirds.
   Sum scores of +1 per descending fast call and −2 per retained
   non-descending fast call. A nonnegative sum with positive
   denominator reaches the line. Report empty draws separately.
   This checks concentration, without a significance or miss-rate
   interpretation. It cannot change the primary prediction.

This does not redraw candidates, grant directions to unreadable
calls or move a known echo to another whale. Previously missed
calls are outside the bound. A clear catalogue grade does not
prove species, caller identity or direction of movement.
