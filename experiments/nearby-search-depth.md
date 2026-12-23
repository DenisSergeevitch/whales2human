# Are the nearby matches on two local pressure clocks?

Additional check after [the planned test](nearby-search-runs-plan.md).
At 60 s linking there are 0 earlier and 2 later stretches in one hour.
The 452 matches fall into three stretches all day. The two late ones contain
184 overlapping windows and the nearest complete one fits within 181.243 s.
Coverage failed. This separate diagnostic cannot rescue the bracket.

Earlier [#488](https://github.com/DenisSergeevitch/whales2human/pull/488)
used the first detection per occupied minute. We know its overall errors.
We have not compared pressure specifically on these matched stretches.
Duplicated times or a shift between detection and pressure could defeat a
cross-recorder comparison. Even accurate depths might come from the same
pressure export and cannot certify a physical clock.

Use the same fixed S429C and S06 files on 091. From the filtered forward
search matches at 60 s linking take each distinct pair of corresponding
click positions once per stretch. Require one-to-one mapping and finite
listed depths and pressure coverage for all lookups, else abstain.
At each click compare its listed z with p on each tag at that tag's own
matched time, using the last sample at or before the time. Use decimal
times for sample indexing. Compare the correct and exchanged pressure
assignments. Also check all allocations of an 11.268 s relative discrepancy
in 0.1 s steps from 0 through 11.2, plus 11.268 s and the exact midpoint.
For allocation x, look up A at time minus x and B at time plus (11.268 − x).
This would move the A-minus-B alignment from 2011.470 to 2000.202.

Use the mean of the two tag-specific median absolute errors per stretch.
Predict that each of the two local stretches has ≤2 m unshifted error and
beats both exchange and the best split by at least 1 m, following the
scale of #488. Either miss retires the joint prediction. Report each
tag, the distant stretch as a comparison, both endpoint splits and
sensitivity to taking only the first click of each window. These are
diagnostics on one reused date after recording, with no fitted rule or
behavioral forecast. No inference about biological senders.

## Can an allocation between grid points rescue the join?

After scoring the 115 allocations, the two local stretches had errors
.037114 and .038287 m against 6.203700 and 5.176148 m at the best splits.
Use the same records, positions, medians and 1 m margin. Check a conservative
bound before making a claim about the continuous range. For every split at
least one tag moves by 5.634 to 11.268 s. Allow a different shift for every
click of that tag, minimize its absolute error over every pressure index
attainable within that interval, then take the median. Give the other tag
zero error. Half the smaller of these two medians bounds the paired loss
from below. Require this bound to exceed the observed loss by at least
1 m on each local stretch. A lower value would leave this check inconclusive.
No other shift family is covered.
