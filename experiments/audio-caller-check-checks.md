# Audio caller check: checks

[Plan](audio-caller-check-plan.md), frozen at d8b6abd5. Scorer: [`audio_caller_check.py`](audio_caller_check.py). `D` is the data directory described in the scorer's docstring.

## Self-tests

`python3 -I experiments/audio_caller_check.py "$D" --test` passes in about 28 s on an Apple M4 Pro. It runs T-738's own `--test` (T-465's self-tests included), which takes most of that time. It then runs these:

- T-1056's estimator recovers a known IPI at 60 kHz, and fewer than 4 clicks is not reliable.
- On synthetic rows, the caller check matches T-738's `far_ends`. The signature leaves out the coda's own clip and needs at least 10 wearer codas. A difference of exactly 0.10 ms counts as near. Rows with no IPI and incomplete rows are never near.
- On a synthetic tag, the cue model with nothing removed reproduces T-465's design, and removing every other coda leaves no cue. Rotated far ends rank the observed coefficient lowest.
- The reading rule is tested, and so is parsing of `report()` output.

## Gate, printed before scoring

Printed and committed before any O, E_own or hazard ratio with audio IPIs was computed. Command: `python3 -I experiments/audio_caller_check.py "$D" --gate`. Runtime 4.2 s on an Apple M4 Pro. Output, verbatim:

```
intervals 244, events 234 (T-738's cohort)
sample rows 515: reliable audio IPI on 426 (170 of 241 other rows)
== Gate: counts before scoring (band 0.10 ms; signature from the tag's other sample clips, >= 10 codas)
  sw140a: complete other codas 49, with a reliable audio IPI 42; IPI-near by audio 37, by worksheet 31, by both 28; wearer rows 39, with a reliable audio IPI 37, of them with a signature 37, more than 0.10 ms from it 2
    sw140a_Coda_2: audio signature 3.2476 ms from 25 codas; worksheet signature 3.2700 ms from 27 codas
    sw140a_Coda_3: audio signature 3.2449 ms from 32 codas; worksheet signature 3.2700 ms from 34 codas
    sw140a_Coda_15: audio signature 3.2417 ms from 30 codas; worksheet signature 3.2700 ms from 30 codas
    sw140a_Coda_16: audio signature 3.2394 ms from 24 codas; worksheet signature 3.2850 ms from 26 codas
  sw140b: complete other codas 137, with a reliable audio IPI 90; IPI-near by audio 61, by worksheet 40, by both 35; wearer rows 118, with a reliable audio IPI 110, of them with a signature 110, more than 0.10 ms from it 3
    sw140b_Coda_11: audio signature 3.3513 ms from 92 codas; worksheet signature 3.3500 ms from 100 codas
    sw140b_Coda_12: audio signature 3.3588 ms from 92 codas; worksheet signature 3.3500 ms from 100 codas
    sw140b_Coda_13: audio signature 3.3488 ms from 99 codas; worksheet signature 3.3500 ms from 107 codas
    sw140b_Coda_14: audio signature 3.3486 ms from 100 codas; worksheet signature 3.3400 ms from 108 codas
    sw140b_Coda_25: audio signature 3.3429 ms from 82 codas; worksheet signature 3.3400 ms from 83 codas
    sw140b_Coda_27: audio signature 3.3489 ms from 85 codas; worksheet signature 3.3300 ms from 92 codas
  sw143a: complete other codas 55, with a reliable audio IPI 38; IPI-near by audio 27, by worksheet 28, by both 19; wearer rows 117, with a reliable audio IPI 109, of them with a signature 109, more than 0.10 ms from it 7
    sw143a_Coda_1: audio signature 3.1223 ms from 102 codas; worksheet signature 3.1600 ms from 109 codas
    sw143a_Coda_2: audio signature 3.1224 ms from 93 codas; worksheet signature 3.1600 ms from 101 codas
    sw143a_Coda_3: audio signature 3.1224 ms from 91 codas; worksheet signature 3.1600 ms from 98 codas
    sw143a_Coda_4: audio signature 3.1243 ms from 105 codas; worksheet signature 3.1600 ms from 113 codas
    sw143a_Coda_5: audio signature 3.1253 ms from 99 codas; worksheet signature 3.1600 ms from 107 codas
    sw143a_Coda_6: audio signature 3.1220 ms from 100 codas; worksheet signature 3.1600 ms from 108 codas
    sw143a_Coda_7: audio signature 3.1252 ms from 86 codas; worksheet signature 3.1600 ms from 91 codas
    sw143a_Coda_8: audio signature 3.1247 ms from 92 codas; worksheet signature 3.1600 ms from 97 codas
    sw143a_Coda_9: audio signature 3.1223 ms from 104 codas; worksheet signature 3.1600 ms from 112 codas
  all: complete other codas 241, with a reliable audio IPI 170; IPI-near by audio 125, by worksheet 99, by both 82; wearer rows 274, with a reliable audio IPI 256, of them with a signature 256, more than 0.10 ms from it 12
```

