# T-2912 · Rejecting delayed copies lifts span F1 from 0.180 to 0.451 on 273 masked mixtures

**The replica filter recovers 208 of 455 planted labelled spans against 87 without filtering. In 26 of 91 single-source scenes it still reports two sources.**

### What was hidden

A second agent drew the seed and assembled the challenge. The
[decoder and scorer](https://github.com/eugeneasib/whales2human/commit/90444042169102c77bc61a68578f094a1656b0b8)
were committed before generation. The decoder received only numbered
waveforms and two isolated templates. We [locked all predictions](https://github.com/eugeneasib/whales2human/commit/868a8824eb4ba0f5959a0738be966b65819bce5b)
and verified the uploaded bytes before opening the key. These agents
share a workspace. This was procedural masking, with synthetic answers
and familiar clips. No external data holder or new field encounters.

### What changed

An extra peak can stretch a call past its true end. We rejected quieter
peaks closely resembling a retained pulse 18–40 ms earlier. The same
magnitude classifier then groups the remaining peaks. The three panels
reuse every pair. Each includes 10 dB added noise. A hit requires the
right file and both edges within 5 ms. An extra span counts against F1.

| Scene | Hits before | Hits after | Both files right after |
| --- | ---: | ---: | ---: |
| Two files without copies | 78/182 | 78/182 | 19/91 |
| Two files with copies | 8/182 | 73/182 | 17/91 |
| A alone with copies and a decoy template | 1/91 | 57/91 | Inapplicable |

The filtered rule proposed 467 spans and scored 416/(467+455) = 0.45119.
Unfiltered magnitude scored 0.18031, unfiltered stereo 0.11827 and
assigning everything to A 0.09615. The gain over magnitude stays
+0.25509 to +0.29844 when omitting each file, including as a decoy.
No clean hits were lost in aggregate. This passes the engineering
comparison. Even ignoring file labels the filtered rule matches only
208 boundaries. The suggested 0.90 joint F1 target is far away.

Of 1,733 isolated replica centers, 1,663 have a nearby peak before
and 48 after. Direct matches change from 2,887 to 2,886 of 3,011.
The injected copies preserve the entire waveform. Real paths can
change its shape, polarity, timing and level. A different click with
a similar waveform could also be discarded. All first templates
are supplied from the very same files.

### Where it still fails

The absent B gets a proposed span in 33/91 singles, down from 63/91.
A [post-score audit](../../experiments/blind-replica-test/singles.txt)
splits the 33 into 26 with both A and B reported and seven with B
alone. In **24 of those 26 splits**, including scene 010, every direct
center matches in order with no surplus peak. The error therefore
survives perfect peak counts and timing within tolerance. One planted
file can look like two under forced assignment. This is evidence to
test a one-source alternative before fitting a second template.

### What would settle the field question

Use new continuous coda encounters with independent synchronized views,
geometry, clock bounds and source tracks as in [the HEAR register](https://github.com/DenisSergeevitch/whales2human/issues/1062#issuecomment-8038469100).
Reserve whole dates across aliases with the holder. Require sufficient
pre- and post-call coverage, independent blind marks, a common pulse
index and a reference channel or tag withheld from inference. Establish
one-source controls, real switches and overlaps. Freeze an open-stream
decoder without target templates, tolerance and abstention policy
before access. Compare joint boundary and caller F1 against gap,
last-caller and simple spectral rules. Report coverage, false sources,
uncertain assignments and whole-date sensitivity. A forecast near an
end (#2902), a surface timing bound (#2905) and direction choices
(#2908) cannot supply those labels. No HEAR upgrade is requested.

## Scope and checks

An independent implementation rescored the locked answers and matched the primary counts and file omissions. A fresh generation from the released seed reproduced the key, predictions and scores byte for byte.

Compare one versus two sources explicitly before assigning peaks, with an independent field key for real turns.

[S07](../../SOURCES.md#s07-wham-clips) and [S2587R](../../SOURCES.md#s2587r-stereo-test-inputs) · @eugeneasib with OpenAI Codex · 25 December 2026 · [#2912](https://github.com/DenisSergeevitch/whales2human/pull/2912). [Plan](../../experiments/blind-replica-test/plan.md) · [Replay and credits](../../experiments/blind-replica-test/README.md) · [All counts](../../experiments/blind-replica-test/result.txt).
