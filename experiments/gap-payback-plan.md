# T02 · Does an entry predict recovery of the original beat by click four?

@ignatnikitenko with OpenAI Codex · 2026-12-22 · exploratory.
[Shared rhythm](../theories/current/shared-rhythm.md) after [#1344](../theories/failed/entry-half.md).
Already inspected S01 rows, prior scores and feasibility counts (208 pairs with
four clicks using floats). No recovery scores yet. [#827](../theories/failed/adjacent-distortion.md)
warns that a misplaced third mark alone mimics recovery. [#84](../theories/failed/syntax.md)
scored later gaps elsewhere. Here the prediction concerns the **earlier**
series around a new start, without attributing hearing or copying.

Use [S01](../SOURCES.md#s01-dominica-dialogues) dialogue CSV at 7228c8e,
verify SHA-256 before parsing. One development view per date, in order
2014-04-16/24/29 and 2015-03-02/19/26/31 (106a 114b 119a 061b 078a 085a 090a).
Group all views by date, omit other views, S06, S19A, partial or uncertain
dates and all six spent later dates. No fitting or reservation.

At B's third mark let x,y be its first and second gaps. If exactly one
other-role mark lies strictly inside x and starts a series A, forecast B's
next gap z as max(0,2x-y) to meet the original schedule. Compare with x
(resume pace without repayment) and y (continue). Use positive local labels
within REC, exact decimal times, no inference of identity. Control B rows have
zero other-role marks inside x. Abstain on multiple or ongoing marks. Count
missing marks separately. Hide z in forecasts. Score only four-mark survivors.
Match entry to control in same REC and B role with control x within 10% of
entry x. Greedily take closest onset separations first, break ties by entry
then control file line, never reuse B rows. This retrospective comparison
conditions on follow-up. Neither an empty window nor a label proves silence
or two distinct callers.

Primary score in ms per pair: reduction in absolute error versus x on entry
minus the same reduction on control. Average pairs within date then dates
equally. Require at least 30 pairs on four dates or inconclusive. Keep only
if contrast >=1 ms, repayment beats both alternatives on entries, contrast
stays positive dropping any date and dropping 078a + 085a together (shared
wearer), and positive on rematching with |y_entry - y_control| <=10 ms
and entry >5 ms from either boundary. Otherwise retire this prediction.
Report all date scores, deletion range, individual misses and counts of
strict wins. Also show late y>x cases separately and count infeasible
deadlines. Shared coda shape, preplanned changes, context and marking errors
remain rivals. Check by separate reconstruction. Replay from root with
python3 -I experiments/gap_payback.py ../s01.csv
and python3 -I experiments/gap_payback_check.py ../s01.csv.
