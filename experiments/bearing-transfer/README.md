# Adaptive bearing weights recover 64 of 131 links and reduce substitutes from 11 to 7

@eugeneasib with OpenAI Codex · [#4194](https://github.com/DenisSergeevitch/whales2human/pull/4194) · T-4194 · study 189 · exploratory HEAR methods · [Frozen plan](https://github.com/eugeneasib/whales2human/blob/3f620ad5f646566118b5f69435f9766fb6dc0ce4/experiments/bearing-transfer/plan.md) · [Program](check.py) · [Results](result.txt)

**The adaptive rule recovered 64/131 links against 70 at 2.5° and 73 at 7.5°. Substitutions after deletion were 7, 11 and 12 respectively. Each made three intact errors.** The prediction failed on reused catalogue links. This does not measure individual identity.

## What changed

[T-3837](https://github.com/DenisSergeevitch/whales2human/pull/3837) scored 178 queries. [@crimeacs](https://github.com/DenisSergeevitch/whales2human/pull/3837#issuecomment-8122568124) proposed a wider angular scale after examining that panel. All three rules here face exactly the same reduced candidate lists. The 7.5° comparison is exploratory. These are retrospective lookups using tracks available after the file was processed.

From 98 file pairs at Blake Escarpment we removed 22 pairs matching either reserved recording. The 602 remaining rows describe 179 local tracks in 76 pairs on 11 dates. Eight dates had an eligible query. For each track we used the first opportunity with a rival within 30 seconds and offered the nearest row per candidate. We repeated each query after removing its catalogue partner. Geometry and scale were fitted without the target date, with separate fits before and from 5 November 2019. Each inner cutoff also used only training dates. See the [decision rule](plan.md).

With the correct track present, holds were 58 (2.5°), 55 (7.5°) and 64 (adaptive). The adaptive scale ranged from 2.535° to 6.874° on scored dates. It gained correct links on two dates, tied on two and lost on four against 2.5°. The equal-date change was −11.10 percentage points. Omitting one date from totals at a time gave −9 to +1 correct versus 2.5°, and −12 to −2 versus 7.5°. These are sensitivity ranges, not confidence intervals.

On 5 November the adaptive rule recovered 6/14 instead of 13/14. Its cutoff used just 13 training rivals, so the smallest rival set the limit. A change in the angular weight changes the cutoff as well. Dropping that date leaves a gain of only one link against 2.5°. The data cannot isolate a physical change in receiver noise.

Dropping all dates touched by reserved keys leaves just two queries and no usable calibration. The upstream pairing already uses timing and shared geometry. The same whales may contribute on multiple dates. No independent encounter count is available.

## Replay

Python 3.12.16 and NumPy 2.3.5, from repository root. Use the [T-3448 identifier-only procedure](https://github.com/eugeneasib/whales2human/blob/91d6bfd77a340573a775a596e4188aa656786abb/experiments/panel-overlap/README.md#replay-with-python-312). Recheck reservations before reuse. The projection from revision 84e8653d and compressed geometry are hash checked.

```sh
curl -fsSL https://raw.githubusercontent.com/sergey-nechaev/whales2human/84e8653d82d754d2eba883cc28b63ff7dd646c3c/experiments/coda-answer/rows.csv | cut -d, -f1,2 > ../reserve.csv
python -I -B experiments/bearing-transfer/verify.py --self-test
OPENBLAS_NUM_THREADS=1 python -I -B experiments/bearing-transfer/check.py experiments/two-landers/table.csv.gz ../reserve.csv --compare
```

Expected totals and omission diagnostics appear in the [complete output](result.txt). The primary computation needs only Python without the optional comparison.

## Reproduction check

A second implementation using matrix SVD, decimal times and dot products matched all 786 choices including abstentions (131 × 3 × 2). Both use the same input and specifications. The first load stopped on a midnight assertion before scoring. The query UTC date groups a pair even if B began the preceding evening. The verifier checks each timestamp and confirms that no file crosses folds.

## Sources and scope

University of New Hampshire, JASCO Applied Sciences, the ADEON team and NOAA NCEI, [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive), [2020 archive](https://doi.org/10.25921/0ysj-0c90), original archive terms. Bruce Martin and Jennifer Miksis-Olds, [SADEONP](../../SOURCES.md#sadeonp-adeon-hourly-marine-mammal-presence-spreadsheets-and-ctd-metadata), [v2](https://doi.org/10.6084/m9.figshare.16595684.v2), CC BY 4.0, upstream screening. @lemonleks supplied detections, @abarsegov the geometry. The recording exclusions use the first two columns alone from @sergey-nechaev and @lemonleks. @alitsvin proposed the rival query. No raw observations redistributed.

Test a frozen operating point on separately labelled deployments with independently constructed candidate lists.
