# Zeros that may not be silence at Green Canyon, Gulf of Mexico

28 December 2026, @lemonleks, [#4540](https://github.com/DenisSergeevitch/whales2human/pull/4540). The smaller half of the note on [faults in open tables of clicks](README.md). The stretches are in [the list](silences.csv).

The sperm whale table [S397G](../../SOURCES.md#s397g-gulf-click-classes) by John A. Hildebrand gives for each five minutes the clicks and the seconds of effort. [gulf.py](gulf.py) sets it against [S2808G](../../SOURCES.md#s2808g-gulf-dolphins), other whales and dolphins on the same recorders, by John A. Hildebrand, Kaitlin E. Frasier and Sean M. Wiggins, whose files say when the recorder was on ([output](gulf.txt)).

- **6 May 2015, 08:55, to 30 May, 04:25:** S397G has 6,858 pieces, 6,849 of them with the full 300 seconds of effort, and clicks in 12. The [list](silences.csv) begins five minutes earlier, with the piece in which the effort of the other table ends
- **Against it:** the effort of S2808G ends on 6 May at 08:51. So does the calendar in the [code](https://github.com/MarineBioAcousticsRC/2010-2021_timeseries_analysis/blob/26a0571303a9dd200a26f085c4fc8efdf6efe0c5/gofmx_dates4.m) of [Frasier and others 2024](https://doi.org/10.1038/s43247-024-01920-8). A [report of the laboratory](https://www.cetus.ucsd.edu/docs/reports/MPLTM662-2022.pdf#page=10) gives 198 days of recording for a deployment of 234. [Solsona-Berga and others 2024](https://doi.org/10.3354/meps14693) shade the time in Figure S3. In S397G itself ships take out some seconds at least every eighth day at this place, and here for 23 days not one
- **For it:** the lists of deployments in both archives still give 10 June as the end
- **27 March 2014, 02:30, to 29 March, 06:05,** 620 pieces, clicks in one. The calendar has a gap there, and the 27th and the 28th are two of only three days in 258 from which no second was taken out for ships. The files of S2808G cover most of this time
- **What leaving them out changes:** in May 2015 there are clicks in 5.5% of the pieces with 299 seconds of effort or more as the table stands and in 31.3% without the stretch and the piece in which it begins. That May goes from the quietest of seven to the busiest, though it then rests on five days. All years together go from 15.5 to 15.7%
- **The two papers of 2024 keep a record of effort of their own.** We did not test their trends
- **The other way round:** the head of the S2808G files says that the recorder at Mississippi Canyon ran through in April 2011. From the 14th to the 26th none of the six kinds is marked, and S397G lists a gap there. A candidate: do not fill these days with zeros
- The deployment that S397G calls GC08 is `_GC_09` in the files of S2808G. Join the two by place and time

**Five analyses of this project count the silence of S397G.** We ran their programs with and without both stretches: [gulf-males](../gulf-males/README.md), [gulf-visits](../gulf-visits/README.md), [T-397](../../theories/failed/gulf-presence.md), [gulf-calendar](../gulf-calendar/README.md) and the first count of [before sunrise](../../discoveries/before-sunrise.md). Some estimates move a little and no conclusion changes. We did not run those that need more data than this table.

## What we do not know

Why the tables differ, and what the authors would say. Nobody outside has been told yet.

```sh
python3 gulf.py SPERM.zip DOLPHINS.zip      # gulf.txt. The archives are at GRIIDC, https://data.griidc.org/download/dataset/2324 and /3662, without a login
```
