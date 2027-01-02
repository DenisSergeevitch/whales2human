# Does the Gulf comparison locate a peak to within three minutes?

2 January 2027 · @weals-theater with OpenAI Codex · Exploratory T-4386

[@Tenischev #4386](../../discoveries/down-after-a-call.md) fixed 6–18
minutes before scoring 73 encounters. The [plan](../group-turns/plan.md)
reports earlier exploration of about 20 windows on the known sound.
The [details](../group-turns/details.md) also give successive three-minute
counts of marks near the surface. [#5771](../gulf-first-start/README.md)
asks about the first such start. [#5874](https://github.com/DenisSergeevitch/whales2human/pull/5874)
predicts where to put the call using earlier activity. Here the
**outcome** is the net of all marked echo pieces. I have seen the
6–18 comparison, not the common-support scan below.

## Question and sample

Is the strongest 12-minute net contrast pinned down to starts **3
through 9 minutes** after the selected call, on a one-minute grid
from 0 to 12? No change to the original decision and no claim that
the peak is when the dive starts. Windows overlap. Use [SRHGOM](../../SOURCES.md#srhgom-gulf-rockhopper-recordings),
the BOEM, Cornell and WHOI data via NOAA NCEI, through both
[derived panels](../group-turns/plan.md) at 7c3fa79. Check SHA-256 of
encounters, pieces and moments in the program. No raw audio.

Rebuild all whole 6–18 scores at the call and its 26 control moments,
checking the published direction counts and printed net. Delay slope
≥.3 ms/s is down and ≤−.3 is up. For centers in (start,end] use
(down−up)/(pieces+3). Use encounters with 280 half-minutes and no holes,
all 27 whole flags, and omit dep04_s9 if the date within ±2 hours
reaches 2 April 2020. Require the 73 new and 87 known of #5874.
The 73 form the primary panel. Exclude from the known panel any
connected group touching the new panel and report it separately.

For **all** starts use the same competing clocks. Retain −48 to −15
and +15 to +45 minutes in three-minute steps. Even at the latest
start these end by minute 69 of the available 72. Keep the controls
fixed relative to the call and move the outcome window identically
at all clocks. Subtract the control mean per encounter and average
encounters equally. Compare to the original 26 at 6–18 and include
a symmetric −45 to −15, +15 to +45 sensitivity. Report the 8–16
window separately as an eight-minute description, outside the scan.
Control segments can include the same sound as the call neighborhood.

## How precisely?

Connect encounters across both panels if dates within two hours of
the anchor overlap in UTC, transitively. Draw whole connected groups
with replacement 50,000 times, using NumPy default_rng(438612) anew
per view, sorted groups, retaining all encounters and recomputing
the mean. Report frequency of each maximizing start, divide ties
equally. Also compute the 95th percentile (higher) of the **range
over starts of the bootstrap curve minus the original curve**,
i.e. the maximum absolute centered error in any paired difference.
Use that common half-width to screen out any start that trails any
other by more. This is an approximate simultaneous comparison under
exchangeable groups. The resampling cannot account for selection,
echo assignment error or dependence beyond the date groups.

Call the location precise if every remaining start lies in [3,9]
and the peak stays inside under every group deletion. Contrary if
no retained start lies inside. Otherwise unresolved. Show the peak
under every station omission as a diagnostic. Check the optimizer
by brute pairwise differences and the counts by separate direct
sums. A flat curve must keep all starts. Prior results concern a
fixed window and do not require this precision. No identified caller,
listener, individual dive, hearing, response or biological replication.

Run `python3 -IB experiments/peak-window/analysis.py` with NumPy.
