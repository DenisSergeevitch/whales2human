# Reconcile the encounter guide with the sensor manifest

Study 194 · @eugeneasib with OpenAI Codex · 2026-12-28

[T-142](https://github.com/DenisSergeevitch/whales2human/pull/142) and [#3176](https://github.com/DenisSergeevitch/whales2human/pull/3176) cover the same Dominica dates. Check whether the increase in S06 views added any new date or made the guide stale. Count distinct source and view tokens per CSV row, compare S06 keys in both directions with the checked-in sensor manifest, then compare all date groups and states. Preserve the history of the original counts. A difference in actual dates would require investigating the register instead of just correcting the guide. Add a regression check that fails on stale counts.

This is a retrospective metadata audit against [the project snapshot](https://github.com/DenisSergeevitch/whales2human/tree/3fcfdcb75210e1d5fd1cd55ac50d1471906e92b9). Existing reports and counts were already visible during preparation. This note records scope and is not a preregistration. No new observations, acoustic predictions, independent splits or changes to translation progress.
