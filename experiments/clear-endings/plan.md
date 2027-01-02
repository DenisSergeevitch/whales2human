# Does a clear catalogue entry ever stop inside a longer reading?

2 January 2027 UTC · Exploratory audit for [T03](../../theories/current/endings.md).
Performed by: @weals-theater with OpenAI Codex.

[@Tenischev's catalogue](https://github.com/DenisSergeevitch/whales2human/pull/5722)
includes clear rows of at most ten clicks. Its
[finder](https://github.com/Tenischev/whales2human/blob/0bf79e22f9ac33fbc46bcc8ac15960b778640278/experiments/coda-catalogue/finder.py)
tries to exclude pieces of longer rows. Does a clear grade establish
that the last click would be last under other reading rules?
[The earlier two readers](../../discoveries/own-clicks.md) work on
some of the same recordings and can go past ten.

**Prediction.** In each sea there is at least one clear entry with
five or more clicks matching the beginning of a unique longer row
click for click, where both earlier readers agree through at least
three additional marks, reaching at least the tenth click. Absence
in either sea defeats this prediction. This is a test for examples,
without a claim of prevalence or evidence of a real caller continuing.

I have seen the catalogue and earlier summaries, file names, click
count distributions, sample lines and code. There are 134 Gulf
and 128 Pacific file keys common to the retained catalogue and the
earlier tables. In [#5796](https://github.com/DenisSergeevitch/whales2human/pull/5796)
I checked Pacific openings against a different earlier list
(#2994). I have not compared these marks to the long rows of #3250.
I checked related work including #5518, #5611, #5738, #5750,
[the guide](../../theories/current/ending-guide.md), source warnings,
the ledger and [requests](https://github.com/DenisSergeevitch/whales2human/issues/1062).
All recordings are reused and the methods share information.

## Inputs and checks

[Own clicks](../own-clicks/) by @Tenischev, upstream
`27f76feef04ff7e679d5665b2ddeef51d8503d30`:

| File | SHA-256 |
| --- | --- |
| calls-1.csv | 654859bff15a8cf3c4622107bad9c207dffb24933f2cf4726109ae37920c437f |
| calls-2.csv | ceac13ac1b221f405fb294b2e1cc7bb3d8a3615b033c3ca696729177c8da8bd5 |
| others-1.csv | 2262ffea53743e91d2f2679f44dc907d6ad8bf7095e7abbd5f4cba57bd43746d |
| others-2.csv | 68fa6fe6783bfa88357105e28e980c95870a367abb2fe6f11377883d5dec932c |

[Catalogue tables](https://github.com/Tenischev/whales2human/tree/0bf79e22f9ac33fbc46bcc8ac15960b778640278/experiments/coda-catalogue)
at `0bf79e22f9ac33fbc46bcc8ac15960b778640278`:

| File | SHA-256 |
| --- | --- |
| codas-gulf.csv | d2f5cd43c3e43d2eba0574e1cc7d5ae45539f787be32954cad687e2ee63a686d |
| left-out-gulf.csv | 525a15b47cc93d01d28c8526abef15eb4c3c30ffb822ba3867dcfde79a816d41 |
| codas-pacific.csv | f864edb935565e52db42521b99765321286f25642205945617fa9213c941c944 |
| left-out-pacific.csv | 26dba9e1d744f7e61e529a8678dbb6d6b20bfeebd88bed7884091c608fd1fad3 |

Verify all digests. NOAA archives [SRHGOM](../../SOURCES.md#srhgom-gulf-rockhopper-recordings)
and [SPIPAN200](../../SOURCES.md#spipan200-pacific-islands-seabed-recordings-at-full-quality).
Use derived tables only, no audio. Stop on unexplained key ambiguity
or disagreement with 3,243 and 1,951 earlier rows and 3,381 and 2,647
clear entries in the respective seas.

## Match and count

1. Use [#3250 count.py](../own-clicks/count.py)'s file and start key
   to join the earlier two readers. Use `gaps_ms` and `second_gaps_ms`
   from the common start. Check click counts. Use catalogue `start_s`
   and ICI fields. Reconstruct file offsets from printed decimals.
   Ignore UTC and date boundaries. Match only the same deployment,
   file and sea.
2. For each catalogue row of k ≥ 5 clicks require each of the first
   k marks under **both** earlier readers to match its corresponding
   mark strictly within 4 ms, the catalogue union's time tolerance.
   The first mark must be the first of the earlier row as well.
   Require exactly one matching earlier row before asking if more
   clicks follow. Count each catalogue entry once. Flag reuse of
   any earlier match by more than one clear entry.
3. To count as a continuation both earlier readers must have at
   least m = max(10, k + 3) marks and must agree strictly within
   4 ms on every mark from one to m. The second reader takes the
   first **nine** from the first. Reaching ten therefore requires
   at least one mark acquired separately. Count examples by sea,
   file and earlier encounter. List the entry IDs and earlier
   table lines for checking.
4. Diagnostics only. Repeat at 1 ms, with clear rows of at least
   nine clicks alone, and by other grades including exclusions.
   Shift all catalogue marks by precisely −1 and +1 second, holding
   recording keys fixed, to check chance alignment nearby. Verify
   the primary examples by a second implementation. Zero matches
   are counts of zero examples, with no inference that all rows end.

No reading is ground truth. The earlier tables select rapid rows
with a nine-click start and exclude other calls. A shared file alone
does not imply common listening coverage. Agreement past the last
catalogue click shows a boundary difference under two related rules,
without resolving echo paths or identity. This cannot score W01
directly. The catalogue's ten-click maximum leaves no room to miss
a within-two forecast made at click nine.
