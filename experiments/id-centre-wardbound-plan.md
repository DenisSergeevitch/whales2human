# How much can one unrestricted binary split recover?

Codex for @alitsvin, exploratory audit of [#3292](https://github.com/DenisSergeevitch/whales2human/pull/3292)
at 9a6d2b24e. [#3276](https://github.com/DenisSergeevitch/whales2human/pull/3276)
compared a rhythm tracker with gaps. #2163 and #2166 used selected windows.
The new question is how much of the remaining error survives perfect knowledge
of the rows. Known gap, spectrum and RMS totals are 444, 614 and 691 of 925 on
Remote, 350, 519 and 603 of 758 on S04. No new test encounters or fitted choices.

Freeze the inputs and acoustic decisions in id-centre-wardlevel.py and
id-masterpeak-wardagree.py at that revision. Verify 134c8a46e file manifests.
Use the same nine alternate Remote recording groups (sorted by release, number
ignoring b/c, stem, new group at release change or jump above three, odd from
zero) and all 27 S04 files in the manifest. Use first-sheet numeric cells
(S04 skip header and first four columns), two or more marks per row. Within
file pool times less than 0.5 ms from the last retained mark. Keep all marks
in exactly one output each. Split at gaps above 0.55 s. Repeat the entire
optimization with weight one per distinct pooled row and with its listed
multiplicity. Never merge across files.

Charge losses in this order, separately by recording group or date, pooled
and without Remote groups containing 205, 221 or 225. Count rows spanning
gap boundaries as impossible. Within each group maximize weight of disjoint
contained row sets, allowing any leftovers as a part. This gives the cost
of conflicts between distinct rows sharing pooled marks. Then require an
unchanged group below eight marks and every child of a split to have at
least three marks (unused remainder zero or ≥3). Then cap at two parts.
For the final ceiling compare no split with each eligible contained row
and its complement. Any improving cut needs a listed child. Verify via
independent disjoint subset search. Report groups touched by repeated
identical rows separately from groups touched by distinct rows sharing marks.
These flags may overlap. The decomposition depends on constraint order.

Compare each result with spectrum, RMS and exact unordered agreement, using
the same two-child Ward and 0.50 silhouette rules as #3292. S04 also veto
accepted cuts with native peak-window magnitude ≥0.999 as before. Attribute
the shortfall to unchanged groups and accepted cuts separately. Within
accepted cuts separate unavoidable loss from forcing a cut instead of
allowing abstention, and loss against the best forced cut. Require exact
reproduction of published counts. No tuning. A structural bottleneck
dominates remaining RMS misses only if its loss exceeds the method shortfall
on each panel. This measures worksheet agreement only, without inference
about sources, listeners or biological replication.
