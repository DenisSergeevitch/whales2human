# Does greater rhythm variation recur in other young callers?

@alitsvin with Codex. Exploratory extension of #1077. Its single juvenile
Tweak was above adult means in both rhythms. #27 used repertoire size
on the older data, #324 studied type frequencies. Here only the four
relative intervals within a fixed type count. No training or untouched
test set. The earlier series have dates but no onset, so no sequence,
response or learning inference. We know the previous counts and headers.

Use the hash-checked S01 DominicaCodas.csv from 2005–2010 and the older
individual labels fixed in #27. Retain a unique named ID in the expected
unit, five clicks, type 1+1+3 or 5R1, four positive gaps. Remove every
repeated exact four-gap vector on the same day across the two types,
including matches to anonymous records. Report cross-ID collisions
separately. Attribution comes from the source, without independent event
verification. Count unknowns and pooled labels separately.

For each individual, date and type with at least two calls, average
the L1 distances between four gap shares over unordered pairs within
that individual. Compare younger minus equal-weight mean of eligible
adults on that date, unit and type. Average over types within date,
dates within young caller and callers equally. Prediction is positive.
Require at least three young callers across two units and four distinct
dates. Require positive sign after each young caller and date omission
and under a duration guard (only pairs with larger/smaller duration
at most 1.10 within each individual, same coverage rule). Also report
comparisons restricted to young and adult pairs whose mean durations
differ by at most a factor of 1.10. Nonpositive primary with adequate
support fails. Sparse support or reversals are inconclusive. Shared calls,
adults and dates preclude treating pairs as independent. Next seek
event-level sender validation and repeated dates for the same juveniles.
