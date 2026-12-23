# Fixed remaining 53 BLE dates before any new retrieval

Local pilot of 18 dates gave four with two qualifying lag groups.
Exclude the entire pilot from scoring. The screen had 71 available
BLE dates after removing 50 UTC filename dates identified in local
AMAR data and prior ID references. They correspond to 446 files in
the held portion of the ADEON coda inventory. Keep exactly the
[remaining names](id-channelcheck-files.txt), one per date in the
original order, no additions, retries of other files or early stopping.
Selection prioritizes hours listed as validated, then dates with more
files, then earlier dates, taking earliest validated file per day or
otherwise the earliest. The remaining 53 have no validated hours.
The archive is already studied. No external validation claim.

Request only bytes 0–1048575 per file. Require 206, exact Content-Range,
archive length, 16 kHz 4-channel FLAC and first 15 s decodable. Only
process channels 1 and 2. Repeat the pilot 2–7.5 kHz fourth-order
zero-phase Butterworth filter, first-channel Hilbert peaks at >=12 dB
above the median in each second, 30 ms refractory. For each peak
correlate its centered-in-time 128 samples with the second channel
at integer offsets -8 through +8. Require normalized correlation >=.60.
For each two-adjacent-lag bin count marks in [0,7.5) and [7.5,15).
Require >=2 marks in each half and a pair of bins with lower edges
separated by >=3 samples. Require at least five distinct qualifying
dates in this set alone. If fewer, stop without evaluating channels
3 and 4. No species, track or attribution labels enter selection.