The gate also asserts three things:

- T-738's cohort has 244 intervals and 234 events.
- The worksheet-IPI caller check marks 99 of 241 complete other codas as IPI-near.
- This scorer's worksheet far ends equal T-738's `far_ends` exactly.

## Ambiguities resolved before scoring

The plan is frozen, so these are recorded here rather than in the plan.

1. **Overlapping readings.** An HR in [0.90, 1) meets "erased" and also "survives" or "weakened". "Erased" takes precedence, so survival is never claimed for an HR this close to 1.
2. **Reading input.** The reading uses HR and the clip-jackknife upper bound as T-738's `report()` prints them, to 6 decimals.
3. **Wearer signature rows.** These are all wearer rows of the tag's sample clips with a reliable audio IPI. Incomplete and duplicate-flagged rows count too, as `far_ends` uses every wearer row with a worksheet IPI. The coda's own clip is left out.
4. **Reliable rule.** The rule is T-1056's `coda()` flag, unchanged: an IPI exists, the worksheet row has at least 4 clicks, and click agreement is at least 0.6. Rows without a reliable IPI have no audio IPI. They are never near, and they never contribute to a signature.
5. **Wearer rows more than 0.10 ms from their signature.** Only wearer rows with a reliable audio IPI and a signature are counted, against the leave-own-clip-out signature, the same one used for the other codas.
6. **"By both".** This is the intersection of the audio and worksheet IPI-near sets. Each set uses its own signature.
7. **Bands.** The 0.05, 0.10 and 0.15 ms bands are exact rationals, compared with the float audio difference. A difference equal to the band counts as near.
8. **Unreliable removed.** The IPI-near set plus every complete other coda without a reliable audio IPI.
9. **Rotation p_lower.** This uses T-465's `rotation_shifts` (seed 20261221, 499 rotations), in the order T-738 used. Only the rotated ends of complete other codas outside the IPI-near set form the cue. The IPI-near set stays as observed, and so do the base covariates (other activity and own activity), as in the primary. p_lower = (1 + rotations with β ≤ β_obs) / 500. Before fitting, the scorer asserts that the unrotated design equals the primary design.
10. **T-738 check.** The worksheet variant must print O 20 and match E_own 27.50, HR 0.644 and the bounds 0.510–0.814 at the recorded precision. Otherwise the scored run stops.

## Independent recount: gate output, printed before scoring

[audio_caller_check_check.py](audio_caller_check_check.py) was written by a separate agent from the plan, T-738's plan and T-738's page, without reading the scorer. Its counts match the scorer's gate.

