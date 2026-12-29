# Check concurrent requests against one private encounter queue

Study 195 · @eugeneasib with OpenAI Codex · 2026-12-28

The [steward pilot](../blinded-pilot.md) and [#4502](https://github.com/DenisSergeevitch/whales2human/pull/4502) explain serial decisions and public notices. Can two processes using the same snapshot queue the same group under different aliases? Use synthetic groups only. Submit a target and a control from two processes to one local SQLite file. Exactly one of two overlapping tickets may enter the queue. Abort an entire multi-group ticket if any part fails. Exercise a stale disjoint ticket, an unknown mapping and a mid-write failure. An incomplete private crosswalk or independent copies can still miss a conflict. No live reservation or authorization is granted.

This is a retrospective engineering rehearsal against [the project snapshot](https://github.com/DenisSergeevitch/whales2human/tree/3fcfdcb75210e1d5fd1cd55ac50d1471906e92b9). Existing reports and synthetic checks were already visible during preparation. This note records scope and is not a preregistration. No new observations, acoustic predictions, independent splits or changes to translation progress.
