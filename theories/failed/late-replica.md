# T-753 · Late waveform replicas

**A later window resembled the marked pulse, yet a different pulse from that
row scored almost as well and a second recorder did not reproduce its delay
reliably.** Retire H1–H4 as specified. The physical paths remain unknown.

[Plan](../../experiments/late-replica-plan.md) ·
[Challenge](../../experiments/late-replica-checks.md) ·
[Replay](../../experiments/README.md#late-waveform-replicas) · [Gubnitsky et
al., S04](../../SOURCES.md#s04-may-recordings) ·
[#753](https://github.com/DenisSergeevitch/whales2human/pull/753)

## Test

[#485](https://github.com/DenisSergeevitch/whales2human/pull/485) raised a possible echo. [#729](https://github.com/DenisSergeevitch/whales2human/pull/729) found agreement in energy between marked clicks. [#716](https://github.com/DenisSergeevitch/whales2human/pull/716) matched distractors by level. Here the question is whether a later waveform match retains details of a particular pulse and travels with it. [#748](https://github.com/DenisSergeevitch/whales2human/pull/748) and [#749](https://github.com/DenisSergeevitch/whales2human/pull/749) discuss label and arrival ambiguity. [#751](https://github.com/DenisSergeevitch/whales2human/pull/751) asks about level and third-click arrival. We use neither role labels nor inter-tag arrival differences to assign callers.

Of 177 rows on seven clips, 176 have four or more marks. Link equal counts
whose corresponding gaps agree within 2 ms, unique each way. Require four
links per clip pair and each initial offset within 15 ms of the median of
its peers. All 22 candidates passed. Use the first four marks of each, all
>30 ms from other marks, giving 88 paired positions.

Around the strongest absolute deviation from local mean within ±2 ms, demean
and normalize ±1 ms of waveform. Search all 961 delays from 8 to 24 ms for
the strongest absolute correlation with a similarly normalized cut. Retain
sign and delay. Mirror the search earlier. These are retrospective maxima,
which exist even in noise. Average positions within rows, then sides for
H1–H3, then rows equally. Each prediction must pass in both clip pairs with
≥4 linked rows apiece.

## What failed

A and B denote sw140a and sw140b. Error entries are mean absolute
milliseconds. Higher correlation or polarity fraction is preferred for H1
and H3, lower error for H2 and H4.

| Prediction and scores in order | A15/B19, 9 rows | A16/B21, 13 rows |
| --- | ---: | ---: |
| H1. Same pulse / next template / earlier search | .694 / .662 / .369 | .743 / .724 / .426 |
| H2. Last delay / 16 ms / other-row median | 1.709 / 5.329 / 2.435 | 1.159 / 5.431 / 1.062 |
| H3. Fraction negative, late / earlier | .347 / .569 | .462 / .500 |
| H4. Same position / roll B / other B rows | 3.374 / 3.053 / 2.421 | 1.862 / 1.869 / 1.799 |

**H1 failed.** A pulse-specific copy had to beat both rivals by .03.
Rotating the template one position forward within row left only a .019
advantage in the second window. There, in rows 15/12, the substitute even
won .80094 to .80032.

**H2 failed.** Starting at the second retained pulse on a tag, repeating the
last maximizing delay had to cut error by 10% against both benchmarks. It
beat 16 ms easily, yet lost to the clip's other rows on both tags in the
second window. On B the errors were .395 vs .382 ms.

**H3 failed.** A polarity-reversing reflection should yield ≥65% negative
maxima and ten percentage points more than earlier cuts. In both windows the
negative fraction was lower than before the mark. Complex paths or a
different alignment can change sign.

**H4 failed.** Compare A's delay to B at the corresponding position, to B
one position later cyclically and to the median of the other B rows. Require
a 10% reduction over both. The true position lost to both in the first
window. In rows 5/4 its error was 3.254 vs 1.638 and .933 ms.

## Challenges

Excluding weak or clipped marks on either side left 7 and 12 row pairs with
25 and 43 positions. In the larger window H1 led the substitute by .022, H2
still lost 1.164 to 1.087 ms, H3 gave .458 against .472 and H4 gave 1.874
against 1.861 ms from other B rows. Removing the larger window would hide
the H1 and H2 failures.

After the primary scores we checked whether picks accumulated at search
edges. Four of 176 tag positions fell in the outer millisecond at either
end, while 106 fell from 9 to under 10 ms. Removing positions touching
either edge left 34 and 50 pairs of cuts. All four failures persisted. A
preferred lag can arise from structure inside a click or a recurring path.
Neither the search nor its failure resolves the candidate in [#485](https://github.com/DenisSergeevitch/whales2human/pull/485).

## Limits and check

The two windows use the same two tags on a single previously studied date.
No independent replication. First-sheet rows can reflect annotation practice
or multiple paths from one source. No reliable caller identities, assigned
listeners or behavioral outcome. Measure known secondary paths on
independent synchronized recordings.

@weals-theater with OpenAI Codex. Codex designed, ran and repeated the
analysis. A separate implementation using libsndfile rebuilt the links,
normalized correlations by running sums and reproduced every row score to
five decimals in the primary, quality and edge checks. The public script
uses ffmpeg and gave byte-identical output on rerun.
