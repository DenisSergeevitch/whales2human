# Do changes between clicks preserve a caller's identity?

[T02](../theories/current/shared-rhythm.md) · @ildarshidullin-png · 2026-12-20 · exploratory

[#182](https://github.com/DenisSergeevitch/whales2human/pull/182)
failed at naming callers across days. In [#202](https://github.com/DenisSergeevitch/whales2human/pull/202)
swapped links often looked closer across tags. A frequency response
that is additive in log power and constant for three clicks cancels
on differencing. Moving beam patterns, clipping and noise need not.
I predict a gain from signed changes over mean spectrum at the end
of one complete coda. This tests a prerequisite for following
partners. No listener or future movement is scored.

I know earlier scores, exclusions, label conflicts, the four
opposite-role pairs and all date groups. No change scores seen.
Use the same recordings, never claim fresh confirmation.

## Change one feature block

From clicks 1, 2 and 3 take log power in each native bin from
1 to below 10 kHz, centered over frequency separately per click.
For vectors a, b, c compare S = (a+b+c)/3 to D = concatenation
of b−a and c−b. Preserve sign, scale and order. Reverse the
three clicks **only on the query side**, keeping their mean,
timing, pulse values and training fixed, as a direction control.

## Primary test on named tag wearers

Use the [#182 inputs and exact-index check](https://github.com/ildarshidullin-png/whales2human/blob/535c797822e38564137589151205bcef474b95e0/experiments/acoustic_id.py).
[S19A](../SOURCES.md#s19a-retagged-deployment), [S58B](../SOURCES.md#s58b-spectral-labels)
and [clickspec.csv](https://osf.io/download/eqvt5/) from
[OSF](https://doi.org/10.17605/OSF.IO/A32KE) at those SHA-256s.
Exclude the ten previously reported count discrepancies in the
primary analysis. Require focal credit, IDN present other than
0/9999, matching nonempty focal name by coda number, 4–41 clicks,
positive gaps, duration within 1 ms, IPI1–3 in (0,65535) ms,
positive finite first-three spectra and exactly indices 1 through
n. Drop both focal views at equal length with all gaps within
2 ms across tags that day, even for an unnamed rival.

Hold out each entire [development date](README.md#which-recordings-count)
in turn. Freeze code before replay on all other S19A dates against
development only. Those dates are spent. Fit only on training
name-days with ≥5 eligible series. A name missing from that library
is an outsider, even if it has a rare training example.

- Keep P (median of IPI1–3) and T (logs of first two gaps, total
  duration and click count) from #182. Compare **PTD** with PTS,
  PT, D alone, S alone, reversed-query PTD and always unknown.
  Also require a nearest name for PTD and PTS unless tied to
  diagnose errors no looser acceptance cutoff can fix.
- Standardize each feature over enrolled training calls using
  population SD (replace zero by one). Learn each centroid as
  the equal mean of that animal's daily means. Average squared
  distances within each block then equally across blocks. Accept
  a unique nearest name only within the lower fifth percentile
  of training rows' distances to their closest *other* name,
  recalibrated per model and training split. Abstain with fewer
  than two names. Reversal uses the original PTD threshold.
- Average recall (correct / enrolled) and false naming (named /
  outsider) equally over contributing dates separately. Score =
  (recall + 1 − false naming)/2. Report counts and errors per date,
  delete each test date or true name in turn without refitting.
  At ≥10 cases per stratum across ≥2 dates each, reject practical
  identification if recall <50% or false naming >10%. Reject a
  consistent improvement if PTD fails to beat PTS on either panel.
  Candidate only with ≥.02 gain over PTS, beating PT, reversal
  and .5 on both panels, surviving single deletions, with multiple
  returners each and support from the tag comparison. Otherwise
  inconclusive unless a failure already applies.

## Separate check on simultaneous recordings

Reuse [S04](../SOURCES.md#s04-may-recordings), 20 May 2018,
[seven worksheets and seven FLACs](https://github.com/ildarshidullin-png/whales2human/blob/bbb583dee82c31d63c595692e702348369b85e8e/experiments/sensor-shape.sha256).
Rebuild the four disjoint opposite-assignment pairs and separately
the ten role-blind pairs (overlapping, one date) using the
[#202 timing rules](https://github.com/ildarshidullin-png/whales2human/blob/bbb583dee82c31d63c595692e702348369b85e8e/experiments/sensor-shape-plan.md).
Require all three initial indices on all four views free of competing
marks within 5 ms and at ≥3× background. Use the same 3.5 ms Hann
windows, 4 ms FFT and 36 bins. Repeat with 2 ms and separately
drop any pair with any near-clipped view (absolute sample ≥.999).

For S and D separately compare the average RMS distance of two
true links across tags R to exchanged links X, and to switching
events on one tag C. Reverse only tag b for the D control. Report
R < X wins, median R/X, R/C and deletion ranges, counting each
pair once. A mechanism candidate requires ≥3/4 true-link wins,
more than S and reversal, and a majority in the blind set. At
four pairs, ≤2 wins fails this check. Do not equate event matching
with identity. No training on the paired data or pooling with
Norwegian sonar.

Run `python3 -I experiments/spectral_change.py "$D" --details`,
then `--later` for historical replay and `--tags` for the
separate waveform comparison. Rebuild key results independently.
Keep original files outside the checkout.
