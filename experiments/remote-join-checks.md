# T-1068 · Self-tests and gate, recorded before scoring

The [plan](remote-join-plan.md) was frozen at 09ac3e62. The scorer is [remote_join.py](remote_join.py).
`DATA_DIR` holds `Remote/` (checked against [paired-opening.sha256](paired-opening.sha256)) and the imported
modules, each checked by SHA-256 and imported unchanged:

- `t1056/remote_shortage.py`, T-1056 at 8dc0d7c4, `6ebd0ee5…`; its copy of `paired-opening.sha256` must equal ours
  byte for byte, and it checks `t465/own_cycle.py` (`d73c77da…`) itself;
- `t737/wearer_join.py`, T-737 at 28335894, `072d1df5…`;
- `t737/may_wearer_join.py`, T-737 at 28335894, `410b94fa…`.

Python 3.13.3, numpy 2.3.5, scipy 1.16.3, soundfile 0.13.1, xlrd 2.0.2.

## Self-tests

```sh
python3 -I experiments/remote_join.py "$DATA_DIR" --test
```

The first line is `wearer_join.py`'s self-tests and the `PASS` block is `may_wearer_join.py`'s, both unchanged.
Ours cover: roles (own codas Focal 1, cue codas Focal 0, unknown codas listed by first click and never rows);
censoring at an unknown coda only when E < s < stop, on T-1056's own test case; two listeners in one recording
with no duplicate flags; exact duplicate rows; the onset exposure on a hand example; planted join and reverse
effects through the whole path, with cases identical to T-1056's silences on both; and the verdict with the
encounter rule. Output, 51 s:

```
self-tests passed
PASS onset exactly at t sets z_on
PASS onset after t never sets z_on
PASS onset exactly at t - 1 is outside (t-1, t]
PASS end after t never sets z_end
PASS end exactly at t sets z_end
PASS moving a cue row's later clicks past t leaves z_on, b, w unchanged
PASS a cue row ending after t leaves z_end
PASS lag bins
PASS flagged W excludes (both wearer rows match the other tag)
PASS flagged row starting inside follow-up censors at its first click
PASS flagged row in [E-60, E] excludes the later origin
PASS flagged W' censors at its start, never an event
PASS unknown-end W excluded
PASS origin inside a blocked span excluded
PASS unknown-end other row gives an onset but no end
PASS own overlap excluded
PASS unknown-end other row censors follow-up at its first click (blocked span)
PASS shared-click row kept in primary, removed by the screen
PASS accounting reconciles
PASS planted join gives beta_on > 0 (1.854)
PASS planted reverse effect gives beta_on < 0 (-3.597)
PASS reverse effect never 'supported' (failed transfer)
PASS rotations = 0 (p None) cannot be supported
PASS all gates met gives supported
PASS failing shared-click gate blocks supported
PASS a negative date blocks supported
PASS E_own < 15 is an evidence gap
PASS beta <= 0 with HR upper < 1.5 fails
PASS Newton optimum at least as good as the coordinate grid
PASS penalised score is zero at the Newton optimum
PASS compressed and uncompressed designs agree
PASS rotation keeps every non-wearer row
PASS rotated onsets stay inside their cluster span
SELF-TEST OK
  synthetic join: events 833, O 688, E_own 198.60, beta_on 2.734
  synthetic reverse: events 855, O 0, E_own 191.34, beta_on -4.221
remote_join self-tests passed
```

## Choices where the plan is silent

Each was fixed before scoring.

1. **No cross-view duplicate rule.** `may_wearer_join.prepare` flags matching codas across tags of one date, which
   here would flag one listener's own codas against another listener's cues in the same recording. Each listener
   sheet is prepared alone, so no row is flagged; the shared-click labels are unchanged.
2. **Censoring at unknown codas.** Applied to T-737's cases after `build`, with T-1056's rule (the first unknown
   first click s with E < s < stop ends the case, censored). The gate checks that every case (listener, coda,
   start, length, event) equals T-1056's silences.
3. **Onset exposure.** The plan's "share of risk-set time with z_on = 1" is measured in seconds: the union of
   [o, o + 1) over cue first clicks o, inside each case's (E, E + L], over the total follow-up. An average over
   risk sets at event times would be E_own, which the gate must not print.
4. **Encounter rule.** Encounters with fewer than 10 events do not count. If no encounter has 10 events, the
   condition fails, as in T-737's `half`.
