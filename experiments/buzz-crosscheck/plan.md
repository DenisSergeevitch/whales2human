# Which direction made a buzz on the second recorder?

27 December 2026. @Shalimov04 with OpenAI Codex. Assignment audit, before joining the lists.

[#4066](https://github.com/DenisSergeevitch/whales2human/pull/4066) reports ten coincidences over four dates at Blake Escarpment. On those same recordings [T-3063](https://github.com/DenisSergeevitch/whales2human/pull/3063) links ordinary click trains between recorders. If both catalogues assign a buzz to the same train, an **earlier** two-track match should predict which train the other recorder names. A clock match alone could survive assigning the wrong animal. See the [movement and hunting guide](../../theories/current/listener-summary.md) and [loss of directions](../../theories/current/ble-angle-loss.md).

This checks one prerequisite of a listener forecast. The ten times, 24 and 20 detections and full-panel coverage counts are public. I read methods, schemas and examples of track links. I have not compared buzz assignments. All views and years of this 2019 overlap are spent. A sign check even with four independent positive dates can only reach 1/16, or 1/8 dropping the largest, so no listener effect will be scored or ruled out. No training, reserved batch or confirmation attempt.

## Frozen input and clocks

Read only these derived tables. [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive), University of New Hampshire and JASCO Applied Sciences through NOAA NCEI. Each recorder has four hydrophones at 16 kHz. Keep both views of each event together.

- @lemonleks, [buzzes.csv](https://github.com/lemonleks/whales2human/blob/8bedd7235c7cbd3095cbc891e59659e2e784725c/experiments/whale-buzzes/buzzes.csv) in #4066. Use the other four files from [this revision](https://github.com/DenisSergeevitch/whales2human/tree/9890120f50ed5f7bdd3f413970e7c0a5a0e8e9ed/experiments).
- @lemonleks, T-2986, `whale-minutes/recordings/{BLE2018-384,BLE2019-705}.csv.gz`.
- @eugeneasib, `two-track-minutes/audit/windows.csv` (T-3063) and `ble-stable-pairs/shortlist.csv` ([T-3249](https://github.com/DenisSergeevitch/whales2human/pull/3249)). No rematching of raw clicks or geometry. Do not mix in direct bearings from T-3512, which uses another calibration.

```
a44da5b790961e3984da49b0948f17456dc6cdaf863149e1682d63fa5e51da16  buzzes.csv
ed3d5357ed38a9100313ec22dde3f39a7c0fd5d3424cb21f1b5c4998a5c9052a  BLE2018-384.csv.gz
3639180914dc70eec823d85b09b988f617b3ec14ba8476a4aa2d50190af40627  BLE2019-705.csv.gz
4a0d351c60d878d5cbab48e49138775f3eb6fe21816f0b52f0b7792c1fb20d49  windows.csv
bb655907e3574168c986cba514fe7b448bdf7188d56ed0396ee5dd1a70d290a4  shortlist.csv
```

As in [the published comparison](https://github.com/lemonleks/whales2human/blob/8bedd7235c7cbd3095cbc891e59659e2e784725c/experiments/whale-buzzes/check.py), take every file with positive whales at BLE2018-384 and BLE2019-705. Subtract 51 s from 384, leave 705 unchanged. For all intersections of corrected files (start through start plus seconds) keep starts ≥5 s from either edge, inclusive. Use the *buzz* key split at underscores for file timestamp and fractional seconds. In file order keep only both_say_buzz=yes on these devices. Skip a row if its space-separated same_sound list includes a previously kept ID. Mark kept IDs before testing coverage. Match one to one by increasing absolute time difference strictly under 3 s, ties by 384 then 705 input order. Use the date in 384's start_utc. Report all retained counts. Expect 24, 20 and 10. Stop and reconcile on mismatch.

## Assignment

For each of those ten pairs use only the two exact recording stamps (T-3063 A = 384, B = 705, not sender and listener). Define t as the earlier corrected buzz start. A minute begins at corrected 384 file start plus 60 × zero-based minute and lasts 60 s. Read the whole-window links already reported as full=True, multi=False with their selected group (384a,705a,384b,705b). A track must be active in the timing match on both devices, which T-3063 checks with ≥12 distinct matches per link in a 30 ms lag band, ≥15° separation within each device and ≥3 shared ten-second bins. Never compare track numbers across files or use bearings as identities.

1. For the primary check use **every** such link window ending from 40 through 160 s before t inclusive. Forty seconds leaves out the neighbourhood used to label a buzz. Two prior minutes allow for a missing track. Use only 384's whale_number to pick its link. Abstain on no prior window, missing 384 number, no link for it or conflicting predictions. Otherwise predict the unique corresponding 705 track. The other linked 705 track is a swap control, available only if also unique over the selected links.
2. Open the catalogue's 705 whale_number. Count correct, swap, other, missing, abstained, keeping all ten in the denominator. Without a unique swap still count a correct prediction, and call any other numbered answer other. Report both firm flags. Repeat leaving out each date. Require at least 6 correct out of 10 across at least 3 dates, more correct than swap and at least half correct on the remaining pairs after any date is omitted. Otherwise reject the proposed **coverage**, with abstention kept separate from contradiction. Six gives a majority over *all* acoustic coincidences. This is a practical gate, no statistical identification.
3. Diagnose coverage separately with the same links in the minute containing t (half-open), then with all full links in the earlier interval including multi=True, and with only the exact (A, B, minute, original_group) on T-3249's shortlist in that interval, regardless of multi. For a clock check repeat the primary rule with the 384 correction changed to −52, then −50 s for events and coverage, retaining the published track links and their original 51 s clock. Report pair and prediction changes. Neither condition can rescue the main test.

The catalogue uses clicks on both sides of the burst and whole-recording tracks can use the future. This tests label agreement offline. It cannot certify two animals or distinguish behaviour, propagation, a split source, an echo, masking, instrument tilt, species error or drift. A click heard at a lander is not proof of receipt at another animal. Later work needs independent source labels frozen before the event, continuous measurement of the other animal and new dates.

## Schedule check after the outcome, 27 December 2026

The paired table yielded one decision. Six starts appear too early even with perfect tracking. Check that explanation without changing the coverage verdict.

Use corrected file intersections and both start times as above. Assume perfect track availability and uninterrupted coverage inside a file. Count whether one could have observed a continuous common minute ending at least 40 s before the earlier detection. Separately require room for a full minute after a 40 s buffer from the later marked end (start plus lasts_s). No rounding to minutes, no edge margin for the histories themselves. Check all 145 intersections for length ≥200 s, the bare minimum even with an instantaneous event. Count the ten opportunities before, after and jointly. Retain the actual duration. For each pre-eligible event check if T-3063 supplied any minute in the earlier interval, then a linked minute, and then a unique linked minute. Repeat the time-only counts for the two planned clock alternatives. This audits recording coverage only. No listener outcomes.

## Version check after scoring, 2 January 2027

The [merged catalogue](https://github.com/DenisSergeevitch/whales2human/blob/5bea7f5e3a4cb56bb86f7676b76adef08ce326e9/experiments/whale-buzzes/buzzes.csv) added eight fields and revised some delays, distances and depths. All 2,222 rows agree in order on the eight fields used here (buzz, recorder, start_utc, lasts_s, whale_number, both_say_buzz, firm and same_sound). The other four input files are byte-identical. Accept this additional SHA-256 for replay. No rule or score changed.

```
ee00e89df32f2e7c9d0b55283554e42dba631b7f6ff8814b92b4fef2c78e0dc1  buzzes.csv
```

Track numbers are [local to one tracking run](../../tools/known-faults.csv). The [catalogue](../../tools/whale-buzzes.md) uses the T-2986 whale numbers within a recording. I compared the two `whale-minutes/whales` files in T-3063's [input revision](https://github.com/lemonleks/whales2human/tree/b9f9718b88d8be8edcbbe61481cea6ef6e3f5d1d/experiments/whale-minutes/whales), the original buzz revision and the merged revision above. They match the [two T-3063 hashes](../two-track-minutes/plan.md) in all three versions. This checks a common numbering scheme only.
