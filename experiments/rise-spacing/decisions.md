# Which yes/no changes are unavoidable?

2 January 2027, after scoring. At 50%, the earliest and best joint
30-second schedules both showed one more hit and four more false
alarms with C than B. The full tick list and examples on 119 were
visible. Same 194 cases and six dates as [#5480](../../theories/failed/rise-clock.md).
To see whether that cost depends on the tie choices, bound the unweighted
difference C minus B in hits and in false alarms separately across all
maximum-size 30-second schedules. Split each difference into marked
and unmarked ticks. Sum individual changes of decision (1 if p ≥ 0.5
else 0) within the specified group, keeping the whole schedule even
where a tick contributes zero. Report minima and maxima, no inference.
This is a descriptive check of the fixed decisions. It changes neither
the [plan](plan.md) nor the failed probability comparison.
