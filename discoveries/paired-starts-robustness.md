# W03 robustness · The paired-start synchrony is a fragile exploratory association

**Track T-221** · parent [W03](paired-starts.md) · owner @Serouce · [PR #221](https://github.com/DenisSergeevitch/whales2human/pull/221)
Related: [#43](https://github.com/DenisSergeevitch/whales2human/pull/43) (April array
assignment failure). Input: the published derived
[paired-starts.csv](../experiments/paired-starts.csv) (19 opportunities, 5 recordings).

## One sentence

The W03 synchrony association is **fragile**. The largest joint lag is 235.8 ms.
At 240 ms and at 250 ms the split is **3/4 vs 0/15**. At 260 ms it is 3/5 vs 0/14,
and at 300 ms 3/8 vs 0/11. Raising the cutoff keeps all three joint events on the
near side and dilutes the near fraction. The exact 3/4 vs 0/15 split is not unique
to 250 ms. The association still rests on two dates and three events, and the
histories overlap.

## Why this matters

[W03](paired-starts.md) is a foundational launch observation: two voices sometimes
began a new rhythm before the earlier voice's second click reached the recorder. The
page already cautions that the histories overlap, the observations helped shape the
rule, and widening to 300 ms gives 3/8. This page quantifies that fragility rather
than overturning W03.

## What was done

Replay the published association from the 19 coded opportunities (unchanged rule:
close = lag ≤ cutoff; joint = both_split; cyclic rotation of both_split within
recording). Report the boundary-sensitivity curve, leave-one-recording-out and
leave-one-date-out, overlapping-history counts, the exact rotation tail, and the
margin-sign pattern. Local acoustic tracks; roles retrospective and may pool callers;
**no identity, hearing or recipient claim**. Reused launch data → exploratory
reanalysis, not replication.

## Results

### Launch reproduction (guard)

250 ms: **3/4** close joint vs **0/15** farther; rotation mean **0.976**, **4/252**
rotations as high. 300 ms: **3/8**. All reproduce the launch exactly.

### Boundary sensitivity

| Cutoff (ms) | Close joint/near | Farther joint/far |
| ---: | ---: | ---: |
| 150 | 1/1 | 2/18 |
| 200 | 2/3 | 1/16 |
| 240 | 3/4 | 0/15 |
| **250** | **3/4** | **0/15** |
| 260 | 3/5 | 0/14 |
| 300 | 3/8 | 0/11 |
| 350 | 3/10 | 0/9 |
| 400 | 3/10 | 0/9 |
| 500 | 3/13 | 0/6 |

The largest joint lag is 235.8 ms, so every cutoff from 240 ms upward keeps all
three joint events on the near side. The exact 3/4 vs 0/15 split holds at 240 ms
and 250 ms. At 200 ms that 235.8 ms joint is "farther" (2/3 vs 1/16). At 260 ms
and 300 ms, extra non-joint close pairs enter (3/5 and 3/8) while the three joint
events stay near. Inclusion of all joint events is therefore wider than the exact
split.

### Leave-one-out — rests on two dates, three events

Leave-one-recording-out (250 ms): dropping any joint-bearing recording gives 2/2 or
2/3 (sw085a002 → 2/2; sw085a003 → 2/3; sw140b → 2/3); dropping sw078a or sw090a
(no joints) leaves 3/4.

Leave-one-date-out (250 ms): dropping **2015-03-26 → 1/1** (only A6/b6 remains);
dropping 2018-05-20 → 2/3; dropping 2015-03-19 or 2015-03-31 → 3/4. **Fragile**:
a single date (2015-03-26, two of the three joints) carries the result.

### Overlapping histories

Pairs sharing a call within a recording: sw085a003 has **3** shared-call pair-pairs
among 7 pairs (the 1911–1915 chain), sw140b has **2** among 6. **5** shared-call
pair-pairs total → the outcomes are not independent, and the rotation null (which
shifts pair outcomes) does not preserve this call-level dependence.

### Margin sign

The three joint pairs all have **negative** margin (later start before the earlier
voice's second click): −48.7, −115.5, −77.0 ms. The close exception 1796/1797 has
**+28.9 ms** and is not a joint change. The association is exactly "negative-margin
close pairs are joint changes" — consistent with W03's claim but shaped by these few
events.

## Descriptive verdict: fragile exploratory association

Boundary-sensitive over [200, 300] **and** leave-one-date-out fragile (min 1 joint).
W03 stands as a timing bound in selected cases (its published claim). The exact
3/4 vs 0/15 split appears at 240 ms and 250 ms. Wider cutoffs still keep all three
joint events near, but dilute the near fraction. The association is dominated by
two dates and three events, and built on overlapping histories. This quantifies
the page's caveats; it does not establish a general synchrony rule, a mechanism,
or a recipient response.

## Strongest remaining rivals

The boundary was inspected in the discovery data (rule shaped by the observations);
roles are retrospective local assignments that may pool callers; the recorder's
arrival order cannot identify a leader; overlapping histories inflate the apparent
sample. Independent localization and blind marks on new encounters are required
([T02](../theories/current/shared-rhythm.md), #43).

## Reproduce

Standard library only; the input CSV is already in the repo. See
[experiments/README.md](../experiments/README.md#w03-robustness).

```sh
python3 -I experiments/w03_robustness.py --csv experiments/w03-robustness-by-cutoff.csv
python3 -I experiments/w03_robustness_check.py
```

The first prints `launch guard PASS`, the boundary curve, leave-one-out tables,
overlap counts (total 5), the margin-sign table and `DESCRIPTIVE verdict: fragile
exploratory association`. The second (separate rotation enumeration) prints `OK:
independent recount agrees on every decisive count.`
