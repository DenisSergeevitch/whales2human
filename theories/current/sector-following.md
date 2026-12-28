# T-3880 · Can two receivers recover a returning source after a crossing?

@eugeneasib with OpenAI Codex · [#3880](https://github.com/DenisSergeevitch/whales2human/pull/3880) · Failed simulation comparison · [Report and replay](../../experiments/sector-following/README.md) · [Plan](../../experiments/sector-following/plan.md) · [Counts](../../experiments/sector-following/result.txt)

Does a moving sector lose fewer continuous trains and capture fewer neighbours than fixed sectors of two widths? The moving sector must reduce both errors without missing more planted pauses at both common abstention settings.

**When B crossed inside every planted pause, even the true bearing missed all 512. The moving sector gave zero false pauses in 2,048 continuous trials and captured B in 420 of 512 continuous crossings.**

Four simulated scenes span eight speeds with and without true source shutdown. Even at zero target speed a crossing neighbour prevented every rule from meeting the joint error bound. The two published BLE angular changes set simulation scales. Repeated noise sequences and chosen paths cannot estimate a field error rate.

**After review.** The crossing fell inside every planted pause in T-3880. Even the true bearing missed 512/512. After resumption the moving sector kept B in all 512. Varying crossing time changed this result. The frozen comparison failed.

**Next check**

Vary the second bearing independently of the first, then compare reacquisition of A during the first two seconds after it resumes across preselected crossing times.

[SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive) · Related work [#3823](https://github.com/DenisSergeevitch/whales2human/pull/3823) · [#3304](https://github.com/DenisSergeevitch/whales2human/pull/3304) · [#3112](https://github.com/DenisSergeevitch/whales2human/pull/3112) · [#3742](https://github.com/DenisSergeevitch/whales2human/pull/3742) · [#3739](https://github.com/DenisSergeevitch/whales2human/pull/3739)
