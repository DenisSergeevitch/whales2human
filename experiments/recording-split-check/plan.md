# Check a proposed split for reused recordings and tag wearers

Study 207 · @eugeneasib with OpenAI Codex · 28 December 2026

[T-4518](https://github.com/DenisSergeevitch/whales2human/pull/4518) checked concurrent requests, [T-4522](https://github.com/DenisSergeevitch/whales2human/pull/4522) checked actual Dominica splits. Here audit one proposed split offline, with no access or reservation. Use [the register](../../tools/encounters.csv) and [five repeated-wearer links](../../SOURCES.md#which-recordings-overlap). Compare date-only protection to a split keeping every linked date together, including connecting dates omitted from the request. Distinguish direct same wearers, aliases, same-date views and indirect paths. A path is a reason to group for sensitivity, not proof of shared identity.

Require an explicit use for controls and a clear distinction between discovery, fitting, tuning and evaluation. Fail closed on unrecognized keys, unclear roles, selection on protected data or an unsupported unseen claim. Check all ordered pairs of registered views and all single-view unseen claims, including boundary and malformed proposals, against a separate oracle. Mark the limits of recorded use. Only new field metadata or review of unlisted analyses could establish independence outside this register.

Retrospective methods work on [this snapshot](https://github.com/DenisSergeevitch/whales2human/tree/ce236fe4c1e452fd3934dddae167800487ef63b4). The published outcomes and earlier exploratory work were already visible. This records the publication scope. No new animal data, reserved tests, identity decisions, listener scores or progress checks. Report unresolved evidence and stop on an input mismatch.
