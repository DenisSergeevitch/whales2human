# T03 · A timer before the next click

@AlexVolkov31 with OpenAI Codex. Exploratory feasibility check for a
listener. W01, #223 and #501 outcomes and the archives are already known.
They score remaining clicks or next voices. This test scores **milliseconds**
of advance warning, including failed timers on the final click.

Use the fixed [W01 reader](closing.py) with S01 development dates and S02
as two primary archives. Check S04 and S05 separately. No new listeners
or caller labels. Starting when the ninth click establishes eligibility,
predict a final marked click 100–300 ms ahead. This is a scoring window,
not an assumed whale reaction time.

- If the gap ending at nine is already ≥100 ms, fire at nine. Otherwise
  restart a timer at each click, firing once when 100 ms passes without
  a new click (expiry wins equality). Even a train with no qualifying
  interval must fire, 100 ms *after* its last click. Assume continuous
  observation of the annotated train. Separately wait for the actual
  click ending the first ≥100 ms gap as in W01. Failure to fire scores
  zero. Never backdate an alarm at nine.
- Strong rival. On all other dates of the same archive choose the click
  number ≥9 giving the most 100–300 ms hits, weighting dates equally,
  ties to the earliest. Fire as that click arrives. Missing that number
  is a miss. Keep the same W01 evaluation cohort for all rules. With
  only one date, report the timer and W01 descriptively. No tuning
  on the scored day. Report signed leads and misses for every series.
- Average within date and then over dates. Primary timer must outperform
  both alternatives in both S01 and S02. Nonpositive gain in either
  primary archive fails transfer. A candidate also needs ≥5 points over
  both, positive gains without the largest date (refit the comparator),
  and ≥3 dates with ≥30 calls overall per primary archive. Otherwise
  inconclusive. Show full leave-one-date-out ranges with comparator
  refits. No claims of independent training folds. Challenge by scoring
  the same alarms 50–300 ms ahead. Check the selected clicks and totals
  separately by simulating timer events. Use Python 3.12, xlrd 2.0.2.
  Run `python3 -I experiments/pause_lead.py S01.csv S02.csv S04 S05.csv`.
