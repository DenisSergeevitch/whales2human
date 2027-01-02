# Agreement on individual click pairs

[Plan](plan.md) · [Results and date breakdown](result.txt) · [All decisions](decisions.csv) · [17 review locators](shortlist.csv)

The comparison joins matched timestamps. The same link numbers across groupings carry no meaning. With the [T-3063 original links](https://github.com/eugeneasib/whales2human/blob/aad7c0e963ba495f75a5ce96811a78a0f0cf6a41/experiments/two-track-minutes/plan.md), [T-3238 raw groups](https://github.com/eugeneasib/whales2human/blob/6cc3a11839f5fbf8b58c47980bce762c274e4e1f/experiments/ble-regrouping/README.md), [T-3239 orientation check](https://github.com/DenisSergeevitch/whales2human/pull/3239) and [T-3246 tail screen](https://github.com/DenisSergeevitch/whales2human/pull/3246) already known, this is an exploratory measurement of stability on a single panel. Reusing two verticals on identical clicks adds no independent receiver.

## Replay

Run [the T-3238 replay](https://github.com/eugeneasib/whales2human/blob/6cc3a11839f5fbf8b58c47980bce762c274e4e1f/experiments/ble-regrouping/README.md) from its pinned revision through the detector step. Keep the same shell, versions, input directory `$d`, local audio and delay caches. Copy the pinned helper into that directory as shown below. There is no need for a second extraction if the same verified cache is already present. Python 3.12.16 and the same dependencies. The following two tables are derived, versioned inputs. The T-3246 paper trail includes a complete wave-height triple for every candidate, so the weather-independent cutoff uses the nine published dates without further missingness exclusions. The hourly weather file is not used by this rule.

```sh
p=experiments/ble-stable-pairs
curl -fsSL https://raw.githubusercontent.com/eugeneasib/whales2human/6cc3a11839f5fbf8b58c47980bce762c274e4e1f/experiments/ble-regrouping/regroup.py -o "$d/regroup.py"
curl -fsSL https://raw.githubusercontent.com/eugeneasib/whales2human/228157e1fda3bbca32dde68c84ce000b01635b65/experiments/ble-vertical/windows.csv -o "$d/tilts.csv"
curl -fsSL https://raw.githubusercontent.com/eugeneasib/whales2human/704e910b3e4add759b82912fe5ffee9c3499b255/experiments/ble-waves/minutes.csv -o "$d/minutes.csv"
python3 -I "$p/stable.py" "$d" "$d/stable.csv" > "$d/stable.txt"
python3 -I "$p/shortlist.py" "$d" "$d/stable.csv" > "$d/shortlist.csv"
diff -u "$p/result.txt" "$d/stable.txt"
diff -u "$p/decisions.csv" "$d/stable.csv"
diff -u "$p/shortlist.csv" "$d/shortlist.csv"
```

Expect no differences. [stable.py](stable.py) checks input hashes, reconstructs each original and regrouped quartet from its marks and verifies the IDs against both previous studies. It also checks that raw group sizes match the T-3246 measurements. The helper imports only after its hash is checked. Freshly generated delay arrays are local, as in the T-3238 replay.

## Columns and decisions

- **all_three** requires a qualifying quartet in all three extractions. **unique_map** requires exactly one acceptable assignment in each comparison with the original. This is uniqueness of a pairing after selection. Multiple quartets can still have qualified at selection.
- **old_first** and **new_first** give the zero-based raw partner of original link one. Blank means the assignment failed. **match1**, **match2** and **bins** count shared original hits and bins after intersecting both assignments. They are set to zero if either assignment is missing.
- **agreement** requires the click and bin minima. **pre_veto** adds the strict original screen and direct-path bound. **tail_clear** is blank when unassessable. **accepted** requires all three checks, including the fixed screen on the original T-3238 raw groups. **depth** marks the additional overlap with the earlier depth test. The three control columns use the same final gates.
- [shortlist.py](shortlist.py) adds a post-score check for non-unique original choices at either stage. The gap columns subtract the second depth from the first in original order. Blank means missing. Group IDs are local. UTC is the corrected start. The five prior examples are retained in the full table even though none was selected.

## Sources

University of New Hampshire, JASCO Applied Sciences, ADEON team and NOAA NCEI, [ADEON Raw Passive Acoustic Data](https://doi.org/10.25921/0ysj-0c90), 2020 ([SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive), see NCEI for terms). Daily annotations via [SADEONP](../../SOURCES.md#sadeonp-adeon-hourly-marine-mammal-presence-spreadsheets-and-ctd-metadata), Bruce Martin and Jennifer Miksis-Olds, [v2](https://doi.org/10.6084/m9.figshare.16595684.v2), CC BY 4.0. [@lemonleks’s T-2986](https://github.com/DenisSergeevitch/whales2human/pull/2986) supplies the screened tracks and array geometry. Credit @alitsvin [T-1600](https://github.com/DenisSergeevitch/whales2human/pull/1600) and @abarsegov [T-2968](https://github.com/DenisSergeevitch/whales2human/pull/2968) for clock and orientation work. [@GusevV1987](https://github.com/DenisSergeevitch/whales2human/pull/3063#issuecomment-8076109025) supplied the original manifest and alternative grouping description. No raw audio or source click rows included. [T-3246](https://github.com/DenisSergeevitch/whales2human/pull/3246) supplies measured tail ratios. Its weather adjustment failed its improvement criterion. We use only the acoustic ratios and the date-excluded constant threshold. All decisions concern detected paths. The synthetic check exercises downstream matching on two time lists with a clear tail flag supplied by construction. It tests neither the waveform detector nor biological accuracy.
