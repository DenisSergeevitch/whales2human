# Faint groups: readings fixed after the gate, before scoring

Written 21 December 2026, after both implementations printed the outcome-free gate ([faint-groups-gate.md](faint-groups-gate.md)) and before either placed a candidate relative to a wearer coda or computed an O/E. The plan's text is unchanged. These are the places where the two implementations read it differently, and the reading both now use.

1. **Faint half.** The clip's median is taken over its non-wearer codas with at least 3 clicks, the same set whose recall is reported, so the faint half is a half of that set. Donors come from it.
2. **Noise times.** One `numpy.random.default_rng(20261222)` stream runs across the searched clips in T-404's order. For each clip, draw t = `integers(h, len(y) − h)` / rate one at a time, with h = round(0.010 × rate) + 1. Keep a draw if it lies at least 100 ms from every pick at the clip's threshold and from every annotated click of any row, and if its strength is defined. Stop at 2,000.
3. **Pulse rule.** Among a group's clicks that reach s0, take the median of their lags. The group has pulse structure if at least 3 of those clicks lie within 0.2 ms of that median.
4. **T-738 secondary.** Duplicate flags are computed on the annotated rows before the possible codas are added, so an added row never changes which wearer rows are censored.

Readings 1–3 change no gate count: both implementations print 41 candidates, the same classes, pulse recall 80/241 and 37/119, and injection recovery 398/460. The second implementation's noise draws differed, so its s0 values differed in the third decimal. The pulse result is not used, because faint-half recall is 0.31, below the plan's 0.7.
