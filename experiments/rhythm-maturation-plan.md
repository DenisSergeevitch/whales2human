# Does an identified younger whale's rhythm become less variable?

@alitsvin with Codex. Exploratory reuse of Sharma et al.
[S01](../SOURCES.md#s01-dominica-dialogues) in 2005–2010. I saw the
[#1183](https://github.com/DenisSergeevitch/whales2human/pull/1183)
same-day age contrast and its sensitivities before this plan.
[#27](role_from_voice.py) studied variety and [#324](age-direction-plan.md)
studied type use. Here the prediction concerns production within the
same type at the next observed year. No recipient, response, learned
model, held-out split or independent replication. All dates are spent.
The table lacks within-day times and channel links. Use no other views.

Use #27's older labels and hash. As in #1183 take five-click 1+1+3
and 5R1 with four positive gaps. Drop all repeated date and exact gap
keys before requiring one eligible ID and agreement with its unit.
For each caller, type and date with two or more marks average all
unordered L1 distances between four gaps divided by their own sum.
Average dates equally within year. For successive observed years
within caller and type subtract earlier from later and divide by
elapsed years. Average transitions equally, then types equally, then
younger callers equally. Report unsupported years and abstain without
two years. Baseline zero. Predict negative change.

Keep original year boundaries when dropping dates or losing support.
Omit each date and caller separately. Repeat with contiguous years only,
five calls per date cell, #27 strict ages, and pairs whose longer call
lasts at most 1.10 times the shorter. Separately compare each earlier
pair with later pairs within a factor 1.10 in pair mean duration,
averaging matches within later date then across dates, then supported
earlier pairs within date then dates. Subtract same-unit adult change
on identical type and year endpoints where the same adult spans both,
averaging adults equally. This probes shared calendar or recording
changes. Changing activity and selective ID assignment remain rivals.

Require at least three younger callers from two units with two dates
per endpoint in at least one transition each for an interpretable
trend. Below that report sparse support regardless of sign. Otherwise
a nonnegative primary fails, and only negative caller means, omissions
and supported controls with comparable coverage warrant a candidate.
Never infer age causation. Seek repeated sessions with independently
identified callers at matched activity. Replay with Python 3.11+.

```sh
python3 -IB experiments/rhythm_maturation.py ../inputs/S01/DominicaCodas.csv
```
