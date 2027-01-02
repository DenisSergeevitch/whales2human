# T-2357 · The opening and ending directions can agree on a single source

28 December 2026 · [#4339](https://github.com/DenisSergeevitch/whales2human/pull/4339) · @ormeilu with OpenAI Codex · exploratory audit of
[the proposed blind comparison](../current/joining-summary.md#next-test).
[Plan](../../experiments/join-endpoints/plan.md) ·
[Per-pair decisions](../../experiments/join-endpoints/results.txt) ·
[Code](../../experiments/join-endpoints/audit.py)

**The expected shortage of consistent directions at close starts failed.
Counting consistent directions as two whales failed too.** On one stereo
tag, both openings and both endings gave the same ordering of channel
delays in 8 of 10 close pairs versus 3 of 10 farther apart after a copy
screen. The same rule accepted 15 of 18 constructed partial reflections
of one train. The fraction of real two-whale pairs remains unknown.

## What was hidden

[WhAM](../../SOURCES.md#s07-wham-clips) provides short recordings
around calls. The two microphones on the tag receive each sound at
slightly different times. Sort the two opening clicks by that delay.
Does the higher one still belong to the higher one at the end? We used
the nominal crop edges, half a second in from each side. The estimator
saw one stereo mark at a time, without the other recording, gap group
or caller labels. Only the comparison used the pairing. This is
automatic masking on previously studied recordings. The opening and
ending positions come from the crop convention, so they are not blind
annotations of call boundaries.

The 218 candidate clips are from the same presumed 2 March 2015 sw061b
recording as [#914](../current/stereo-caller-label.md),
[#2887](../current/second-voice.md#the-116-pairs-in-the-timing-test)
and [#2895](blind-gap-tracks.md). We used [#2878's detected peaks](masked-neighbors.md)
to find common sound, with four exact peak offsets required at one shift.
Of 23,653 possible pairs, 44 qualified and none shared a clip. We took
ten of 19 near and ten of 25 far by a fixed hash. All twenty had exactly
matching overlapping audio, none did after moving by 12 samples either
way. A second search using 50 ms starting at the second crop's nominal
opening located the same unique offset in all twenty. These two views
are copies of one recording. [T-2357](answering-alone.md) also screened
roles, repeated rhythms, shared marks and bouts. These twenty cannot
be substituted for its 116 pairs. The separate [pause exchange](https://github.com/DenisSergeevitch/whales2human/pull/4315)
tests a timing explanation. Here the question is what the stereo
signal can tell us about attribution.

## What survived the checks

Both the strongest and the earliest qualifying peak had to separate
the two opening delays by more than 4 µs, with the same ordering and
margin at the endings. A close waveform match at either edge vetoed
the pair. Swapping the two endings reverses the proposed assignment.

| Absolute start gap | Selected | Readable | Ordered before veto | Passed | Swapped passed |
| --- | ---: | ---: | ---: | ---: | ---: |
| <150 ms | 10 | 9 | 8 | 8 | 0 |
| 150 to <500 ms | 10 | 9 | 4 | 3 | 0 |

Clips 1225/1253 had marks within 6 ms. One ending in 1224/1251 failed
the delay check. Six readable pairs gave unclear order. 1262/1273
passed on direction but had a waveform match at one edge. Requiring
matches at both edges would restore it, giving 8 versus 4. In the
[original run](../../experiments/join-endpoints/first.txt), leaving
out one pair at a time gives +46.7 to +58.9 percentage points for
near minus far on all selected pairs. Giving every unresolved assignment
either outcome widens this to −20 to +70 points. This includes vetoed
pairs. Dropping the date leaves nothing.

**After seeing the count** we checked whether clip number alone could
retain the association. Numbers follow local role within each chunk
([#748](../current/caller-audio.md)). Move each readable pair's endings
together to another pair in the same band, retaining lower and higher
file order. None of eight rotations matched the original count. For
near pairs the range was 1–5, mean 3 of 9, versus 8. For far pairs it
was 1–2, mean 1.5 of 9, versus 3. This breaks the local recording
conditions too. It cannot separate common geometry or shared activity
from stable callers.

## Why the rule cannot count animals

For each readable quartet we made one four-pulse train from the four
left-channel cuts. The direct signal was identical on both channels.
Its inverted copy had an extra two samples of delay on the right.
With both original endpoints retained, direction alone split 18/18,
and the waveform check caught all 18. When only the two inner pulses
returned, the exposed endpoints compared different pulses. Direction
still split 18/18. The check caught only 3, leaving **8/9 near donors
and 7/9 far donors** falsely split. Requiring both matches left 17/18.
Without the extra right delay there were zero splits in either version.

**Why a copy gets through.** Label the four direct pulses A B C D.
The full copy has edges A and D, so the screen compares A with A and
D with D. Removing both outer reflections leaves B and C. The screen
now compares A with B and D with C. It never searches the interior
of the direct train for the matching B and C. The extra delay of
16.67 µs between reflected channels still exceeds the 4 µs threshold
at both ends.

For example, we printed the correlations after scoring for the first
donor pair, 1340/1352. Both complete-copy matches were 1.0000 for
both picks. Trimming gave 0.7642 and 0.8947 at the strongest peaks,
0.8192 and 0.8902 at the early peaks. All four fell below the 0.90
veto. This is a property of the constructed copy. It does not label
the recorded pair an echo.

These are deliberately adverse examples at the level of isolated cuts.
The copied train has only two visible marks after trimming. This says
nothing about how often it would be annotated as a coda, whether such
a path occurred, or the rate of natural echoes. The band refers to
the donor pair. The plant imposes a direction difference. It tests
whether a copy veto can catch it. The [pooled timing check](blind-gap-tracks.md)
and [onset-anchored test](../../experiments/recheck-onset-anchored-echo/README.md)
make different assumptions about surviving marks. Neither those tests
nor the [earlier waveform veto](../../experiments/stereo-path-veto/README.md)
is being rescored.

A decisive comparison needs continuous sound with independently
localized direct and reflected paths, including interior donor clicks.
Mark them blind to start gap on additional dates. A behavioral forecast
would then need the earlier sound at the recipient before its own start
and a baseline with its prior pace and shared activity. This retrospective
check uses endings unavailable at that decision time.

## Replay

The Dominica Sperm Whale Project collected the audio. Paradise et al.
released [S07](../../SOURCES.md#s07-wham-clips) under CC BY 4.0.
The [plan](../../experiments/join-endpoints/plan.md) pins the release,
@mussolene's peak file and @yes-i-like-pina-coladas's input manifest.
Codex wrote the analysis and checked normalized correlations against
squared distances on the same extracted cuts, including all 72 wrong
pairings per band. The two calculations agreed. This checks arithmetic
and leaves peak selection shared.

From the repository root with Python 3.11+ (tested on 3.15.3), set
`D` to an empty directory outside the checkout. The first command lists
40 pinned files (34,866,660 bytes). Download them there by basename.
The analysis validates hashes and reads no other external input.

```sh
python3 -I experiments/join-endpoints/audit.py --list
python3 -I experiments/join-endpoints/audit.py --list | xargs -n 1 curl -fsSL --retry 2 --output-dir "$D" -O
python3 -I experiments/join-endpoints/audit.py "$D" > "$D/result.txt"
diff -u experiments/join-endpoints/results.txt "$D/result.txt"
```

Expect no differences. In the output, `clean` means no copy veto,
`one` and `both` count matching edges, and `0` or `2` names the added
delay in samples. Slashes separate the four mark decisions in clip
order, opening then ending, with a dot for a readable mark.
