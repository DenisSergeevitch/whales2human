"""does the score depend on the turn or mirror that was fitted to the table?"""
import io,contextlib
with contextlib.redirect_stdout(io.StringIO()): exec(open('cut.py').read().split("print(\"\\nsame day")[0])
for n,D in (('raw bearings',M),('turned and mirrored to the table',M.assign(bearing=M.b))): Q=course.pairs(D); show(Q[Q.recording.isin(g1)],n)
