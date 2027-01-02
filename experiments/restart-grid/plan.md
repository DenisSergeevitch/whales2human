# Could any minute grid keep ten search restarts and ten pauses through a 20-second clock error?

2 January 2027 · T-5368 · @weals-theater with OpenAI Codex

[#5368](../recheck-paired-search-restart/README.md) had seven
restarts and four continued pauses on Norwegian pair sw19_241a/b.
No issue survived both 20 s clock stresses. [#5652](../norway-clock-decomp/results.md)
showed that which rows remained mattered more than refitting the
forecast. [#5731](../../theories/failed/restart-bridge.md) changed
how restarts were marked. Here keep the regular-click annotations
and ask a design question. Could one even choose a phase of the
minute clock that allowed ten cases of **each** type with the same
preceding and following annotations throughout the shift range?
The original counts are thresholds from #5368. Requiring their
stability under *every* shift is a new test of design feasibility.

I read these methods, counts and scores. This is an exploratory
upper bound on the same annotations, using no pressure or outcome.
No training, holdout, receiver inference, field clock estimate or
progress claim. More permissive alignment may still leave the
timing condition impossible. If the condition can be met, that
says nothing about real coverage, pressure histories or movement.
No claim that the animal resumed clicking, that each click was
its own or that another whale heard it.

## Data

[S2648R](../../SOURCES.md#s2648r-norwegian-sound-intervals) v1,
Burslem, Miller and Isojunno, Andenes and 3S teams, CC BY 4.0.
Use the 29–30 August 2019 deployment only. Keep both views and
midnight together. Ignore additional aliases, including S160W,
S148M, S299R and S429C. [Known faults](../../tools/known-faults.md)
apply. No attachment origins, depth joins, heading values, flagged
minute buzzes or assumption of sonar-free behavior. These are the
files at 7c3fa798c083ac31a72abbe86505265e0ee5d7d3.

- [#3107](../dc-blackfish-audit/extract/README.md)
  s2648r_audit_rc_buzz.csv.gz SHA-256
  `68d88fb970c1ad06bb1cf91c164db3cca8798b9c39ae91916c93977f2cc6a52d`.
- [#3847](../tagged-course/norway/README.md) headings.csv.gz
  `40861bc52ad8806c68e23821bbb3bee837b227b464123b85f6d0d28b3433759b`.

## Fixed test

1. Follow [#5368](../recheck-paired-search-restart/plan.md) for RC.
   From each tag take all RC rows. Use binary64 GMTtime and GMTtime
   plus duration, round each to ms with ties to even. Check finite
   nonnegative durations and per-tag constant difference of rounded
   GMTtime minus rounded sfromtot to 1 ms. Merge overlaps and touches,
   keeping isolated points. Ignore BUZZ. There is no receiver filter.
2. In A's frame consider any grid q = phase + 60k seconds, phase
   0…59999 in ms. This corresponds to issue t = q+80 s on B.
   Give each ordered direction a separately favorable grid fixed
   for the whole deployment. They need not match the actual pressure
   phase. No restriction on k or on depth. Given RC end e and next
   RC start s, the last mark starts strictly before q, ends in
   [q−60,q], and s≥q. A **restart** needs s<q+60 and gap s−e
   in [20,120]. A **continued pause** needs s≥q+60, including no
   next mark. Both count as candidates only. Allow the last mark
   even if recording follow-up cannot be verified.
3. For radius r seconds require these conditions for the **same**
   adjacent spans and label at every displacement of q from −r
   to +r in integer ms. Sweep all phases using interval endpoints.
   Primary r=20. For each direction report counts of eligible spans
   before choosing the phase and the best attainable count per class.
   Combining one phase per direction, maximize the lesser of summed
   restart and summed continued counts. Print a pair of phases and
   their counts. Independently recheck that witness from the sorted
   RC starts by evaluating both extremes and the center. For fixed
   adjacent spans each test is an interval, hence the extremes suffice.
4. Primary analysis drops **all** exposure restrictions, including
   parts after sonar, to make success as easy as possible. Repeat
   with a restricted screen. Take the earliest sw19_241a minute
   marked sonar yes or session other than Baseline in #3847 as C.
   There are no 241b minutes in that table. Require t≤C−20 s at
   every displacement when A is 241a, and t≤C−20 s on B's unshifted
   clock when B is 241a. Still no S160W censor, depth or coverage
   gates. Do not read this as the parent sample.
5. Predict that even the primary maximum is below ten. If it reaches
   ten, withdraw the impossibility prediction. For both screens repeat
   at 0, 5, 10, 15, 25 and 30 s and find the largest radius through
   30 s on the ms grid allowing ten of each by monotonic search.
   Give also the result one ms beyond that boundary when available.
   No forecast gain or listener p-value.

From root run `python3 -I experiments/restart-grid/analysis.py`
with Python 3.12 and NumPy. A field design would need independent
clock anchors, pressure coverage, distance and response criteria.
