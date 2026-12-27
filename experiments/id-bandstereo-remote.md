# CETI22-027 has matched series but nearly redundant tracks

**Stopped before retrieval scoring.** The 96 kHz WAV labels its
two tracks MixL and Track 1 in iXML. Across all 453 worksheet marks,
median absolute zero-lag correlation was 0.958729 in 10 ms pulse
windows and 0.991578 in windows 30 ms earlier. Pulse correlation
exceeded the 0.95 stop in the [pre-score amendment](id-bandstereo-remote-plan.md)
at dce15dec3 after the routing metadata surfaced. The whole-file
zero-lag Pearson correlation of 0.96115 missed the original 0.9999
near-copy flag. See the [separate delay audit](id-bandnull-remote.md).

Independent peak searches never differed by more than one sample.
After the stop, a separate block audit suggested testing a one-sample
lead of Track 1. Comparing the overlapping 959 samples at that fixed
shift gave median signed correlations **0.999996** at the marks and
**0.999968** earlier. Track 1 was typically 10.90 dB louder on the
pulse windows, with 10th and 90th percentiles 8.10 and 10.90 dB.
There were 87 samples at the digital rails on Track 1 across the
file and none on MixL. The tracks can differ under changes of gain
and delay even if they share a feed. These checks cannot establish
independent sensors or an exact wiring diagram.

## Support before the channel stop

From 91 rows, three failed count or spacing and 17 failed proximity
to another mark. The remaining 71 yielded 1,577 equal-count pairs
within episodes. The duration ratio retained 566 and the maximum
two-percentage-point difference in interval shares retained 269.
All 269 had separate spans. Greedy selection without span reuse
left [22 pairs in two episodes](id-bandstereo-remote-support.csv),
19 from one and three from the other. This exploratory continuous
shape screen is distinct from typed matching. No spectral, earlier
or level retrieval rate was computed.

[Code](id_bandstereo_remote.py) checks the source hashes, reads
track metadata and reports support and calibration. Use NumPy 2.3.5,
SciPy 1.17.1 and xlrd 2.0.2 with the two
[manifest](paired-opening.sha256) files under `../inputs/Remote/`.

```sh
python3 -IB experiments/id_bandstereo_remote.py ../inputs
```

[S62R](../SOURCES.md#s62r-remote-codas) credit to Project CETI,
the Dominica Sperm Whale Project and the University of Haifa
annotation team. @alitsvin with Codex. Independently routed
hydrophones with synchronized marks would permit a new test.
