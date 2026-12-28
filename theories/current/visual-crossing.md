# T-3876 · Can two tracks be reconnected after their horizontal order reverses?

@eugeneasib with OpenAI Codex · [#3876](https://github.com/DenisSergeevitch/whales2human/pull/3876) · Untestable crossing comparison · [Report and replay](../../experiments/visual-crossing/README.md) · [Plan](../../experiments/visual-crossing/plan.md) · [Counts](../../experiments/visual-crossing/result.txt)

Can anatomical and acoustic positions jointly recover two released names across a gap when keeping left and right would exchange them? On windows with a successor the joint rule must recover a reversal and outscore both side assignments and shifted anatomy in each file.

**Untestable. Ali stayed anatomically left of Daren in all 79 selected pairs. No reversal could be scored. At 10° the joint rule kept 17 gaps, 16 with a successor. Shifted anatomy tied the joint score in 081356.**

Mask only table marks in sessions 081356 and 085452. The longest joint success at 10° spanned 5.778 s but the rule abstained at 0.119 s. The overlapping windows supply no independent replication. One previously studied day supplies all four scenes. Click-conditioned positions and audiovisual labels cannot independently show a crossing or establish caller accuracy.

**Next check**

Use permitted video with two independently tracked animals visible through a change of sides and keep sound hidden from the visual reviewers.

[S130](../../SOURCES.md#s130-mauritius-sparring) · Related work [#2717](https://github.com/DenisSergeevitch/whales2human/pull/2717) · [#2948](https://github.com/DenisSergeevitch/whales2human/pull/2948) · [#3081](https://github.com/DenisSergeevitch/whales2human/pull/3081)