```text
python3 -I experiments/audio_caller_check_check.py "$DATA_DIR" --gate
candidate wearer rows: focal unknown 0, unknown end 0, duplicate flag 17, own overlap 1, origin blocked 0, no follow-up 12, retained 244; sum 274
intervals 244, events 234, censored 10
-- per tag: complete other codas; reliable audio IPI (other complete, wearer all); IPI-near by audio / worksheet / both (0.10 ms); audio near at 0.05 / 0.15; unreliable others; wearer rows > 0.10 ms from their own audio signature (of reliable wearer rows with a signature)
   sw140a audio signatures by clip: 2 3.2476, 3 3.2449, 15 3.2417, 16 3.2394
   sw140a: others 49; reliable 42 other, 37 of 39 wearer; near audio 37, worksheet 31, both 28; audio 0.05 11, 0.15 42; unreliable others 7; wearer strays 2 of 37
   sw140b audio signatures by clip: 11 3.3513, 12 3.3588, 13 3.3488, 14 3.3486, 25 3.3429, 27 3.3489
   sw140b: others 137; reliable 90 other, 110 of 118 wearer; near audio 61, worksheet 40, both 35; audio 0.05 48, 0.15 65; unreliable others 47; wearer strays 3 of 110
   sw143a audio signatures by clip: 1 3.1223, 2 3.1224, 3 3.1224, 4 3.1243, 5 3.1253, 6 3.1220, 7 3.1252, 8 3.1247, 9 3.1223
   sw143a: others 55; reliable 38 other, 109 of 117 wearer; near audio 27, worksheet 28, both 19; audio 0.05 20, 0.15 27; unreliable others 17; wearer strays 7 of 109
   all: others 241; reliable 170 other, 256 of 274 wearer; near audio 125, worksheet 99, both 82; audio 0.05 79, 0.15 134; unreliable others 71; wearer strays 12 of 256
```

## Scored run (verbatim), run once after the gate push

