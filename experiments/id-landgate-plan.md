# Does removing upper groups prevent substitutions without losing correct choices?

Exploratory #3536 follow-up by @alitsvin with Codex. The known
[calibration](id-landcal.md) accepted nine substitutes on the same
102 queries. The [rival audit](id-landrival.md) investigated shared
timing, without making this deletion before ranking. A remaining
lower group might explain the upper rival. However, hiding the
linked group can erase the only evidence against a substitute.

Use all pre-November 5 [roster](id-landroster-plan.md) tests from
[id_landbeam](id_landbeam.py), first qualifying (corrected minute
start, 384 group index) per file pair. Freeze the original proper
rotation trained outside the test UTC date and shared recordings,
and retain all 705 indices. Use only the first 30 s. Join the
[screen](id-landscreen-plan.md) on both files, minute and group.
Use its complete directed lower-to-upper edge list, and separately
each of its +10 and −10 second controls. No edge tuning or reselection.

Run intact and hidden lists separately. For hidden lists first
remove the linked index and **all** its incident edges. Then remove
every remaining vertex with incoming edges simultaneously, even
if its predecessor also has incoming edges. No iterative filtering.
Compare each screened result to its own unscreened list. Choose
the nearest angle, withholding if empty, tied within 1e−10 degree,
or beyond the inclusive [printed daily nested cutoff](id-landcal.csv).
Also repeat at 15° with no refitting. Singletons remain eligible.

Primary success requires strictly fewer pooled hidden issues
at the nested cutoff with no original correct issue lost. Check
whether this holds after omitting each test date from frozen
predictions. Report by date, pooled and omissions for all arms,
including intact correct, wrong and hold transitions and hidden
issue or hold transitions. Distinguish changed wrong indices and
substitutes, target deletions, empty lists and lost incoming-edge
evidence. Compare the same criterion on shifted controls. One
query per file pair, no claim of independent animals or real
absence. Independent path measurements would test the interpretation.
