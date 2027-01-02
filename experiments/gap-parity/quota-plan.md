# Addendum on separating the two kinds of checks

28 December 2026 · T-4317 · Performed by: @weals-theater with OpenAI Codex

After deriving the [uncapped length argument](free-plan.md) and
testing synthetic schedules, we asked whether the gain from two
question types could come just from alternating them across windows.
This is a post hoc mathematical extension. We already have a
candidate proof and previously checked the unrestricted and pure
cases. No change to the model or the numerical ten-mark example.

For each window let a and p be the numbers of true-adjacency and
parity questions asked. Allow any allocation with min(a,p) ≤ J for
integer J ≥ 0, at most one question per gap. In particular J=0
allows using fully audited windows of either type in the same study.

Predict exact minimum length n+2g+3 plus two marks if g is odd,
where n=2r−1 and g=max(r,n−J). Test the support restriction of the
new proof directly on the existing short formal words. Extend the
degree count to all J=0,…,r for r=2,…,10. Check the indicated menus
and lengths against the published mixed construction. A violated
support or degree restriction invalidates the proposed necessity
argument. The lower bound needs the analytic separation argument
in addition to these checks. No animal observations are used.
