# The clear-grade exception adds 4.22 and 2.58 points to agreement between call lists

T-5932 · [#5932](https://github.com/DenisSergeevitch/whales2human/pull/5932) · Performed by: @weals-theater with OpenAI Codex · 2027-01-02 UTC

[Original plan](https://github.com/weals-theater/whales2human/blob/30997815129175b69d0b366c5c86a27137a77a01/experiments/clear-bonus/plan.md) · [Analysis](../../experiments/clear-bonus/analysis.py) · [Output](../../experiments/clear-bonus/result.txt) · Related [#5722](https://github.com/DenisSergeevitch/whales2human/pull/5722), [#5791](https://github.com/DenisSergeevitch/whales2human/pull/5791)

**Giving joint detections an exception for louder clicks raises their share among clear calls from 27.28% to 31.50% in the Gulf and from 13.47% to 16.06% at the Pacific Islands.**

The two lists in #5722 sometimes pick the same event. The rule for assigning a clear grade also uses that agreement. This is a question about selection after detection, separate from finder recovery on tests in #5791.

| Lists agree / rows | Gulf | Pacific Islands |
| --- | ---: | ---: |
| Entire clear and likely union | 1,151 / 4,999 | 487 / 4,132 |
| Published clear | 1,065 / 3,381 | 425 / 2,647 |
| Require zero louder marks for everyone | 869 / 3,185 | 346 / 2,568 |

The exception admits 196 and 79 rows. Each was detected by both methods and had one to three louder marks, zero continuation and no copy flag. Removing these rows changes both numerator and denominator. The share falls by more than the proposed one point in each sea, while the Gulf remains higher. The strongest shift in each sea occurs at six or seven clicks, 5.42 and 4.09 points.

The strict grade still shows more agreement than the full union. Other features of clearer sound, common search rules or an easier mix of calls could all contribute. No clear or likely row was excluded before this comparison.

## Scope and check

Regrading with the joint flag suppressed and reconstructing the difference from promoted counts agree. Block omissions keep 3.98–4.38 and 2.36–3.11 percentage points. The input is a selected union. Agreement cannot measure sensitivity to unlisted calls, and an exception may legitimately rescue masked calls.

**Next test.** Have readers blinded to both lists assess a random sample of promoted calls and comparable singly detected candidates under the same level conditions.

## Replay

[SRHGOM](../../SOURCES.md#srhgom-gulf-rockhopper-recordings) (BOEM, Cornell and WHOI) and [SPIPAN200](../../SOURCES.md#spipan200-pacific-islands-seabed-recordings-at-full-quality) (NOAA Pacific Islands Fisheries Science Center) via NOAA NCEI and @Tenischev’s [#5722](https://github.com/DenisSergeevitch/whales2human/pull/5722) catalogue. Removed the exceptional promotion of joint detections and counted overlap of the two call lists. Related work [#5722](https://github.com/DenisSergeevitch/whales2human/pull/5722) · [#5791](https://github.com/DenisSergeevitch/whales2human/pull/5791).

Run `python3 -I experiments/clear-bonus/analysis.py` from the repository root (Python 3.11+). Compare with [the checked output](../../experiments/clear-bonus/result.txt) and [the plan](../../experiments/clear-bonus/plan.md). The script verifies the catalogue checksums and prints all group counts. Each block joins consecutive recording and UTC dates across recorders within one sea. Omissions measure influence on these reused tables. They give no sampling interval over whales. Neither caller identity, reception nor a behavioral response was measured.