5. **Exact duplicate rows.** A row whose complete click sequence equals an earlier row's in the same worksheet
   (T-1056's order: first click, then worksheet row) is dropped, and the run restarts from the listeners
   (identity, roles, cases). The gate counts 78 (CETI23-037 38, CETI23-224 40), the figure T-1056's records cite.
6. **Lag split.** O and E_own for listener starts [0, 0.2] and (0.2, 1] s after the latest onset, from
   `may_wearer_join`'s lag bins with (0.2, 0.5] and (0.5, 1] summed. No fit per bin.
7. **Reported reruns** (duplicates removed, strict identity) print listeners, cases, events, O, E_own, β_on, HR and
   its profile interval. No rotations and no verdict.
8. **Steps of `may_wearer_join`'s run kept.** Strata by encounter and by listener, base fit, held-out gain per
   encounter, per-encounter fits, the dominant listener (largest event count), profile interval, approximate power
   and its "underpowered" note, shared-click screen and 499 rotations (seed 20261221). Its sensitivities outside
   this plan (cue (0.2, 1] fit, shared plus echo screens, the 0711 duplicate rule) are not run.
9. **T-1056's self-tests** are not part of `--test`; the gate reproduces its pipeline case by case instead.

## Gate, printed before scoring

```sh
python3 -I experiments/remote_join.py "$DATA_DIR" --gate
```

Run on 21 December 2026, 9 s, before any scored run. Output:

```
inputs: the three modules and the 66 Remote files match their SHA-256; worksheets 33, codas 1184, encounters 27
rows repeating an earlier row's complete click sequence (reported run only): 78 (CETI23-037 38, CETI23-224 40)
T-1056's pipeline: listeners 27, silences 321, events 192; expected 27, 321, 192: pass
== Listeners (T-737 tags): 27 in 16 recordings, 15 encounters
  CETI22-027 2.394 (CETI22-027): own 36, cue 38, unknown 17
  CETI23-037 2.813 (CETI23-037): own 10, cue 33, unknown 37
  CETI23-037 3.145 (CETI23-037): own 17, cue 24, unknown 39
  CETI23-109 2.693 (CETI23-109): own 8, cue 8, unknown 10
  CETI23-157 3.117 (CETI23-157): own 14, cue 0, unknown 4
  CETI23-164 3.644 (CETI23-164): own 8, cue 2, unknown 7
  CETI23-184 3.124 (CETI23-184): own 11, cue 0, unknown 2
  CETI23-203 2.652 (CETI23-203): own 25, cue 42, unknown 35
  CETI23-203 3.122 (CETI23-203): own 24, cue 42, unknown 36
  CETI23-203b 3.162 (CETI23-203): own 10, cue 18, unknown 13
  CETI23-205 2.728 (CETI23-205): own 9, cue 0, unknown 2
  CETI23-213 2.901 (CETI23-213): own 13, cue 3, unknown 9
  CETI23-222 1.825 (CETI23-222): own 19, cue 126, unknown 27
  CETI23-222 2.176 (CETI23-222): own 17, cue 129, unknown 26
  CETI23-222 3.491 (CETI23-222): own 9, cue 138, unknown 25
  CETI23-223 2.867 (CETI23-223): own 28, cue 98, unknown 82
  CETI23-223 3.495 (CETI23-223): own 11, cue 117, unknown 80
  CETI23-223 4.520 (CETI23-223): own 8, cue 120, unknown 80
  CETI23-223 4.962 (CETI23-223): own 8, cue 120, unknown 80
  CETI23-224 2.712 (CETI23-224): own 14, cue 67, unknown 16
  CETI23-224 2.884 (CETI23-224): own 10, cue 77, unknown 10
  CETI23-224 3.269 (CETI23-224): own 16, cue 71, unknown 10
  CETI23-224 3.417 (CETI23-224): own 22, cue 58, unknown 17
  CETI23-225 2.879 (CETI23-225): own 13, cue 30, unknown 9
  CETI23-225 3.481 (CETI23-225): own 14, cue 26, unknown 12
  CETI23-232 3.343 (CETI23-232): own 10, cue 0, unknown 0
  CETI23-239 3.404 (CETI23-239): own 16, cue 5, unknown 11
own codas: focal unknown 0, unknown end 0, duplicate flag 0, own overlap 69, origin blocked 0, no follow-up 10, retained 321; sum 400 of 400
cases 321, events 192, censored 129 (60 s 1, cluster end 4, unknown coda 124)
cases identical to T-1056's silences (listener, coda, start, length, event): yes
-- by encounter: listeners, cases, events
   CETI22-027: 1, 36, 31
   CETI23-037: 2, 13, 0
   CETI23-109: 1, 8, 3
   CETI23-157: 1, 11, 8
   CETI23-164: 1, 7, 4
   CETI23-184: 1, 6, 5
   CETI23-203: 3, 52, 32
   CETI23-205: 1, 7, 6
   CETI23-213: 1, 9, 5
   CETI23-222: 3, 43, 22
   CETI23-223: 4, 53, 27
   CETI23-224: 4, 29, 15
   CETI23-225: 2, 25, 18
   CETI23-232: 1, 8, 8
   CETI23-239: 1, 14, 8
encounters with >= 10 events: 6
onset exposure (share of risk-set time with z_on = 1): 218.752 of 1587.221 s = 0.137821; by encounter: CETI22-027 0.0996, CETI23-037 0.1379, CETI23-109 0.1100, CETI23-157 0.0000, CETI23-164 0.0161, CETI23-184 0.0000, CETI23-203 0.0850, CETI23-205 0.0000, CETI23-213 0.0322, CETI23-222 0.2749, CETI23-223 0.1539, CETI23-224 0.1370, CETI23-225 0.2287, CETI23-232 0.0000, CETI23-239 0.0063
cue rows removed by the shared-click screen: 0 of 1392
GATE: pass
```

## Independent recount: gate output, printed before scoring

[remote_join_check.py](remote_join_check.py) was written by a separate agent from the plan and T-737's holdout plan, without reading the scorer or `may_wearer_join.py`. Its gate matches the scorer's counts.

```text
python3 -I experiments/remote_join_check.py "$DATA_DIR" --gate
inputs: remote_shortage.py, wearer_join.py and the 66 Remote files match; worksheets 33, codas 1184
== Gate (counts only)
listeners 27 in 16 recordings, 15 encounters; own 400, cue 1392, unknown 696
own codas 400: own overlap 69, no follow-up 10, retained 321; sum 400
cases 321, events 192, censored 129 (cluster end 4, 60 s cap 1, unknown coda 124); activity clusters 34
onset exposure: share of risk-set time with z_on = 1: 0.137821
shared-click screen: cue rows removed 0 of 1392
-- by encounter: cases, events
   CETI22-027: 36, 31
   CETI23-037: 13, 0
   CETI23-109: 8, 3
   CETI23-157: 11, 8
   CETI23-164: 7, 4
   CETI23-184: 6, 5
   CETI23-203: 52, 32
   CETI23-205: 7, 6
   CETI23-213: 9, 5
   CETI23-222: 43, 22
   CETI23-223: 53, 27
   CETI23-224: 29, 15
   CETI23-225: 25, 18
   CETI23-232: 8, 8
   CETI23-239: 14, 8
-- by listener: cases, events
   CETI22-027 2.394: 36, 31
   CETI23-037 2.813: 5, 0
   CETI23-037 3.145: 8, 0
   CETI23-109 2.693: 8, 3
   CETI23-157 3.117: 11, 8
   CETI23-164 3.644: 7, 4
   CETI23-184 3.124: 6, 5
   CETI23-203 2.652: 24, 16
   CETI23-203 3.122: 20, 12
   CETI23-203b 3.162: 8, 4
   CETI23-205 2.728: 7, 6
   CETI23-213 2.901: 9, 5
   CETI23-222 1.825: 17, 9
   CETI23-222 2.176: 17, 7
   CETI23-222 3.491: 9, 6
   CETI23-223 2.867: 27, 18
   CETI23-223 3.495: 11, 4
   CETI23-223 4.520: 7, 3
   CETI23-223 4.962: 8, 2
   CETI23-224 2.712: 7, 2
   CETI23-224 2.884: 5, 2
   CETI23-224 3.269: 8, 4
   CETI23-224 3.417: 9, 7
   CETI23-225 2.879: 12, 8
   CETI23-225 3.481: 13, 10
   CETI23-232 3.343: 8, 8
   CETI23-239 3.404: 14, 8
GATE: T-1056's listeners, silences and events (27, 321, 192): reproduced
```

## Scored run (verbatim), run once after the gate push

Run at 22:44 UTC on 21 December 2026, after the gate and the recount were pushed at 22:43:51 ([2b03cc70](https://github.com/lemonleks/whales2human/commit/2b03cc70)). An earlier version of this line said 22:43:52; the fork's activity log, quoted under "Push times" below, says 22:43:51.

```text
python3 -I experiments/remote_join.py "$DATA_DIR" --procs 6
inputs: the three modules and the 66 Remote files match their SHA-256; worksheets 33, codas 1184, encounters 27
rows repeating an earlier row's complete click sequence (reported run only): 78 (CETI23-037 38, CETI23-224 40)
T-1056's pipeline: listeners 27, silences 321, events 192; expected 27, 321, 192: pass
== Listeners (T-737 tags): 27 in 16 recordings, 15 encounters
  CETI22-027 2.394 (CETI22-027): own 36, cue 38, unknown 17
  CETI23-037 2.813 (CETI23-037): own 10, cue 33, unknown 37
  CETI23-037 3.145 (CETI23-037): own 17, cue 24, unknown 39
  CETI23-109 2.693 (CETI23-109): own 8, cue 8, unknown 10
  CETI23-157 3.117 (CETI23-157): own 14, cue 0, unknown 4
  CETI23-164 3.644 (CETI23-164): own 8, cue 2, unknown 7
  CETI23-184 3.124 (CETI23-184): own 11, cue 0, unknown 2
  CETI23-203 2.652 (CETI23-203): own 25, cue 42, unknown 35
  CETI23-203 3.122 (CETI23-203): own 24, cue 42, unknown 36
  CETI23-203b 3.162 (CETI23-203): own 10, cue 18, unknown 13
  CETI23-205 2.728 (CETI23-205): own 9, cue 0, unknown 2
  CETI23-213 2.901 (CETI23-213): own 13, cue 3, unknown 9
  CETI23-222 1.825 (CETI23-222): own 19, cue 126, unknown 27
  CETI23-222 2.176 (CETI23-222): own 17, cue 129, unknown 26
  CETI23-222 3.491 (CETI23-222): own 9, cue 138, unknown 25
  CETI23-223 2.867 (CETI23-223): own 28, cue 98, unknown 82
  CETI23-223 3.495 (CETI23-223): own 11, cue 117, unknown 80
  CETI23-223 4.520 (CETI23-223): own 8, cue 120, unknown 80
  CETI23-223 4.962 (CETI23-223): own 8, cue 120, unknown 80
  CETI23-224 2.712 (CETI23-224): own 14, cue 67, unknown 16
  CETI23-224 2.884 (CETI23-224): own 10, cue 77, unknown 10
  CETI23-224 3.269 (CETI23-224): own 16, cue 71, unknown 10
  CETI23-224 3.417 (CETI23-224): own 22, cue 58, unknown 17
  CETI23-225 2.879 (CETI23-225): own 13, cue 30, unknown 9
  CETI23-225 3.481 (CETI23-225): own 14, cue 26, unknown 12
  CETI23-232 3.343 (CETI23-232): own 10, cue 0, unknown 0
  CETI23-239 3.404 (CETI23-239): own 16, cue 5, unknown 11
own codas: focal unknown 0, unknown end 0, duplicate flag 0, own overlap 69, origin blocked 0, no follow-up 10, retained 321; sum 400 of 400
cases 321, events 192, censored 129 (60 s 1, cluster end 4, unknown coda 124)
cases identical to T-1056's silences (listener, coda, start, length, event): yes
-- by encounter: listeners, cases, events
   CETI22-027: 1, 36, 31
   CETI23-037: 2, 13, 0
   CETI23-109: 1, 8, 3
   CETI23-157: 1, 11, 8
   CETI23-164: 1, 7, 4
   CETI23-184: 1, 6, 5
   CETI23-203: 3, 52, 32
   CETI23-205: 1, 7, 6
   CETI23-213: 1, 9, 5
   CETI23-222: 3, 43, 22
   CETI23-223: 4, 53, 27
   CETI23-224: 4, 29, 15
   CETI23-225: 2, 25, 18
   CETI23-232: 1, 8, 8
   CETI23-239: 1, 14, 8
encounters with >= 10 events: 6
onset exposure (share of risk-set time with z_on = 1): 218.752 of 1587.221 s = 0.137821; by encounter: CETI22-027 0.0996, CETI23-037 0.1379, CETI23-109 0.1100, CETI23-157 0.0000, CETI23-164 0.0161, CETI23-184 0.0000, CETI23-203 0.0850, CETI23-205 0.0000, CETI23-213 0.0322, CETI23-222 0.2749, CETI23-223 0.1539, CETI23-224 0.1370, CETI23-225 0.2287, CETI23-232 0.0000, CETI23-239 0.0063
cue rows removed by the shared-click screen: 0 of 1392
GATE: pass
== Primary
cases 321, events 192, O 26, E_own 25.42505611, O/E_own 1.02261328
  encounter CETI22-027: cases 36, events 31, O 11, E_own 6.44539204
  encounter CETI23-037: cases 13, events 0, O 0, E_own 0.00000000
  encounter CETI23-109: cases 8, events 3, O 0, E_own 0.50000000
  encounter CETI23-157: cases 11, events 8, O 0, E_own 0.00000000
  encounter CETI23-164: cases 7, events 4, O 0, E_own 0.00000000
  encounter CETI23-184: cases 6, events 5, O 0, E_own 0.00000000
  encounter CETI23-203: cases 52, events 32, O 3, E_own 2.90983775
  encounter CETI23-205: cases 7, events 6, O 0, E_own 0.00000000
  encounter CETI23-213: cases 9, events 5, O 0, E_own 0.00000000
  encounter CETI23-222: cases 43, events 22, O 4, E_own 6.44816017
  encounter CETI23-223: cases 53, events 27, O 3, E_own 3.23875462
  encounter CETI23-224: cases 29, events 15, O 2, E_own 2.72500000
  encounter CETI23-225: cases 25, events 18, O 3, E_own 3.15791153
  encounter CETI23-232: cases 8, events 8, O 0, E_own 0.00000000
  encounter CETI23-239: cases 14, events 8, O 0, E_own 0.00000000
  listener CETI22-027 2.394: cases 36, events 31, O 11, E_own 6.44539204
  listener CETI23-037 2.813: cases 5, events 0, O 0, E_own 0.00000000
  listener CETI23-037 3.145: cases 8, events 0, O 0, E_own 0.00000000
  listener CETI23-109 2.693: cases 8, events 3, O 0, E_own 0.50000000
  listener CETI23-157 3.117: cases 11, events 8, O 0, E_own 0.00000000
  listener CETI23-164 3.644: cases 7, events 4, O 0, E_own 0.00000000
  listener CETI23-184 3.124: cases 6, events 5, O 0, E_own 0.00000000
  listener CETI23-203 2.652: cases 24, events 16, O 2, E_own 1.68504500
  listener CETI23-203 3.122: cases 20, events 12, O 1, E_own 0.82479275
  listener CETI23-203b 3.162: cases 8, events 4, O 0, E_own 0.40000000
  listener CETI23-205 2.728: cases 7, events 6, O 0, E_own 0.00000000
  listener CETI23-213 2.901: cases 9, events 5, O 0, E_own 0.00000000
  listener CETI23-222 1.825: cases 17, events 9, O 2, E_own 2.68658009
  listener CETI23-222 2.176: cases 17, events 7, O 0, E_own 1.35800866
  listener CETI23-222 3.491: cases 9, events 6, O 2, E_own 2.40357143
  listener CETI23-223 2.867: cases 27, events 18, O 3, E_own 2.70542129
  listener CETI23-223 3.495: cases 11, events 4, O 0, E_own 0.20000000
  listener CETI23-223 4.520: cases 7, events 3, O 0, E_own 0.00000000
  listener CETI23-223 4.962: cases 8, events 2, O 0, E_own 0.33333333
  listener CETI23-224 2.712: cases 7, events 2, O 0, E_own 0.20000000
  listener CETI23-224 2.884: cases 5, events 2, O 0, E_own 0.00000000
  listener CETI23-224 3.269: cases 8, events 4, O 1, E_own 0.95833333
  listener CETI23-224 3.417: cases 9, events 7, O 1, E_own 1.56666667
  listener CETI23-225 2.879: cases 12, events 8, O 2, E_own 2.14090909
  listener CETI23-225 3.481: cases 13, events 10, O 1, E_own 1.01700244
  listener CETI23-232 3.343: cases 8, events 8, O 0, E_own 0.00000000
  listener CETI23-239 3.404: cases 14, events 8, O 0, E_own 0.00000000
full beta (z_on, z_end, a, b, w) = 0.10829389, -0.80555954, -0.04238539, -0.22101247, 0.12392195; HR 1.11437520
base beta (z_end, a, b, w) = -0.79928298, -0.02644027, -0.22823278, 0.12407569
held-out gain -0.01003798 nats/event; CETI22-027: n 31, -0.03942162; CETI23-109: n 3, -0.03943306; CETI23-157: n 8, -0.00001924; CETI23-164: n 4, -0.00020783; CETI23-184: n 5, -0.00007975; CETI23-203: n 32, 0.00087960; CETI23-205: n 6, 0.00000582; CETI23-213: n 5, 0.00036388; CETI23-222: n 22, -0.02496936; CETI23-223: n 27, -0.00029676; CETI23-224: n 15, -0.00444224; CETI23-225: n 18, 0.00079410; CETI23-232: n 8, 0.00001772; CETI23-239: n 8, -0.00075038
  beta_on on CETI22-027 alone 0.39164800 (HR 1.47941686); events 31, O 11, E_own 6.44539204
  beta_on on CETI23-109 alone -0.37930324 (HR 0.68433806); events 3 (not in the rule), O 0, E_own 0.50000000
  beta_on on CETI23-157 alone 0.00000000 (HR 1.00000000); events 8 (not in the rule), O 0, E_own 0.00000000
  beta_on on CETI23-164 alone 0.00000000 (HR 1.00000000); events 4 (not in the rule), O 0, E_own 0.00000000
  beta_on on CETI23-184 alone 0.00000000 (HR 1.00000000); events 5 (not in the rule), O 0, E_own 0.00000000
  beta_on on CETI23-203 alone 0.14785147 (HR 1.15934069); events 32, O 3, E_own 2.90983775
  beta_on on CETI23-205 alone 0.00000000 (HR 1.00000000); events 6 (not in the rule), O 0, E_own 0.00000000
  beta_on on CETI23-213 alone 0.00000000 (HR 1.00000000); events 5 (not in the rule), O 0, E_own 0.00000000
  beta_on on CETI23-222 alone -0.51728003 (HR 0.59613983); events 22, O 4, E_own 6.44816017
  beta_on on CETI23-223 alone -0.10848395 (HR 0.89719330); events 27, O 3, E_own 3.23875462
  beta_on on CETI23-224 alone -0.28984396 (HR 0.74838033); events 15, O 2, E_own 2.72500000
  beta_on on CETI23-225 alone 0.06401756 (HR 1.06611112); events 18, O 3, E_own 3.15791153
  beta_on on CETI23-232 alone 0.00000000 (HR 1.00000000); events 8 (not in the rule), O 0, E_own 0.00000000
  beta_on on CETI23-239 alone 0.00000000 (HR 1.00000000); events 8 (not in the rule), O 0, E_own 0.00000000
encounters with >= 10 events: 6, beta_on > 0 on 3
dominant listener CETI22-027 2.394: 31 of 192 events, 11 of 26 cue events; beta_on without it -0.23174782 (HR 0.79314611), events 161, O 15, E_own 18.97966408
profile 95% interval for HR: 0.68571203 to 1.76409751
approx SE(beta_on) 0.24027479; approx power at HR 2.0: 0.89249570
shared-click screen (gate): O 26, E_own 25.42505611, beta_on 0.10829389 (HR 1.11437520)
rotations 499: E_rot 29.33466934, O/E_rot 0.88632327, mean beta_r 0.00115385, p_upper 0.320000, p_lower 0.682000
VERDICT: inconclusive
-- reported, never in the verdict
  lag split, listener start [0, 0.2] s after the latest onset: O 6, E_own 7.15678878, O/E_own 0.83836483
  lag split, listener start (0.2, 1] s after the latest onset: O 20, E_own 18.26826734, O/E_own 1.09479458
  without 78 exact duplicate rows: listeners 24 in 15 encounters, cases 304, events 188, O 26, E_own 25.22505611, beta_on 0.13039874 (HR 1.13928257, profile 95% 0.69922489 to 1.80945841)
  strict identity (width <= 0.02, >= 15 own, own within 0.03 ms): listeners 5 in 4 encounters, cases 92, events 57, O 9, E_own 8.58841678, beta_on 0.16412677 (HR 1.17836369, profile 95% 0.53952791 to 2.41781187)
```

## Independent recount: scored run (verbatim)

```text
python3 -I experiments/remote_join_check.py "$DATA_DIR"
inputs: remote_shortage.py, wearer_join.py and the 66 Remote files match; worksheets 33, codas 1184
== Gate (counts only)
listeners 27 in 16 recordings, 15 encounters; own 400, cue 1392, unknown 696
own codas 400: own overlap 69, no follow-up 10, retained 321; sum 400
cases 321, events 192, censored 129 (cluster end 4, 60 s cap 1, unknown coda 124); activity clusters 34
onset exposure: share of risk-set time with z_on = 1: 0.137821
shared-click screen: cue rows removed 0 of 1392
-- by encounter: cases, events
   CETI22-027: 36, 31
   CETI23-037: 13, 0
   CETI23-109: 8, 3
   CETI23-157: 11, 8
   CETI23-164: 7, 4
   CETI23-184: 6, 5
   CETI23-203: 52, 32
   CETI23-205: 7, 6
   CETI23-213: 9, 5
   CETI23-222: 43, 22
   CETI23-223: 53, 27
   CETI23-224: 29, 15
   CETI23-225: 25, 18
   CETI23-232: 8, 8
   CETI23-239: 14, 8
-- by listener: cases, events
   CETI22-027 2.394: 36, 31
   CETI23-037 2.813: 5, 0
   CETI23-037 3.145: 8, 0
   CETI23-109 2.693: 8, 3
   CETI23-157 3.117: 11, 8
   CETI23-164 3.644: 7, 4
   CETI23-184 3.124: 6, 5
   CETI23-203 2.652: 24, 16
   CETI23-203 3.122: 20, 12
   CETI23-203b 3.162: 8, 4
   CETI23-205 2.728: 7, 6
   CETI23-213 2.901: 9, 5
   CETI23-222 1.825: 17, 9
   CETI23-222 2.176: 17, 7
   CETI23-222 3.491: 9, 6
   CETI23-223 2.867: 27, 18
   CETI23-223 3.495: 11, 4
   CETI23-223 4.520: 7, 3
   CETI23-223 4.962: 8, 2
   CETI23-224 2.712: 7, 2
   CETI23-224 2.884: 5, 2
   CETI23-224 3.269: 8, 4
   CETI23-224 3.417: 9, 7
   CETI23-225 2.879: 12, 8
   CETI23-225 3.481: 13, 10
   CETI23-232 3.343: 8, 8
   CETI23-239 3.404: 14, 8
GATE: T-1056's listeners, silences and events (27, 321, 192): reproduced
== Primary
events 192; full fit beta (z_on, z_end, a, b, w) = 0.108294, -0.805560, -0.042385, -0.221012, 0.123922
beta_on 0.108294, HR 1.114375; profile 95% interval for HR 0.685712 to 1.764098 (beta -0.377298 to 0.567639); SE 0.240275, approximate power at HR 2.0 0.892
O 26; E_own 25.425056; O/E_own 1.022613
rotations 499: E_rot 29.334669, median rotated beta 0.017071, p_upper 0.3200, p_lower 0.6820
held-out gain -0.01003798 nats/event
per encounter: events, held-out gain, beta_on fitted alone
   CETI22-027: 31, -0.03942162, 0.391648
   CETI23-109: 3, -0.03943306, -0.379303 (not scored)
   CETI23-157: 8, -0.00001924, 0.000000 (not scored)
   CETI23-164: 4, -0.00020783, 0.000000 (not scored)
   CETI23-184: 5, -0.00007975, 0.000000 (not scored)
   CETI23-203: 32, 0.00087960, 0.147851
   CETI23-205: 6, 0.00000582, 0.000000 (not scored)
   CETI23-213: 5, 0.00036388, 0.000000 (not scored)
   CETI23-222: 22, -0.02496936, -0.517280
   CETI23-223: 27, -0.00029676, -0.108484
   CETI23-224: 15, -0.00444224, -0.289844
   CETI23-225: 18, 0.00079410, 0.064018
   CETI23-232: 8, 0.00001772, 0.000000 (not scored)
   CETI23-239: 8, -0.00075038, 0.000000 (not scored)
shared-click screen applied and refitted: beta_on 0.108294, HR 1.114375, O 26, E_own 25.425056
VERDICT: inconclusive
-- reported, never in the verdict
lag 0-0.2 s: O 6, E_own 7.156789
lag 0.2-1 s: O 20, E_own 18.268267
exact duplicate rows removed (78 rows): listeners 24, cases 304, events 188, O 26, E_own 25.225056, beta_on 0.130399, HR 1.139283
strict identity: listeners 5, cases 92, events 57, O 9, E_own 8.588417, beta_on 0.164127, HR 1.178364
```

## Independent recount: self-tests (verbatim)

Not recorded before scoring, although the replay runs it. Run once after the internal review, at 22:58:48 UTC on 21 December 2026 (67 s, exit 0):

```text
python3 -I experiments/remote_join_check.py "$DATA_DIR" --test
  synthetic join: events 782, beta_on 2.401, supported (transferred, exploratory)
  synthetic reverse: events 785, beta_on -4.209, failed transfer
self-tests passed
```

## Push times (fork activity log, verbatim)

Retrieved on 21 December 2026 after the internal review, before any commit of this revision. The commit time of 2b03cc70 is 22:43:50; it was pushed at 22:43:51.

```text
gh api 'repos/lemonleks/whales2human/activity?ref=refs/heads/research/remote-join&per_page=50' --jq 'sort_by(.timestamp) | .[] | select(.timestamp <= "2026-12-21T22:46:07Z") | "\(.timestamp) \(.activity_type) \(.before[:8]) -> \(.after[:8])"'
2026-12-21T22:34:31Z branch_creation 00000000 -> 09ac3e62
2026-12-21T22:43:51Z push 09ac3e62 -> 2b03cc70
2026-12-21T22:44:33Z push 2b03cc70 -> d420314e
2026-12-21T22:46:07Z push d420314e -> 9517928e
```

In order: branch created at 09ac3e62 at 22:34:31; 09ac3e62 → 2b03cc70 at 22:43:51; 2b03cc70 → d420314e at 22:44:33; d420314e → 9517928e at 22:46:07 (all UTC).

## 21 December 2026 · Post hoc, after an internal review (reported only, never in the verdict)

[remote_join_posthoc.py](remote_join_posthoc.py) is post hoc, added after an internal review before merging; the reviewer's figures came first. It imports the scorer unchanged and leaves the frozen verdict (inconclusive) as it is. Every line below is reported only. Run once at 22:58:24 UTC on 21 December 2026 (19 s, exit 0):

```text
python3 -I experiments/remote_join_posthoc.py "$DATA_DIR" --procs 6
== Primary (reproduced from remote_join.py's functions)
cases 321, events 192, O 26, E_own 25.42505611, beta_on 0.10829389 (HR 1.11437520, profile 95% 0.68571203 to 1.76409751)
== (a) Censoring and role sensitivities (post hoc, reported only, never in the verdict)
  T-1056's variant: unknown codas with no IPI or >= 0.10 ms as cues: cases 322, events 230, censored at an unknown coda 74, O 42, E_own 44.08274069, beta_on 0.00214537 (HR 1.00214767, profile 95% 0.67745262 to 1.45905728); frozen 'failed transfer' condition: does not hold (beta_on > 0)
  close-IPI joiners as cues (reliable, > 0.05 ms): cases 323, events 204, censored at an unknown coda 113, O 31, E_own 33.29892277, beta_on -0.04518707 (HR 0.95581866, profile 95% 0.61377941 to 1.45347199); frozen 'failed transfer' condition: holds (beta_on <= 0 and upper bound < 1.5)
  unknown codas ignored (no censoring): cases 321, events 288, censored at an unknown coda 0, O 38, E_own 41.31589462, beta_on -0.08565788 (HR 0.91790822, profile 95% 0.62330193 to 1.32490568); frozen 'failed transfer' condition: holds (beta_on <= 0 and upper bound < 1.5)
  every non-own coda a cue, nothing censored: cases 325, events 288, censored at an unknown coda 0, O 61, E_own 72.03984554, beta_on -0.22301368 (HR 0.80010390, profile 95% 0.57997486 to 1.09127397); frozen 'failed transfer' condition: holds (beta_on <= 0 and upper bound < 1.5)
== (b) Listener own starts in (o, o + 1] per other-coda first click o (post hoc, reported only)
  cue: onsets 1392, own starts 67, per onset 0.048132
  unknown, unreliable or no IPI: onsets 630, own starts 35, per onset 0.055556
  unknown, 0.05-0.10 ms band: onsets 66, own starts 7, per onset 0.106061
== (c) End cue z_end in the primary fit (post hoc)
beta_end -0.80555954, exp(beta_end) 0.44683783, profile 95% 0.24914438 to 0.76714869
== (d) Approximate power (post hoc for HR 1.5)
definition: power = Phi(ln HR / SE - 1.6449), SE = sqrt of the beta_on entry of the inverse ridge-penalised Hessian at the fitted beta (may_wearer_join.approx_power): a one-sided Wald test at alpha 0.05, not the power of the frozen rule
SE(beta_on) 0.24027479; power at HR 2.0: 0.89249570; at HR 1.5: 0.51699212
== (e) Primary HR against T-737's 2018 holdout HR (post hoc, approximate)
SEs from the 95% intervals as ln(hi / lo) / (2 * 1.96): here 0.241060 (HR 1.114375, 0.685712 to 1.764098), holdout 0.165602 (HR 2.1, 1.51 to 2.89); difference in ln HR 0.633643, z 2.1666, two-sided p 0.0303
```

- **Reproduction of the review.** Every figure the reviewer reported for these checks is reproduced to the digits the review gives: the four variants (events, O, E_own, HR and profile interval), own starts per onset (67 of 1392, 35 of 630, 7 of 66), exp(β_end) 0.249–0.767, power 0.517 at HR 1.5, and z 2.17 with p 0.03. The script also prints cases and censorings at an unknown coda, which the review did not give.
- **Not rerun here.** The review's other probes (coda reliability near onsets, unknown-coda starts as the outcome, own-or-unknown starts as the outcome, the fit without the ridge penalty) are not in this script, and the result page does not cite them.
- **(a)** Under the primary rule, 124 of the 129 censorings end at one of the 696 unknown codas (gate), and an unknown coda never sets `z_on`. Among the primary and these four variants, the frozen verdict "inconclusive" is the outcome most favourable to joining (the primary HR, 1.114, is the highest): three variants would meet the frozen "failed transfer" condition, and T-1056's variant misses it only by the sign of β_on (+0.002). The last variant is biased down, because codas in the 0.05–0.10 ms band may be the listener's own.
- **(e)** The SEs are read off asymmetric profile intervals, so the test is approximate. It was never planned.

## Cited numbers

Figures from other pages, quoted with pinned links and line numbers. The derived figures (exp(β_end), the power at HR 1.5 and its definition, the z-test) are in the post hoc output above.

| Figure | Value | Source |
| --- | --- | --- |
| T-737, 2014–2016 tags, cue HR | 2.54 | [`wearer-join.md` line 57](https://github.com/Takexito/whales2human/blob/28335894da6c8dbdbe50eab38778edda45f5e80a/theories/current/wearer-join.md#L57) at 28335894 |
| T-737, cue split by pulse interval: wearer-like (within 0.1 ms) | 2.74 (108 against 48.25) | [lines 103–104](https://github.com/Takexito/whales2human/blob/28335894da6c8dbdbe50eab38778edda45f5e80a/theories/current/wearer-join.md#L103-L104), same page |
| T-737, cue split by pulse interval: unlike or unknown | 2.14 (160 against 90.57) | same lines |
| T-737's 2018 holdout, cue HR | 2.10 (profile 95% 1.51–2.89) | [`may-wearer-join.md` line 49](https://github.com/Takexito/whales2human/blob/28335894da6c8dbdbe50eab38778edda45f5e80a/theories/current/may-wearer-join.md#L49) at 28335894 |
| Holdout lag bins (O, E_own, O/E_own) | 0–0.2 s: 7, 6.88, 1.02; 0.2–0.5 s: 19, 8.80, 2.16; 0.5–1 s: 27, 12.46, 2.17 | [lines 81–83](https://github.com/Takexito/whales2human/blob/28335894da6c8dbdbe50eab38778edda45f5e80a/theories/current/may-wearer-join.md#L81-L83), same page |
| T-1056, end-cue HR on these listeners | 0.44 (20 against 33.0); "Supported under the frozen rule, but fragile (post hoc)" | [`remote-shortage.md` line 5](https://github.com/lemonleks/whales2human/blob/ddb14255737ad7574f0eb36a98621d1be0609cbe/theories/current/remote-shortage.md#L5) at ddb14255 (head of #1056) |
| T-129, CETI23 overlap against its uniform reference | 241 against 303.38, ratio .794 | [`role-free.md` line 129](https://github.com/DenisSergeevitch/whales2human/blob/9fd51e07215717dc339d3bd649c5a0ab28373ac2/theories/current/role-free.md#L129) at 9fd51e07 |

## Addendum J1, written before running it: would missed overlapping codas reveal a joining excess?

Remote annotators may miss codas that overlap another coda. A missed joiner would hide exactly the excess T-737 found on tags. T-1056's C2 and C3 detectors cannot see such codas, because they drop every pick inside an annotated span.

- **Picks.** In the 16 recordings with a listener, use the same picks as T-1056's C2: the 2–24 kHz envelope with the ±2 ms running maximum, picks at least 30 ms apart, above the 10th percentile of the annotated clicks' peak levels in that recording.
- **Overlap candidates.**
  - Drop every pick within 3 ms of any annotated click, of any row. Keep the picks that fall inside some annotated row's span, from first click to last click plus 0.5 s.
  - Group the kept picks with gaps of at most 0.7 s. A candidate is a group of 3–15 picks, at most 3 s long, whose first pick lies inside an annotated span.
  - Compute each candidate's IPI with T-1056's estimator, using its picks as click times. It is listener-like if reliable (at least 4 picks, click agreement of at least 0.6) and within 0.05 ms of a listener centre in its recording.
- **Printout.**
  - Per recording: picks, candidates and listener-like candidates.
  - For listener-like candidates: how many start within 1 s after the first click of a cue coda of that listener, and within 0.2 s.
- **Insertion (reported only).**
  - Add the listener-like candidates to their listener's timeline as own codas, with the same functions as T-1056's `--insert`, and refit T-737's model unchanged.
  - Print events, O, E_own, HR with the profile interval, and p_upper over 499 rotations.
  - Reading: if HR with insertion is at least 1.5, missed overlapping codas could hide a joining excess of the tag size, and the page says so. Otherwise the remote null survives this check.

## Addendum J1 output (verbatim)

[remote_join_posthoc.py](remote_join_posthoc.py) `--overlaps`, added after the addendum above was committed (ccee680a) and before it ran. The pick and grouping parameters and the insertion through T-1056's `coda()` and `role()` are copied from T-1056's `remote_shortage_posthoc.py` at f1ae7d8a (C2, C3 and `--insert`); the scorer and T-737's model are imported unchanged. Its self-test (a synthetic 3.0 ms train overlapping a quieter annotated 4.0 ms coda is found and is listener-like only for a 3.02 ms listener; picks within 3 ms of annotated clicks and picks outside every span are dropped) passed before the run:

```text
python3 -I experiments/remote_join_posthoc.py "$DATA_DIR" --test
remote_join_posthoc self-tests passed
```

Run once at 23:15:19 UTC on 21 December 2026 (37 s, exit 0):

```text
python3 -I experiments/remote_join_posthoc.py "$DATA_DIR" --overlaps --procs 6
== Primary (reproduced from remote_join.py's functions)
cases 321, events 192, O 26, E_own 25.42505611, beta_on 0.10829389 (HR 1.11437520, profile 95% 0.68571203 to 1.76409751)
== Addendum J1 (written before it ran; post hoc, reported only, never in the verdict): click groups overlapping annotated codas in the 16 recordings with a listener. Picks: T-1056's C2 (+-2 ms running maximum, >= 30 ms apart, above the 10th percentile of annotated clicks' levels); dropped within 3 ms of an annotated click; kept inside an annotated span (first click to last click + 0.5 s); groups at gaps <= 0.7 s, 3-15 picks, <= 3.0 s. Listener-like: T-1056's estimator, >= 4 picks, agreement >= 0.6, within 0.05 ms of a listener centre
  CETI22-027: picks 605, candidates 1, listener-like 0
  CETI23-037: picks 292, candidates 8, listener-like 0
  CETI23-109: picks 304, candidates 11, listener-like 0
  CETI23-157: picks 154, candidates 1, listener-like 0
  CETI23-164: picks 114, candidates 2, listener-like 0
  CETI23-184: picks 77, candidates 0, listener-like 0
  CETI23-203: picks 724, candidates 22, listener-like 3
    at 82.902 s: picks 4, IPI 3.1519 ms, listener 3.122; 0.420 s after the latest cue onset of that listener
    at 103.522 s: picks 5, IPI 3.1300 ms, listener 3.122; 7.960 s after the latest cue onset of that listener
    at 151.305 s: picks 7, IPI 3.1329 ms, listener 3.122; 4.656 s after the latest cue onset of that listener
  CETI23-203b: picks 289, candidates 7, listener-like 0
  CETI23-205: picks 97, candidates 1, listener-like 0
  CETI23-213: picks 145, candidates 4, listener-like 0
  CETI23-222: picks 1862, candidates 51, listener-like 6
    at 10.780 s: picks 5, IPI 1.8138 ms, listener 1.825; 8.070 s after the latest cue onset of that listener
    at 17.495 s: picks 6, IPI 1.8040 ms, listener 1.825; 0.404 s after the latest cue onset of that listener
    at 29.426 s: picks 4, IPI 1.8623 ms, listener 1.825; 0.823 s after the latest cue onset of that listener
    at 147.256 s: picks 6, IPI 3.4826 ms, listener 3.491; 0.261 s after the latest cue onset of that listener
    at 152.260 s: picks 7, IPI 1.8331 ms, listener 1.825; 0.142 s after the latest cue onset of that listener
    at 161.668 s: picks 6, IPI 1.8205 ms, listener 1.825; 0.111 s after the latest cue onset of that listener
  CETI23-223: picks 2205, candidates 56, listener-like 3
    at 8.593 s: picks 6, IPI 2.8701 ms, listener 2.867; no earlier cue onset
    at 16.548 s: picks 6, IPI 2.8812 ms, listener 2.867; 4.316 s after the latest cue onset of that listener
    at 238.874 s: picks 4, IPI 2.8973 ms, listener 2.867; 2.872 s after the latest cue onset of that listener
  CETI23-224: picks 379, candidates 12, listener-like 5
    at 49.270 s: picks 10, IPI 3.2853 ms, listener 3.269; 0.159 s after the latest cue onset of that listener
    at 53.569 s: picks 11, IPI 3.2266 ms, listener 3.269; 4.459 s after the latest cue onset of that listener
    at 60.808 s: picks 6, IPI 2.8537 ms, listener 2.884; 0.967 s after the latest cue onset of that listener
    at 67.456 s: picks 4, IPI 2.7305 ms, listener 2.712; 0.121 s after the latest cue onset of that listener
    at 75.984 s: picks 5, IPI 2.7301 ms, listener 2.712; 2.062 s after the latest cue onset of that listener
  CETI23-225: picks 352, candidates 6, listener-like 1
    at 32.714 s: picks 5, IPI 3.4940 ms, listener 3.481; 1.639 s after the latest cue onset of that listener
  CETI23-232: picks 52, candidates 0, listener-like 0
  CETI23-239: picks 201, candidates 2, listener-like 0
  all: picks 7852, candidates 184, listener-like 18; listener-like starting within 1 s after a cue first click of their listener 9, within 0.2 s 4
== J1 insertion: the 18 listener-like candidates added to their recordings' codas through T-1056's coda() and role() (as its --insert); listener rows taking them: own 18, cue 40; own codas: focal unknown 0, unknown end 0, duplicate flag 0, own overlap 75, origin blocked 0, no follow-up 10, retained 333; cases 333, events 200, censored 60 s 1, cluster end 4, unknown coda 128
O 30, E_own 28.96480519, beta_on 0.16889353 (HR 1.18399408, profile 95% 0.74578595 to 1.83922923); rotations 499: E_rot 31.42084168, p_upper 0.246000, p_lower 0.756000
READING J1 (reported only; the frozen verdict stays inconclusive): HR with insertion 1.183994 is below 1.5, so the remote null survives this check
```

Choices where the addendum is silent, fixed before the run:

1. **Insertion for every listener of the recording.** As in T-1056's `--insert`, a candidate is added to its recording's codas and `role()` decides per listener: own for the listener whose centre it matches (18 rows), and a cue (40 rows) or unknown for the other listeners of that recording. Listeners still come from the annotated codas alone.
2. **"Within 1 s after the first click of a cue coda."** The latest cue first click o of that listener before the candidate's first pick s, with s − o ≤ 1 s (≤ 0.2 s for the second count), as `z_on`'s (t − 1, t].

**Reading J1 (reported only).** With the 18 listener-like overlap candidates inserted as codas, HR is 1.184 (profile 0.746–1.839), O 30 against E_own 28.96, p_upper 0.246. That is below 1.5, so the remote null survives this check. The check sees only overlapping codas whose clicks the detector separates from annotated clicks (more than 3 ms apart); 9 of the 18 start within 1 s after a cue onset of their listener and 4 within 0.2 s. The frozen verdict stays inconclusive.
