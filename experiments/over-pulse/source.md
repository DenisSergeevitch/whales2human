# The pulse test starts from curated clicks

@alitsvin with Codex · [Audit plan](source-plan.md). The [partition
test](plan.md) can assess recovery of published row membership given
click measurements. It cannot establish independent acoustic separation.

* **Origin.** The [S19A ledger](../../SOURCES.md#s19a-retagged-deployment)
  credits Dominica Sperm Whale Project fieldwork and the retagged table
  by Assayag, Gero, Paradise and Diamant (revision aab40e2). The
  [#3479 reader](../hear-overlap-crossview/run.py) and
  [#3321 reader](../paired-profiles/views.py) pin the same file.
  For click k the elapsed time sums the first k−1 inter-click gaps
  in seconds. IPI k measures spacing **inside** that click in milliseconds.
  Pair these before pooling and sorting. The ordinal join follows #3321's
  convention. The table alone cannot verify each physical assignment.
* **Missingness.** Keep original positions through nClicks. A missing
  column or blank, nonfinite value, value ≤2.72 or sentinel 65535
  disqualifies the view under the complete-case rule. Never slide later
  values left. The [#3321 screen](../paired-profiles/plan.md) allowed
  incomplete medians. [#3736](https://github.com/DenisSergeevitch/whales2human/pull/3736)
  used complete sequences on these dates for cross-tag retrieval.
  Its losses do not estimate completeness of this overlap subset.
* **Circularity.** #3479 uses timing and counts to confirm each row
  against another tag, without IPI, Focal or identity in that rule.
  The target still comes from the same rows that supply the per-click
  features. The audited files do not establish that the original row
  annotators worked blind to pulse spacing. [Overlap packing](../overlap-packing/plan.md)
  explicitly screens by median spacing and would supply circular labels
  here. [#748](../../theories/current/audio-ipi.md) found waveform
  disagreements on a different S19A tag. Its rates cannot be transferred.
* **Reuse.** [#3479](../../theories/current/overlap-two-tags.md) reports
  13 held views of seven moments on two dates before further exclusions.
  A second view can repeat a click, and unequal printed times do not
  rule out duplicate marks. Neither a permutation nor agreement with
  both tables establishes the emitter. An independent check needs pulse
  measurements from the waveform before assigning any row membership.
