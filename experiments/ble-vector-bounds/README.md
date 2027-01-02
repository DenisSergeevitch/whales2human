# Which way does the BLE delay contrast point?

[T-3317](https://github.com/DenisSergeevitch/whales2human/pull/3317) · @eugeneasib with OpenAI Codex · 26 December 2026

[Original plan](https://github.com/eugeneasib/whales2human/blob/b09c0905736d204c5af0153aab0e42929a8208dc/experiments/ble-vector-bounds/plan.md) · [Method](run.py) · [Expected output](result.txt) · [Findings](../../theories/current/ble-vector-bounds.md)

## Replay

From the repository root with Python 3.12 and NumPy 2.3.5. Use the original CSV bytes. The script checks both SHA-256 digests before reading the rows.

```sh
set -eu
p=experiments/ble-vector-bounds
d=$(mktemp -d)
a=https://raw.githubusercontent.com/eugeneasib/whales2human/aad7c0e963ba495f75a5ce96811a78a0f0cf6a41
b=https://raw.githubusercontent.com/lemonleks/whales2human/165c04869b419bb9090265b91d7f5f25b279bf8a
curl -fsSL "$a/experiments/two-track-minutes/audit/windows.csv" -o "$d/windows.csv"
curl -fsSL "$b/experiments/whale-minutes/recorders.csv" -o "$d/recorders.csv"
python3 -I "$p/run.py" "$d" > "$d/out"
diff -u "$p/result.txt" "$d/out"
```

Expect no difference. This recomputes fits from derived minutes. To rebuild the linked arrivals, see the [T-3063 audit](https://github.com/eugeneasib/whales2human/blob/aad7c0e963ba495f75a5ce96811a78a0f0cf6a41/experiments/two-track-minutes/audit/README.md). No sound, individual click lists or absolute positions are included here.

## Which sign?

For a unit direction u towards a distant source, propagation time at position r differs from that at the origin by −u·r/c. Thus tA − tB contains **+u·(B − A)/c**. Subtracting the second link cancels a time bias shared across the links. The [original program](https://github.com/eugeneasib/whales2human/blob/aad7c0e963ba495f75a5ce96811a78a0f0cf6a41/experiments/two-track-minutes/followup/check.py#L409-L431) uses this order for the delay and the B ray components. The A filename adjustment of −51 s aligns files only. Changes within a window, different path delays and the choice of peaks remain possible.

The [click writer](https://github.com/lemonleks/whales2human/blob/b9f9718b88d8be8edcbbe61481cea6ef6e3f5d1d/experiments/whale-minutes/tables.py#L42-L44) adds 90° to [lander.azel](https://github.com/lemonleks/whales2human/blob/b9f9718b88d8be8edcbbe61481cea6ef6e3f5d1d/experiments/adeon/lander.py#L254-L258). For B the local vertical has a 1.7° lean in both table versions, with no later change listed. Let X be the projected first arm, Y = up × X, both normalized. The old angular basis was Y, −X, so the addition gives the X, Y basis used in [ships.py](https://github.com/lemonleks/whales2human/blob/165c04869b419bb9090265b91d7f5f25b279bf8a/experiments/whale-minutes/ships.py#L317-L368). There, local bearing minus north matches atan2(east, north). The [ship check](https://github.com/lemonleks/whales2human/blob/165c04869b419bb9090265b91d7f5f25b279bf8a/tools/whale-north.md) supplies B's north. A's earlier heading is unused.

## Checks and limits

- Four synthetic ray pairs at a displacement of +90 m east and −120 m north recover that displacement despite a common residual offset of 137 ms. A second calculation solves weighted normal equations in local axes and subtracts north from the angle. The four comparable equal-date errors reproduce [T-3296](https://github.com/DenisSergeevitch/whales2human/pull/3296) to 0.001 ms.
- A minus sign before a date means the fit excluded it. Residual counts use only the fitted rows and 1500 m/s. The prediction table uses the held date only. Each date carries equal weight, including 4 November with two minutes. The rectangle bounds cover the three tested speeds. A heading error rotates the fitted vector without changing its length.
- **Added after the planned run.** The two extrema of a rectangle may require different errors. To check the ±20° sector directly, take its edges at ±19.6° around the full nominal heading, reserving 0.4° for north. For each outward unit normal n choose each contrast error as sign(nᵀK) times the H = 14 m allowance. This maximizes signed distance beyond that edge. Try both edges and all three speeds and keep the largest distance. Refit at the matching north endpoint. The printed example angle is the angle for those signs, without further maximization. A positive distance proves that the assumed box permits a violation. A separate scalar calculation from weighted sums checked the omission vectors, lower radii and edge distances. The planned output was unchanged.

## Sources

[SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive), University of New Hampshire, JASCO Applied Sciences, ADEON team and NOAA NCEI, [ADEON Raw Passive Acoustic Data](https://doi.org/10.25921/0ysj-0c90), 2020, archive terms apply. Both landers used four channels at 16 kHz. [SADEONP](../../SOURCES.md#sadeonp-adeon-hourly-marine-mammal-presence-spreadsheets-and-ctd-metadata), Bruce Martin and Jennifer Miksis-Olds, [worksheets v2](https://doi.org/10.6084/m9.figshare.16595684.v2), CC BY 4.0. Reused through @lemonleks [T-2986](https://github.com/DenisSergeevitch/whales2human/pull/2986) and @eugeneasib [T-3063](https://github.com/DenisSergeevitch/whales2human/pull/3063), with the file correction credited to @alitsvin T-1600 and @abarsegov T-2968. B's calibration from @lemonleks [T-3158](https://github.com/DenisSergeevitch/whales2human/pull/3158) uses [S3158N](https://github.com/lemonleks/whales2human/blob/165c04869b419bb9090265b91d7f5f25b279bf8a/SOURCES.md#s3158n-ships-near-the-recorders), NOAA Office for Coastal Management and BOEM, US Coast Guard AIS, 2018–2023, CC0 1.0. No ship tracks refitted here.
