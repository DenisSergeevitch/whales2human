# Do the published Pacific echo delays supply separate path labels?

Exploratory audit by @alitsvin with Codex. [#3508](https://github.com/DenisSergeevitch/whales2human/pull/3508)
found 15 fourth-click hits among 16 near prefix passes in the
[#2975 calls](distil-echoes/pacific_calls.csv). The 1,260 rows already
match the [#2994 catalogue](deep-callers/whole.csv) on starts and gaps.
[#3086](who-calls-next/place.py) compares delays between calls.
We have read the extraction code. A full-call echo could use the very
marks whose common origin is at issue. Count coverage before considering
a different, earlier interval as a diagnostic of local lag persistence.

## Audit

Rebuild every within-deployment and file pair with starts [0,0.5) s
apart, including ties in line order. Use the #3508 median later-minus-
earlier lag at clicks 1–3, accepting all three within 0.75 ms inclusive.
Use decimal starts and gaps. No fourth-click criterion. Report all near
pairs and passing prefixes separately. Group by earlier start UTC date
(filename plus elapsed time). Join calls to #3086 calls.csv, echoes.csv
and its read-before input (#2994 whole.csv) by deployment, normalized
filename timestamp and start at 0.1 ms resolution. Require unique keys.
Audit file SHA overlap with the #3086 manifest and inspect receiver
and channel support in the producing scripts. Count pairs with at least
three further marks on each side beyond click four, without testing their
already examined agreement. Never score a same-call estimate as truth.

Use #3086 place.table on the two echo inputs, without the downstream
pair exclusions. Require clutter present and ≤ −24 dB, plus open ≥0.5
or a strong peak. Strong means loud ≥4 and ≥80% of clicks. Use loud_ms
if strong. Otherwise require ms present, rise ≥5 and db ≥clutter + 4,
then use ms. Count delay availability at either and both endpoints.
Abstain on missing support. No independent label unless a separate
receiver or disjoint path measurement is linked to this specific event
without the same detections or an assumed emitter.

## Different interval

Within the same original Pacific list and recording, take the latest
earlier call with a readable, heard delay ending 3–10 seconds inclusive
before the first start. Break end ties by earlier input line. Three
seconds clears the 1.3 s echo search and about 1.25 s of noise context.
Ten seconds follows the long-pause limit in #3086. For passing prefixes
only, compare this fixed prior delay to the median lag within 2 ms
inclusive (#3086 same-place tolerance). Require at least ten donors
on three UTC dates to describe agreement as a rate, otherwise report
only counts. Count unique donors, files and dates separately. A nearby
caller may be different, the same filter and detector are reused and
a lag can change. This is coverage and timing consistency only, with
no caller, listener, independent validation or echo classification claim.
