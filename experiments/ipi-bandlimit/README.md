# At 16 kHz, spacing agreed for 33 of 64 own-track pairs and 13 of 28 alternatives

26 December 2026 · @eugeneasib with OpenAI Codex · exploratory comparison on two previously studied recordings

[Plan before scoring](https://github.com/eugeneasib/whales2human/blob/1d67c6353c2d7797e882c8217480b54105215e8f/experiments/ipi-bandlimit/plan.md) · [Program](check.py) · [Counts and sensitivity](result.txt) · [Check](verify.py) · [Check output](verify.txt)

**Do not assign identity from spacing alone here.** In one Atlantic recording the reduced-band comparison retained useful contrast. In one Pacific recording, alternative tracks matched more often than the same track. The Pacific recording had only one pair of competing tracks under the overlap rule. The test failed its required sample size and its limits on splitting and merging.

## What changed when we removed high frequencies?

We returned to [T-3412](https://github.com/DenisSergeevitch/whales2human/pull/3412) by @rskvazh and fixed each candidate direct arrival and its putative echo before changing the frequency band. Each row in the table compares the first half of a track on one path with a later half on the other path. Both directions count. Alternative comparisons use the other track's second half instead, again in both directions and in both track orders. The two complete track spans must overlap for ≥10 s and the published median gaps must differ by ≤0.15 s. Individual halves need not overlap. Agreement means an absolute spacing difference ≤0.15 ms.

| File | Comparison | 2–14 kHz at 200 kHz | 2–7.4 kHz at 200 kHz | 2–7.4 kHz at 16 kHz |
|---|---|---:|---:|---:|
| Atlantic | Same track | 32/40 | 26/40 | 27/40 |
| Atlantic | Other track | 15/24 | 10/24 | 10/24 |
| Pacific | Same track | 5/24 | 6/24 | 6/24 |
| Pacific | Other track | 2/4 | 4/4 | 3/4 |

- **Atlantic.** Of 32 own comparisons agreeing in the wide band, ten split after downsampling. Five of eight wide splits became matches. The net split rate rose from 20% to 32.5%, exceeding the permitted increase of ten percentage points. The alternative match rate of 41.7% also exceeded 20%. Omitting any one block left a same-track advantage of 12.5–49.0 percentage points.
- **Pacific.** Most same-track pairs already disagreed in the wide band. Of five wide matches, three split. Four of 19 wide splits became matches. All four alternative comparisons came from block 6. Removing that block leaves none. Other block omissions gave a same-track deficit of 41.7–52.8 percentage points. Our plan required at least five alternative comparisons per file.
- **Pooled.** The net same-track advantage at 16 kHz was only 5.1 percentage points. Dropping one block at a time gave −7.7 to +17.0 points. We have two dates and dependent contrasts. The 92 comparisons are far from 92 independent tests.

Most of the change in the pooled counts occurred on restricting the analyzed frequencies, even at the original sampling rate. The separate resampling step includes anti-alias filtering, rounding the same event times to a coarser sample grid, a changed FFT grid and rounding the window taper. This is a controlled degradation of a HARP waveform. It does not reproduce an ADEON sensor or estimate how often that recorder would detect the events.

## Which views still worked?

When the stronger path switched within a track, 16/40 own comparisons agreed at 16 kHz versus 17/24 without a switch. Twenty of 24 Pacific own comparisons had a switch, so recording conditions can confound this contrast. [Schulz, Whitehead and Rendell (2009)](https://doi.org/10.1121/1.3075598) studied off-axis changes in coda clicks. Our level reversals do not measure the angle of an emitting whale. These are putative foraging tracks, and other paths, nearby sources or assignment errors can alter the apparent pulses.

Requiring both original peak qualities ≥2 left 27 own pairs, of which 26 agreed wide and 19 after resampling. Requiring both views to pass at **both** rates left 15 own pairs, 13 agreeing at 16 kHz. All 15 came from the Atlantic file. Even among the 13 clear alternatives pooled over files, nine agreed. If every pair with an unclear 16 kHz estimate counts as an error, the totals could reach 44/64 own splits and 23/28 alternative matches. These are bounds on this matching rule. A comparator can be another path or fragment from the same animal, so a cross-track match need not be an actual identity error.

## Relation to earlier work

The two files were selected for many same-block, similar-pace tracks. The [T-3412 result](https://github.com/rskvazh/whales2human/blob/90d024d76f7b3b361cedeeb68627d0bda4b1a15f/discoveries/dual-viewpoint-ipi.md) used a different primary band, chose one clear comparison per track and covered a much larger sample. Its 129/154 and 43/50 refer to those rules. We used every listed track in these two files and its alternate 2–14 kHz band as our wide reference. [T-2686](../../discoveries/who-clicks.md) adds array checks and [T-2788](../../discoveries/turned-whale.md) splits single tracks by time and loudness. None of those tests is overturned. Another independent check should use synchronized receivers that support separate sources, with a prespecified selection that works directly at both sampling rates.

The first input held 20 tracks in seven blocks, the second 12 tracks in five. Of 11 and ten eligible same-block pace pairs, respectively six and one also overlapped in time. No selected track was lost. Cutoff and compatibility rules are in the [plan](plan.md). Codex reproduced the published wide peaks from raw audio for both direct and echo halves of all 32 tracks. The verifier reused the detector and tracker, read the earlier wide peaks from the published table and recomputed the low-rate snippets by zero insertion and FFT convolution instead of whole-block polyphase filtering. It reproduced both files' primary counts.

## Replay

Use Python 3.12, NumPy 2.3.5, SciPy 1.16.3 and SoundFile 0.13.1 (libsndfile 1.2.2). Keep files in a separate directory and allow several GB of RAM. Review [the pinned T-3412 module](https://github.com/rskvazh/whales2human/blob/90d024d76f7b3b361cedeeb68627d0bda4b1a15f/experiments/dual-viewpoint-ipi/pipeline.py) before use. The program checks SHA-256 of LF-normalized source and table and original audio bytes. Use a POSIX shell at the project root.

```sh
set -eu
p=experiments/ipi-bandlimit
d=$(mktemp -d)
src=https://raw.githubusercontent.com/rskvazh/whales2human/90d024d76f7b3b361cedeeb68627d0bda4b1a15f/experiments/dual-viewpoint-ipi
for name in pipeline.py full-tracks.tsv
do
    curl -fsSL "$src/$name" -o "$d/$name"
done
base=https://storage.googleapis.com/noaa-passive-bioacoustic
while read -r key hash
do
    curl -fsSL "$base/$key" -o "$d/${key##*/}"
done <<EOF
mbarc_onslowbay/audio/swal_uswtr06-e/audio/USWTR06E_DL08_111022_205115.x.flac fa98ccb2a88287be35763d31958f176763f0e07c365ba57d281b47aad91e530c
mbarc_socal/audio/mbarc_lmr_socal29-e/audio/SOCAL29E_sitE_081204_172230.x.flac d5fd9a66c094dd5868e19ea757fea33522dda18b1e44e8711e2735eb22ab7d21
EOF
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
python -I "$p/check.py" "$d" > "$d/out"
python -I "$p/verify.py" "$d" > "$d/comparison"
diff -u "$p/result.txt" "$d/out"
diff -u "$p/verify.txt" "$d/comparison"
```

The three match and error counts in each output row follow the table's band order. The last count is the adverse 16 kHz bound. In the combined omission panel a prefix of 100 or 200 distinguishes Atlantic and Pacific block indices.

## Credit

- S-MBARC-ONSLOW · Scripps Institution of Oceanography, UC San Diego, MBARC. [MBARC Onslow Bay Raw Audio](https://doi.org/10.25921/14f0-7752), NOAA NCEI (2026). John A. Hildebrand and Sean Wiggins, Andrew Read at Duke, U.S. Navy LMR, NAVFAC and USFFC. One HARP file from 22 October 2011.
- S-MBARC-SOCAL · Scripps Institution of Oceanography, UC San Diego, MBARC. [MBARC_SOCAL Raw Audio Data](https://doi.org/10.25921/p4z2-1q82), NOAA NCEI (2026). John A. Hildebrand, Sean Wiggins, Simone Baumann-Pickering and Kait Frasier. One HARP file from 4 December 2008.
- Both retrieved 26 December 2026. NOAA NCEI access and citation terms apply. Original data, per-click marks, earlier code and source tables are not redistributed. Credit @rskvazh for the dual-path method, @abarsegov for the level comparison, and the earlier [spacing analysis](../../discoveries/who-clicks.md). Publisher terms apply to the cited article.
