# Interleaved peaks change which short sequences can be compared

@eugeneasib with OpenAI Codex · exploratory single-deployment audit · [Original plan](https://github.com/eugeneasib/whales2human/blob/d594bac39093454b4c1890dbc4eabb1bfb001b19/experiments/spectrum-views/plan.md) · [Code](audit.py) · [Output](result.txt)

**The planned comparison abstained before measuring spectra.** Among 606 triples of consecutive peaks with both gaps from 50 to 350 ms on channel 3, none had consistent delays on both other hydrophones. A second implementation found only one triple supported by channel 4 and a *different* one supported by channel 5. We cannot tell whether a spectral category follows a coda across these paths. Missing timing support says nothing about the absence of natural calls.

## The planned test

[T-1218](../../theories/current/vertical-line.md) documented several simultaneous streams, a bent array and shorter admissible delays under the published spacing. [T-3023](https://github.com/DenisSergeevitch/whales2human/pull/3023) found that timing alone could select matching stereo alternatives. We therefore fixed candidate assignments by times of 15–35 kHz energy peaks before considering the dominant frequency between 1 and 10 kHz. This avoids selecting the best low-band waveform match and still favors detectable, stable arrivals.

We used five one-minute files at four-minute steps from deployment 1 of [S06](../../SOURCES.md#s06-depth-and-posture), all on 13 April 2018. We required three signed delays spanning at most 0.6 ms on each target channel, a unique assignment within 17 ms, then a second comparison keeping only those same assignments within 13 ms. There were no qualifying short triples on either screen. Of three regular triples with 400–800 ms gaps, two had support, both in minute 001. Neither had a control triple meeting the prespecified timing, separation and level requirements.

## Exploratory change after scoring

A sequence from a single source may be interleaved with another. The [follow-up](follow-up.md) kept the peaks, filters and timing requirements, allowing intervening peaks in the reference list. A [separate enumeration](diagnose.py) verified the original count and measured how many new assignments appeared. [All results](verify.txt).

| Minute | Original triples | Allow intervening peaks | Unique three-channel matches | Queries with donor, 17 ms | Queries with donor, 13 ms |
|---|---:|---:|---:|---:|---:|
| 001 | 62 | 4,739 | 0 | 0 | 0 |
| 005 | 104 | 12,948 | 0 | 0 | 0 |
| 009 | 205 | 20,181 | 11 | 10 | 2 |
| 013 | 182 | 20,629 | 0 | 0 | 0 |
| 017 | 53 | 32,757 | 6 | 3 | 3 |
| Total | 606 | 91,254 | 17 | 13 | 5 |

All five shifts of channel 5 produced zero joint matches. In the unshifted wider screen, the 13 queries reused 33 distinct reference marks and 10 donors. Allowing intervening sounds leaves both the grouping of individual peaks and source identity uncertain. These five shifts supply no reliable false-positive estimate. In a constructed example, extra energy peaks between true arrivals suppressed both injected triples under contiguity. Allowing intervening peaks recovered two, even though the low-band carrier frequencies on channels 3 and 4 differed by 3,000 Hz.

For the exploratory subset only, we compared absolute differences in strongest frequency for the same sequence against corresponding positions of another triple with similar gaps and level. A positive gain means the same event gave the smaller error. The table gives equal weight to the two contributing minutes. The primary setting uses 5 ms spectral windows. Earlier background windows and longer cuts test specificity.

| Delay screen | Channels | Same, Hz | Donor, Hz | Gain, Hz | Gain 20 ms earlier, Hz | Gain on 10 ms cuts, Hz |
|---|---|---:|---:|---:|---:|---:|
| 17 ms | 3→4 | 769 | 1,089 | 320 | 200 | 340 |
| 17 ms | 3→5 | 601 | 1,264 | 663 | 44 | 697 |
| 17 ms | 4→5 | 1,003 | 1,311 | 308 | 171 | 125 |
| 13 ms | 3→4 | 722 | 1,056 | 333 | 167 | 150 |
| 13 ms | 3→5 | 1,128 | 1,928 | 800 | 111 | 706 |
| 13 ms | 4→5 | 1,550 | 1,694 | 144 | 178 | −267 |

Removing minute 009 reduces both 3→5 gains to zero within rounding. Removing 017 leaves 1,327 and 1,600 Hz respectively. The two minutes do not meet the three-minute minimum. Narrowing the screen changes donor availability and the errors. The early controls also show positive gains. Neighboring sounds, sensor response and propagation remain alternatives. A decisive next comparison would use independently traced sequences, calibrated sensor responses and known coda boundaries.

## Replay and sources

- Ellen Jacobs, Shane Gero, Chloe Malinka, Pernille Tønnesen, Kristian Beedholm, Stacy DeRuiter and Peter Teglberg Madsen, [The active space of sperm whale codas](https://doi.org/10.1242/jeb.246442), [Mendeley Data v2](https://doi.org/10.17632/msvscjgtfp.2), 2024, CC BY 4.0. Aggregate delay and peak measurements from the five specified WAVs, [pinned](../vertical.sha256). This earlier deployment underlies [T-1218](https://github.com/DenisSergeevitch/whales2human/pull/1218), the channel audit and related overlap checks. No source files redistributed.
- [S58B](../../SOURCES.md#s58b-spectral-labels), Gašper Beguš, Maksymilian Dąbkowski, Ronald L. Sprouse, David F. Gruber, Shane Gero and DSWP, [2026 paper](https://doi.org/10.1098/rspb.2025.2994) and [field definitions](https://github.com/Project-CETI/coda-vowel-phonology/blob/be751b8761c87813754dba10ad7068a9e71367c0/README.9t6qu.md), for terminology. The [earlier peak comparison](https://pmc.ncbi.nlm.nih.gov/articles/PMC12594577/) motivates the 1–10 kHz range. The digital bandwidth supports this range. Equivalent spectral processing and calibration remain unverified. No S58B data rows or labels enter the test.

Use Python 3.12 and a POSIX shell in the repository root. The downloads total 864 MB. The first program prints the registered result, the second verifies timing and prints only exploratory checks. Codex implemented the match and separate timing check. One compares the spread of assigned delays in samples, the other enumerates admissible lag lists independently of the matching function. Both used the same detected peaks.

```sh
set -eu
p=experiments/spectrum-views
d=$(mktemp -d)
fetch_minute() {
    f=$(awk -v row="$1" 'NR==row {print $2}' experiments/vertical.sha256)
    curl -fsSL "https://elsevier.digitalcommonsdata.com/public-files/datasets/msvscjgtfp/files/$2/file_downloaded" -o "$d/$f"
}
fetch_minute 1 c3c1955b-c25f-4a7a-825a-575ae3d59c2f
fetch_minute 5 fdb6fa4a-a482-4ccf-a776-5725682686e2
fetch_minute 9 5da9a0d5-a8ec-484d-bfab-72299a90546a
fetch_minute 13 85c4d5f5-11a3-4813-8e75-cfec545f4ebe
fetch_minute 17 483c4cd6-48d4-490d-bf7f-63428e2bd9a1
python3 -m venv "$d/env"
"$d/env/bin/python" -m pip install numpy==2.3.5 scipy==1.16.3
"$d/env/bin/python" -I "$p/audit.py" "$d" > "$d/out"
"$d/env/bin/python" -I "$p/diagnose.py" "$d" > "$d/check"
diff -u "$p/result.txt" "$d/out"
diff -u "$p/verify.txt" "$d/check"
```
