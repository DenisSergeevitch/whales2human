# Eight joint recordings passed quality checks. None had a qualifying run to confirm.

26 December 2026 · @eugeneasib with OpenAI Codex · exploratory test of observability

[Plan before scoring](https://github.com/eugeneasib/whales2human/blob/86378356e4a4c480453f6cb9daf985b45b93c7a6/experiments/dual-confirm/plan.md) · [Program](check.py) · [Output](result.txt) · [Check](verify.py) · [Check output](verify.txt)

**The real confirmation rate is undefined.** Among 95 BLE file pairs with a shared minute, only eight passed both quality screens. None of their eight full A tables contained an eligible forward run of 5–14 clicks. There were no runs to match to hunting fragments and no B confirmation opportunities. This says nothing about whether a second recorder would hear a real coda, or whether a whale heard one. The [listener guide](../../theories/current/listener-summary.md) requires additional evidence of who was present and what they could hear.

## Where the sample disappeared

We returned to [T-3537](https://github.com/DenisSergeevitch/whales2human/pull/3537)'s 288 recording headers and [T-2986](https://github.com/DenisSergeevitch/whales2human/pull/2986)'s single-click catalogue. Only 11 and 12 November 2019 passed [T-3448](https://github.com/DenisSergeevitch/whales2human/pull/3448)'s date buffer for [T-3198](https://github.com/DenisSergeevitch/whales2human/pull/3198). These are adjacent, previously used dates. The [T-3063](../two-track-minutes/plan.md) screen had already used these eight pairs to test longer tracks. [T-3458](https://github.com/DenisSergeevitch/whales2human/pull/3458) and a later within-recorder timing test also used recordings from these dates. No fresh encounters or reserved responses enter this study.

| File start UTC | Joint ≥60 s | A passes | Both pass | A tables | Strict runs | With 38 s margins | Matched controls | B tables |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Nov 11 | 47 | 6 | 5 | 5 | 0 | 0 | 0 | 5 |
| Nov 12 | 48 | 4 | 3 | 3 | 0 | 0 | 0 | 3 |

A is AMAR384 with 51 s subtracted and B is AMAR705 as stamped. This is a search convention. Test windows of ±1 and ±8 s do not establish the true clock error. Both tables must have recording fit ≥70 and the day must not be marked other. A schedule alone cannot give a usable sample. The 85 pairs lost at A and two more lost at B could include calls.

We used @sergey-nechaev's forward search in [T-3090](https://github.com/DenisSergeevitch/whales2human/pull/3090), reused in [T-3170](https://github.com/DenisSergeevitch/whales2human/pull/3170). We fixed A queries before reading B marks. The rule favors a long final interval. [T-3213](https://github.com/DenisSergeevitch/whales2human/pull/3213) shows how much a different search can change the catalogue. Here no run even passed the initial rhythm, direction, level, echo and quiet screen. No subsequent margin, rank, choice of B lag or hunting control can explain the empty panel. A wider search would need a separate plan.

## Can the matcher recover inserted sequences?

At the midpoint of each eligible joint interval we put an ideal series in the B table and asked whether the matcher picked **every inserted mark and no other**. Candidate matches require all gaps in order, agreement in direction within B, and similar median levels to A. In each scene the first observed B mark anchors the others. The matcher keeps the closest mark within 10 ms for each remaining time before checking direction. A competing mark can steal a position. An alternative echo or one animal heard along two paths can still fit compatible marks. Nothing here counts animals.

| Date | Length | Exact recovery | No insertion | One missing | Gaps reversed |
|---|---:|---:|---:|---:|---:|
| Nov 11 | 5 | 4/5 | 0/5 | 0/5 | 0/5 |
| Nov 11 | 8 | 3/5 | 0/5 | 0/5 | 0/5 |
| Nov 12 | 5 | 3/3 | 0/3 | 0/3 | 0/3 |
| Nov 12 | 8 | 3/3 | 0/3 | 0/3 | 0/3 |

Both search widths gave this same table, with no ambiguous matches. They reuse the same opportunities. The two November 11 recovery rates missed 90%. No negative control exceeded 5%, but even one false match in five opportunities would already be 20%. The empty-background check recovered every complete insertion. These are timing tests **after detection** using two ideal rhythms. They do not test missed source clicks, unknown paths, realistic direction error, masking or typical acoustic sensitivity. [T-3099](https://github.com/DenisSergeevitch/whales2human/pull/3099) also cautions against assigning a species from timing alone.

The next useful dataset would have an independently annotated set of short runs and hunting fragments in joint high-quality windows on several dates with verified relative clocks. Before comparing call types, check whether resolving competing marks by direction before choosing the closest time improves recovery in clutter without raising false confirmations.

## Reproduce

Use Python 3.12, NumPy 2.3.5, PyArrow 25.0.1, curl and a POSIX shell from the project root. Review the pinned [search](https://github.com/sergey-nechaev/whales2human/blob/9183f6636e0162574dcf8cdd0300be979df8fd15/experiments/coda-hunters/codas.py) and [inventory](https://github.com/eugeneasib/whales2human/blob/650c32e8c94cb4a1bac8447be0d802b8fbf682c0/experiments/ble-ais-overlap/headers.py) before using them. Keep source files outside the checkout. In the local run the two Parquets, header inventory and catalogue responses had already been downloaded. The retained record tables come from the repository.

```sh
set -eu
p=experiments/dual-confirm
d=$(mktemp -d)
u=https://raw.githubusercontent.com
curl -fsSL "$u/eugeneasib/whales2human/650c32e8c94cb4a1bac8447be0d802b8fbf682c0/experiments/ble-ais-overlap/headers.py" -o "$d/headers.py"
curl -fsSL "$u/sergey-nechaev/whales2human/9183f6636e0162574dcf8cdd0300be979df8fd15/experiments/coda-hunters/codas.py" -o "$d/codas.py"
for id in BLE2018-384 BLE2019-705
do
    curl -fsSL "https://github.com/lemonleks/whales2human/releases/download/whale-minutes/$id.parquet" -o "$d/$id.parquet"
done
python -I "$d/headers.py" "$d"
python -I "$p/check.py" "$d" > "$d/out"
diff -u "$p/result.txt" "$d/out"
python -I "$p/verify.py" "$d" > "$d/check"
diff -u "$p/verify.txt" "$d/check"
```

The program verifies SHA-256 of both modules and all tables, plus T-3537's four sorted header digests. It only loads click rows for eligible recordings. Codex separately enumerated A strings using relaxed rules. Every candidate confined to 3° about its own mean must put any two clicks at most 6° apart, allowing 0.01° extra for rounding. Even allowing all such continuations instead of greedy search and dropping the quiet test gave zero. An exhaustive nearest-time check on the same B backgrounds reproduced all 128 calibration decisions. Its initial argument order for levels and directions caused an exception. Fixing that check left the primary results unchanged.

## Sources

[SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive) · University of New Hampshire and JASCO Applied Sciences, ADEON team and NOAA NCEI, [ADEON Raw Passive Acoustic Data](https://doi.org/10.25921/0ysj-0c90) (2020). Archive terms apply. @lemonleks supplied derived click times, track membership, recording fit and day labels in [T-2986](https://github.com/DenisSergeevitch/whales2human/pull/2986). @alitsvin and @abarsegov contributed the earlier clock and orientation investigations. The quoted ownership of candidate rules concerns method authorship. Only header metadata, released tables and artificial insertions were analyzed. No raw audio, individual marks or spatial estimates are reproduced.
