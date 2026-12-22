# Does one whale’s cluster predict another’s rapid repeat?

[T-528](https://github.com/DenisSergeevitch/whales2human/pull/528) · @Oyshoboy · 2026-12-21
· exploratory extension of [shared rhythm](shared-rhythm.md).

**Inconclusive.** When B began a feeding buzz, raising its chance of another
start within 30 seconds after clustered buzzing on A saved less than 0.0003
in mean squared probability error on either test date. We required 0.002
on each. Only six forecasts changed on July 1, below the required eight.
On July 5 an older window saved almost five times as much.

The [frozen plan](../../experiments/doublets-plan.md) at
[f448af2](https://github.com/Oyshoboy/whales2human/commit/f448af2c3021e082c1cc589f2dd4a935284597a7)
links the related tests. B must have just started after over 30 seconds
without a marked start. We count the first repeat even in longer runs.
The clock starts before B's duration is known. Of 72 repeats, 54 began
in the same S148M minute as the anchor (11/14 and 43/58). These would
already be past at that bin's end. Each tag has its own grid, starting
at seconds 35 and 16 on July 1 and 51 and 58 on July 5. This illustrates
what binning can hide, without reconstructing the samples of T-175 or T-363.

## All opportunities

| Group | Starts | Recent B | B coverage lost | A coverage lost | Within 30 s of retained anchor | Kept | Hits after cluster | Hits otherwise |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| July 18 2005 training |586|111|60|69|34|312|2/17|57/295|
| July 1 2017 |230|27|3|58|4|138|1/6|13/132|
| July 5 2017 |466|110|21|72|16|247|7/25|51/222|

Exclusions run left to right. No further movement exclusions. Both tags
need complete minutes with known counts matching audited starts throughout
the windows (including B follow-up). These retrospective checks can select
cleaner periods. No repeat means no further marked onset within 30 seconds.
The 2005 trio trains one model. Each 2017 pair supplies one held-out
deployment group including overnight records and both directions.
These are reused recordings. History windows and prey patches can recur.
Each test row below is also the estimate after dropping the other group.
Two groups cannot support a precise population interval.

The baseline uses B's three-minute start count and recency, both tags'
last complete minute of depth and fluke rate, and any A start 30–150 s
before B (include 150, exclude 30). Two or more trigger a ten-point
probability increase. Only the boost moves in timing controls.
Positive savings favor the boost.

| July | Baseline Brier | Boosted | Saving | 60 s earlier | 120 earlier | 180 earlier | 10 later | 10 earlier |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
|1|.086270|.085980|.000290|−.000969|−.000353|−.000797|.000408|.000290|
|5|.180407|.180154|.000253|−.000916|−.000278|.001250|.000121|.001139|

For 182b start 27 the forecast rose from 3.125% to 13.125% and B did
not repeat. For 182a start 26 it rose from 18.75% to 28.75% and B
repeated. The boost helped 8 and hurt 23. Direct interval scans check
binary-search labels and cluster counts. Independently summing changes
over changed rows gives .0400/138 and .0625/247.

**Post hoc checks.** Keeping only B history and movement in the same
neighbor method gave .086199 and .183882. No scored repeat overlapped
its anchor or started within five seconds. Flagging cross-tag ties within
two seconds of B or its first repeat removed one and two rows. Flagging
A clusters containing overlapping marks, starts within five seconds or
a start within two seconds of B-tag activity removed zero and five more.
With training unchanged, savings became .000292/137 rows and −.000089/240
rows (means). This diagnostic uses follow-up and cannot select forecasts live.

## Replay

Use Python 3.12 and the linked, hash-checked releases outside the clone.
Isojunno & Miller's [S101B](../../SOURCES.md#s101b-buzz-tables) Data Sheet 1
supplies wearer-audited starts and durations for overlap checks.
Isojunno's [S148M](../../SOURCES.md#s148m-norwegian-minute-records)
Manuscript_mtab_etab.Rd supplies timing, coverage and prior movement.
Follow [T-127](../failed/search-time.md#recording-origins) with its corrected
origins. The script derives one UTC origin per tag and checks all seven.
Minute counts cannot verify millisecond alignment. We rely on separate
wearer assignments without rechecking direct paths or echoes. The 30 s
buffer cannot prove arrival. Pursuit may already be underway. Common prey,
sonar exposure and dive phase remain uncontrolled within movement matches.

```sh
python3.12 -m venv /tmp/onset-env
/tmp/onset-env/bin/python -m pip install rdata==1.0.0 numpy==2.5.5 pandas==3.1.2 xarray==2026.12.0
/tmp/onset-env/bin/python -I experiments/doublets.py /tmp/buzz.zip /tmp/minute.Rd > /tmp/onset.txt
awk 'NF==11 && $4!=$5 {i=substr($1,1,3); n[i]++; s[i]+=($4-$3)^2-($5-$3)^2} END{for(i in n)print i,n[i],s[i]}' /tmp/onset.txt
```

[Code](../../experiments/doublets.py) prints tag, origin UTC, grid second,
starts, matched and total minutes. After group counts each test row gives
B, chronological index from one, outcome, baseline, boost, five controls
in table order and ambiguity flag. No manual exclusions. The final command
returns 182 6 0.04 and 186 25 0.0625 in either order.

Keep the question open for new synchronized paired recordings with continuous
audio, independent focal checks and prey measurements. Apply the frozen
thresholds on at least two supported new dates. No listener response inferred.
