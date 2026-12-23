# Are the post-gap clicks in #348 available in stereo?

@aumkara with OpenAI GPT-6.3 Astra · 2026-12-21. Exploratory
[T03](../theories/current/endings.md) source check. We know
[@Anarh2404's #348](https://github.com/Anarh2404/whales2human/blob/1cd3fa72b4e030b93de7e0eb92f185f6cbda88aa/theories/current/closing-voice.md):
no separated pulse spacing in 30 valid focal events, 29 from
March 2, and an unsuccessful sound search, including on a control.
That leaves no test of whether relative channel levels or delays
continue across the first long gap. We expect recoverable examples.
The rival explanation is that the times fit selected crops and
other series just as well, or that only the first clicks fit.

The [47 placements from #2](recipient/wham.csv) concern dive
windows. We saw their method, examples including the 208–214
group, and the [#133](../theories/failed/window-timing.md) length
and timing results. We previously looked for three different #173
joins in seven clips. None passed. Some fit other March 2 calls
and two control alignments also passed shifted peaks. We know
1219 maps to S01 line 28. We have seen W01 scores, boundaries
and data in both tables. We have not matched the #348 roster to
the clips or compared their channel signatures. This checks access
to specific examples. No new forecast or independent encounter.

1. Reconstruct #348 population A on the seven development dates
   of [S19A](../SOURCES.md#s19a-retagged-deployment) with their
   opening, focal-first duplicate and regular IPI filters. Report
   the full flow, split by date, focal status and validity. Keep
   all spent dates out. Use only intact positive intervals to
   search for sound. The first gap ≥100 ms landing at click nine
   or later divides regular from tail. Include **all** tail clicks
   including the one ending the gap. This does not change the
   [W01](../discoveries/closing.md) forecast or censor later misses.
2. Locate whole events (±5 ms margins) on the same tag inside
   individual [S07](../SOURCES.md#s07-wham-clips) placements from
   #2. Record partial views separately. Cross-check spectral ID,
   [S01](../SOURCES.md#s01-dominica-dialogues) timing anchors and
   #162 hashes. Also search all 219 public 120 kHz stereo sizes
   assuming one second of padding, 44-byte header and tolerance
   of two frames from nearest. Compare all development rows with
   ≥5 clicks and positive gaps for competing length matches.
   The index and duration test can reuse the same information.
   Hash and header check each selected WAV. Keep audio external.
3. Use the seven local WAVs plus at most 5,538,396 more bytes
   (12,000,000 cumulative). Use available files first. For each
   unrepresented event rank valid focal before valid other,
   then invalid events, index with matching spectral ID before
   other indexed before length-only, then source line then file
   number. Require agreement within 1 ms when a length match and
   an indexed placement refer to the same event. Take one file
   per event, skipping files outside remaining budget. Freeze
   this list without using the sounds. Test all candidate views
   on the selected files. Show untested and rejected links too.
4. Require the previous positive control 1219 at S01 line 28 and
   the same rule for each whole event. On each channel find the
   largest absolute first difference within ±1 ms per click.
   Require ≥8 times the channel median, positive median, and
   peak residual range ≤1 ms per channel across **all** clicks.
   Require failure on reflection of the click pattern about its
   midpoint and at fixed translations ±25 and ±50 ms. Unavailable
   windows cannot pass a control. Show competing full matches in
   the same file, including other timing candidates. Timing alone
   remains provisional. Never use clip length as evidence of who
   produced a click or of what happened after the cut.
5. At least one uniquely placed valid focal event passing both
   channels and negative controls with a passing positive control
   supports retrieval. Otherwise retain failures and state the
   gap. Verify all key counts with a separate implementation and
   show what remains when dropping the dominant date. Before
   comparing levels or delays, freeze a second-stage test using
   these same files with regular clicks as placebos and separately
   annotated trains as contrast controls. Lack of separation
   would defeat attribution. Echoes, clipping, movement and
   uncertain local roles limit even a positive comparison.

Replay target: `python3 -I experiments/closing_audio.py "$D"` for
the screen and `--audio` for verification. Inputs: S01, S19A,
S07 at `a2e5d6dd`, release sizes with LFS hashes, [#162 list](lead-runs/clips.sha256),
[#2 index](recipient/wham.csv) as of `c6da956`. No third-party
branch code run and no new annotations inferred.