Run at 21:48 UTC on 21 December 2026, after the gate and the recount were pushed at 21:47:54 ([52023313](https://github.com/lemonleks/whales2human/commit/52023313)).

```text
python3 -I experiments/audio_caller_check.py "$DATA_DIR"
intervals 244, events 234 (T-738's cohort)
sample rows 515: reliable audio IPI on 426 (170 of 241 other rows)
== Gate: counts before scoring (band 0.10 ms; signature from the tag's other sample clips, >= 10 codas)
  sw140a: complete other codas 49, with a reliable audio IPI 42; IPI-near by audio 37, by worksheet 31, by both 28; wearer rows 39, with a reliable audio IPI 37, of them with a signature 37, more than 0.10 ms from it 2
    sw140a_Coda_2: audio signature 3.2476 ms from 25 codas; worksheet signature 3.2700 ms from 27 codas
    sw140a_Coda_3: audio signature 3.2449 ms from 32 codas; worksheet signature 3.2700 ms from 34 codas
    sw140a_Coda_15: audio signature 3.2417 ms from 30 codas; worksheet signature 3.2700 ms from 30 codas
    sw140a_Coda_16: audio signature 3.2394 ms from 24 codas; worksheet signature 3.2850 ms from 26 codas
  sw140b: complete other codas 137, with a reliable audio IPI 90; IPI-near by audio 61, by worksheet 40, by both 35; wearer rows 118, with a reliable audio IPI 110, of them with a signature 110, more than 0.10 ms from it 3
    sw140b_Coda_11: audio signature 3.3513 ms from 92 codas; worksheet signature 3.3500 ms from 100 codas
    sw140b_Coda_12: audio signature 3.3588 ms from 92 codas; worksheet signature 3.3500 ms from 100 codas
    sw140b_Coda_13: audio signature 3.3488 ms from 99 codas; worksheet signature 3.3500 ms from 107 codas
    sw140b_Coda_14: audio signature 3.3486 ms from 100 codas; worksheet signature 3.3400 ms from 108 codas
    sw140b_Coda_25: audio signature 3.3429 ms from 82 codas; worksheet signature 3.3400 ms from 83 codas
    sw140b_Coda_27: audio signature 3.3489 ms from 85 codas; worksheet signature 3.3300 ms from 92 codas
  sw143a: complete other codas 55, with a reliable audio IPI 38; IPI-near by audio 27, by worksheet 28, by both 19; wearer rows 117, with a reliable audio IPI 109, of them with a signature 109, more than 0.10 ms from it 7
    sw143a_Coda_1: audio signature 3.1223 ms from 102 codas; worksheet signature 3.1600 ms from 109 codas
    sw143a_Coda_2: audio signature 3.1224 ms from 93 codas; worksheet signature 3.1600 ms from 101 codas
    sw143a_Coda_3: audio signature 3.1224 ms from 91 codas; worksheet signature 3.1600 ms from 98 codas
    sw143a_Coda_4: audio signature 3.1243 ms from 105 codas; worksheet signature 3.1600 ms from 113 codas
    sw143a_Coda_5: audio signature 3.1253 ms from 99 codas; worksheet signature 3.1600 ms from 107 codas
    sw143a_Coda_6: audio signature 3.1220 ms from 100 codas; worksheet signature 3.1600 ms from 108 codas
    sw143a_Coda_7: audio signature 3.1252 ms from 86 codas; worksheet signature 3.1600 ms from 91 codas
    sw143a_Coda_8: audio signature 3.1247 ms from 92 codas; worksheet signature 3.1600 ms from 97 codas
    sw143a_Coda_9: audio signature 3.1223 ms from 104 codas; worksheet signature 3.1600 ms from 112 codas
  all: complete other codas 241, with a reliable audio IPI 170; IPI-near by audio 125, by worksheet 99, by both 82; wearer rows 274, with a reliable audio IPI 256, of them with a signature 256, more than 0.10 ms from it 12
== Primary: audio IPI-near other codas removed from the cue (T-738's variant, clip jackknife)
  IPI-near other codas removed from the cue, audio IPI: O 23, E_own 22.479974, HR 0.936875 (clip jackknife 0.635473 to 1.381229)
READING: erased
== Beside it: T-738's worksheet-IPI caller check, same cohort
  IPI-near other codas removed from the cue, worksheet IPI: O 20, E_own 27.502119, HR 0.644397 (clip jackknife 0.510207 to 0.813880)
  reproduces T-738's recorded O 20, E_own 27.50, HR 0.644 (0.510-0.814): yes; same reading rule: survives
-- reported, never in the reading
  audio band 0.05 ms: O 25, E_own 29.843115, HR 0.734011 (clip jackknife 0.505550 to 1.065714)
  audio band 0.15 ms: O 23, E_own 21.626238, HR 0.975787 (clip jackknife 0.640586 to 1.486390)
  removed with the unreliable: 196 complete other codas
  audio IPI-near and unreliable other codas removed: O 8, E_own 9.570811, HR 0.810361 (clip jackknife 0.491599 to 1.335815)
  primary rotations 499: beta cue -0.065206, median rotated beta 0.144044, p_lower 0.1680
```

## Independent recount: scored run (verbatim)

```text
python3 -I experiments/audio_caller_check_check.py "$DATA_DIR"
candidate wearer rows: focal unknown 0, unknown end 0, duplicate flag 17, own overlap 1, origin blocked 0, no follow-up 12, retained 244; sum 274
intervals 244, events 234, censored 10
-- per tag: complete other codas; reliable audio IPI (other complete, wearer all); IPI-near by audio / worksheet / both (0.10 ms); audio near at 0.05 / 0.15; unreliable others; wearer rows > 0.10 ms from their own audio signature (of reliable wearer rows with a signature)
   sw140a audio signatures by clip: 2 3.2476, 3 3.2449, 15 3.2417, 16 3.2394
   sw140a: others 49; reliable 42 other, 37 of 39 wearer; near audio 37, worksheet 31, both 28; audio 0.05 11, 0.15 42; unreliable others 7; wearer strays 2 of 37
   sw140b audio signatures by clip: 11 3.3513, 12 3.3588, 13 3.3488, 14 3.3486, 25 3.3429, 27 3.3489
   sw140b: others 137; reliable 90 other, 110 of 118 wearer; near audio 61, worksheet 40, both 35; audio 0.05 48, 0.15 65; unreliable others 47; wearer strays 3 of 110
   sw143a audio signatures by clip: 1 3.1223, 2 3.1224, 3 3.1224, 4 3.1243, 5 3.1253, 6 3.1220, 7 3.1252, 8 3.1247, 9 3.1223
   sw143a: others 55; reliable 38 other, 109 of 117 wearer; near audio 27, worksheet 28, both 19; audio 0.05 20, 0.15 27; unreliable others 17; wearer strays 7 of 109
   all: others 241; reliable 170 other, 256 of 274 wearer; near audio 125, worksheet 99, both 82; audio 0.05 79, 0.15 134; unreliable others 71; wearer strays 12 of 256
== Primary: audio IPI-near other codas (0.10 ms) removed from the cue
  audio 0.10: O 23, E_own 22.479974, HR 0.936875 (clip jackknife 0.635473 to 1.381229); reading erased
READING: erased
== T-738's worksheet-IPI caller check, same cohort and rule (comparison)
  worksheet 0.10: O 20, E_own 27.502119, HR 0.644397 (clip jackknife 0.510207 to 0.813880); reading survives
-- reported, never in the reading
  audio 0.05: O 25, E_own 29.843115, HR 0.734011 (clip jackknife 0.505550 to 1.065714); reading weakened
  audio 0.15: O 23, E_own 21.626238, HR 0.975787 (clip jackknife 0.640586 to 1.486390); reading erased
  audio 0.10 + unreliable: O 8, E_own 9.570811, HR 0.810361 (clip jackknife 0.491599 to 1.335815); reading weakened
  primary rotations 499 (far ends rotated, other and own activity as observed): median rotated beta 0.144044, p_lower 0.1680
```

## Post hoc checks after an internal review, 21 December 2026

Added after an internal review before merging; the reviewer's figures came first. Not in the plan, and the frozen reading stays "erased". [`audio_caller_check_posthoc.py`](audio_caller_check_posthoc.py) imports the scorer unchanged. Run once at 22:00 UTC; runtime 2 min 3 s on an Apple M4 Pro. Output, verbatim:

```text
python3 -I experiments/audio_caller_check_posthoc.py "$DATA_DIR"
intervals 244, events 234 (T-738's cohort)
== Share of measurable other codas the 0.10 ms audio band removes
  sw140a: 37 of 42 (88%)
  sw140b: 61 of 90 (68%)
  sw143a: 27 of 38 (71%)
  all: 125 of 170 (74%)
== (a) Matched random removal, T-465's convention (100 draws, seed 465)
  audio near set, pool all complete other codas: removed 125 (sw140a 37, sw140b 61, sw143a 27); median HR 0.761, range 0.415-1.199; draws reading erased (HR >= 0.90) 15; 12 of 100 >= 0.936875 (P = 0.129); 88 of 100 <= 0.936875 (P = 0.881)
  audio near set, pool other codas with a reliable audio IPI: removed 125 (sw140a 37, sw140b 61, sw143a 27); median HR 0.880, range 0.705-1.241; draws reading erased (HR >= 0.90) 41; 31 of 100 >= 0.936875 (P = 0.317); 69 of 100 <= 0.936875 (P = 0.693)
  worksheet near set, pool all complete other codas: removed 99 (sw140a 31, sw140b 40, sw143a 28); median HR 0.734, range 0.508-1.030; draws reading erased (HR >= 0.90) 9; 82 of 100 >= 0.644397 (P = 0.822); 18 of 100 <= 0.644397 (P = 0.188)
== (b) Band sweep, audio IPI, near codas removed from the cue
  band 0.05 ms: removed 79 (sw140a 11, sw140b 48, sw143a 20)
  band 0.05 ms: O 25, E_own 29.843115, HR 0.734011 (clip jackknife 0.505550 to 1.065714)
    frozen rule would give: weakened
  band 0.07 ms: removed 100 (sw140a 21, sw140b 53, sw143a 26)
  band 0.07 ms: O 24, E_own 24.489134, HR 0.887815 (clip jackknife 0.578705 to 1.362035)
    frozen rule would give: weakened
  band 0.08 ms: removed 108 (sw140a 27, sw140b 54, sw143a 27)
  band 0.08 ms: O 23, E_own 23.759681, HR 0.872676 (clip jackknife 0.593549 to 1.283067)
    frozen rule would give: weakened
  band 0.09 ms: removed 117 (sw140a 33, sw140b 57, sw143a 27)
  band 0.09 ms: O 23, E_own 22.896124, HR 0.913594 (clip jackknife 0.611548 to 1.364823)
    frozen rule would give: erased
  band 0.10 ms: removed 125 (sw140a 37, sw140b 61, sw143a 27)
  band 0.10 ms: O 23, E_own 22.479974, HR 0.936875 (clip jackknife 0.635473 to 1.381229)
    frozen rule would give: erased
  band 0.12 ms: removed 133 (sw140a 41, sw140b 65, sw143a 27)
  band 0.12 ms: O 23, E_own 21.626238, HR 0.975787 (clip jackknife 0.640586 to 1.486390)
    frozen rule would give: erased
  band 0.15 ms: removed 134 (sw140a 42, sw140b 65, sw143a 27)
  band 0.15 ms: O 23, E_own 21.626238, HR 0.975787 (clip jackknife 0.640586 to 1.486390)
    frozen rule would give: erased
  band 0.20 ms: removed 138 (sw140a 42, sw140b 69, sw143a 27)
  band 0.20 ms: O 23, E_own 20.734938, HR 1.016646 (clip jackknife 0.629625 to 1.641565)
    frozen rule would give: erased
== (c) Near codas handled as the wearer's in the covariates too
  audio near codas removed from the cue and from other activity: O 23, E_own 22.479974, HR 0.846233 (clip jackknife 0.590711 to 1.212286)
    frozen rule would give: weakened
  audio near codas moved into own activity: O 23, E_own 22.479974, HR 0.843004 (clip jackknife 0.591744 to 1.200949)
    frozen rule would give: weakened
  worksheet near codas removed from the cue and from other activity: O 20, E_own 27.502119, HR 0.591930 (clip jackknife 0.463284 to 0.756298)
    frozen rule would give: survives
  worksheet near codas moved into own activity: O 20, E_own 27.502119, HR 0.587778 (clip jackknife 0.467168 to 0.739526)
    frozen rule would give: survives
== (d) Signature specificity, audio IPI, 0.10 ms
  tag signature (median of its clip signatures): sw140a 3.2433 ms, sw140b 3.3489 ms, sw143a 3.1224 ms
  sw140a with sw140a's, sw140b with sw140b's, sw143a with sw143a's: removed 127 (sw140a 38, sw140b 62, sw143a 27)
  signatures as tagged: O 23, E_own 22.417683, HR 0.939894 (clip jackknife 0.636802 to 1.387243)
    frozen rule would give: erased
  sw140a with sw140a's, sw140b with sw143a's, sw143a with sw140b's: removed 42 (sw140a 38, sw140b 4, sw143a 0)
  signatures swapped: O 31, E_own 35.743507, HR 0.763284 (clip jackknife 0.448867 to 1.297940)
    frozen rule would give: weakened
  sw140a with sw140b's, sw140b with sw140a's, sw143a with sw143a's: removed 67 (sw140a 12, sw140b 28, sw143a 27)
  signatures swapped: O 27, E_own 29.661735, HR 0.824764 (clip jackknife 0.520662 to 1.306483)
    frozen rule would give: weakened
  sw140a with sw140b's, sw140b with sw143a's, sw143a with sw140a's: removed 33 (sw140a 12, sw140b 4, sw143a 17)
  signatures swapped: O 29, E_own 35.553182, HR 0.710344 (clip jackknife 0.414969 to 1.215969)
    frozen rule would give: weakened
  sw140a with sw143a's, sw140b with sw140a's, sw143a with sw140b's: removed 58 (sw140a 30, sw140b 28, sw143a 0)
  signatures swapped: O 30, E_own 32.724333, HR 0.827443 (clip jackknife 0.554039 to 1.235764)
    frozen rule would give: weakened
  sw140a with sw143a's, sw140b with sw140b's, sw143a with sw140a's: removed 109 (sw140a 30, sw140b 62, sw143a 17)
  signatures swapped: O 24, E_own 25.289957, HR 0.854620 (clip jackknife 0.583712 to 1.251259)
    frozen rule would give: weakened
  clip signature -0.05 ms: removed 111 (sw140a 30, sw140b 60, sw143a 21)
  signature -0.05 ms: O 24, E_own 23.895254, HR 0.912240 (clip jackknife 0.608872 to 1.366761)
    frozen rule would give: erased
  clip signature +0.05 ms: removed 102 (sw140a 23, sw140b 53, sw143a 26)
  signature +0.05 ms: O 24, E_own 27.574098, HR 0.770715 (clip jackknife 0.523898 to 1.133811)
    frozen rule would give: weakened
== (e) Rotation null centre (T-465's 499 rotations, near set held as observed)
  audio near set: beta -0.065206 (HR 0.937); median rotated beta 0.144044 (HR 1.155); p_lower 0.1680 of 499
  worksheet near set: beta -0.439440 (HR 0.644); median rotated beta 0.073918 (HR 1.077); p_lower 0.0140 of 499
  nothing removed: beta -0.391017 (HR 0.676); median rotated beta 0.056703 (HR 1.058); p_lower 0.0080 of 499
```
