# Help find more sperm whale codas

**Can you find an isolated click group that the catalogue missed?** Start with one minute of open audio. A convincing machine imitation, a missed call or a minute with no candidates helps us learn where the search fails. If you have field experience, an independent listening judgment is especially useful.

## Try a minute we know

This is a replay on familiar material from [NOAA PIFSC's Pacific Islands Passive Acoustic Network](../../SOURCES.md#s2636p-pacific-islands-recordings-of-noaa). Use Python 3.11 or 3.12 with the [viewer requirements](README.md#try-a-real-clip) installed. Run from tools/coda-library. The original FLAC is about 482 MB. Keep it outside the repository.

```sh
D=$(mktemp -d)
F=PHR_A_04_110617_141230.df20.x.flac
U=https://storage.googleapis.com/noaa-passive-bioacoustic/pifsc/audio/pipan_10/phr_a/pipan_phr_a_04/audio
curl -fsSL "$U/$F" -o "$D/$F"
echo "428ffe9bf6106c43a5e2491bba273bf6f25f838aa4982a835d95da12fdd5cf94  $D/$F" | shasum -a 256 -c -
python find_groups.py "$D/$F" 73380 > "$D/proposals.csv"
python serve.py --csv "$D/proposals.csv" --audio "$D"
```

Open [the ten marks](http://127.0.0.1:7874/library#coda-3b9d279045bd722a) and compare [the shorter proposal](http://127.0.0.1:7874/library#coda-a97ef6cbf6eabc77). Listen at 1×, zoom out for context, then zoom in for the waveform. Which boundary would you keep?

Our replay yielded 15 proposals. Ten marks starting at 73408.1674 seconds matched the published candidate `coda-96be25b1e0` in [OpenWhale v1](README.md#browse-openwhale-coda-library-v1). A higher threshold also picked out its first six marks. These share the same audio. Count them once at most. This example checks the detector and file clock. The animal and interpretation remain uncertain.

## How we look

1. **Start from a rhythm or from raw audio.** The [earlier OpenWhale search](../../experiments/openwhale-click-coda-fastscan/README.md) filtered existing detector output by score, duration, click count and gaps. The [minute screen](find_groups.py) starts from the waveform and needs no model or labels.
2. **Look for broadband peaks.** On 10 kHz mono files, compare each frequency bin with its median background in the minute. Average the log contrasts across 1.8–4.8 kHz in 6 ms windows every millisecond. This reduces the influence of persistent narrow tones. A changing spectrum or loudness alone cannot identify a whale.
3. **Keep alternatives visible.** The screen sweeps contrast thresholds from 8 to 45 dB, splits runs at gaps over 255 ms and tests 5–12 peaks. It favors uneven gaps, similar peak levels and separation from surrounding peaks. It refines each time within 3 ms on the filtered waveform. All outputs start at weak level D. This simplified first pass omits the original recording-specific ranking and blind review. It misses even rhythms, short codas and crowded exchanges.
4. **Try to explain it away.** Inspect at least 30 seconds either side when available. Look for a continuous train, an engine beat or a clock that continues through apparent pauses. Compare repeated waveforms at short delays and beyond 90 ms. Check both earlier and later peaks. A surface or bottom return can split one click into two. Low bandwidth can hide useful distinctions. Leave ambiguous groups unresolved.
5. **Follow the encounter.** Check earlier and later minutes on the same recorder. Overlap windows by at least eight seconds because the screen omits two seconds at each edge. For a wider search, record which hours within a day on either side actually have coverage. Use the deployment clock across duty-cycle gaps. Compare shared marks, subsets, other channels and nearby recorders before counting a new event. Acoustic similarity alone cannot assign a caller.

## Contribute one reproducible result

Pick an open recording and check the [source restrictions](../../SOURCES.md) and [encounter register](../encounter-register.md) first. Leave reserved recordings and dates untouched. For a fresh test, choose new dates and fix the sampling, exclusions and acceptance rule before inspecting results. Keep an entire encounter on one side of a split. Use the command above with your own filename and start second. A header alone means no proposal passed.

For an independent review, shuffle equal-length clips with same-recording controls. For example, place similar gap patterns on unrelated real peaks. Hide scores, filenames, target status and existing judgments. Record clear, doubtful or reject and a reason before revealing the key. Then recheck longer context. Report control results, misses on known calls and how many minutes were searched, including empty ones. Keep AI judgments separate from human ones.

[Open an issue](https://github.com/DenisSergeevitch/whales2human/issues/new) with a replay others can check, or send a small PR with a detector improvement and a counterexample. Reference T-5209. A useful report fits in six lines.

```text
Archive, source credit, version, rights and public recording identifier
Channel, sample rate, file offset, searched duration and coverage gaps
Command, code revision, settings and changes after looking
Proposed marks if shareable, group boundaries and possible duplicates
Evidence for and against a coda, including echoes and machine timing
Reviewer type, blind or informed, target and control counts, uncertainties
```

Link permitted originals. Keep recordings, restricted times, private notes, review keys and sensitive positions out of Git. Share a negative result even if the only improvement is a clearer reason to reject a candidate.
