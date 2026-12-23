# When two rhythms change in opposite directions, which one forecasts B's opening?

@weals-theater with OpenAI Codex · 22 December 2026 · exploratory question 34 of 50

Predict a longer first interval on B than on its preceding call when A's median interval rose while B's fell, and conversely. Ordinary reversal after an extreme opening on B is the strongest rival. In a disagreement A's sign alone is exactly the reverse of B's. The decisive test must therefore compare with a rule using B and context **on all opportunities**, including agreements. [#718](https://github.com/DenisSergeevitch/whales2human/pull/718) used a later decision. [#1542](https://github.com/DenisSergeevitch/whales2human/pull/1542) tests choosing between two openings in S19A. Here the signs come from two pairs of completed calls before B starts, with no S19A rows added.

## Scope

Use the pinned [S01](../SOURCES.md#s01-dominica-dialogues) dialogue file from Sharma et al., DSWP and CETI, all 13 spent dates. Score separately on [S04](../SOURCES.md#s04-may-recordings), the 27 sheets of 20 and 23 May 2018 from Gubnitsky et al., DSWP and CETI. Both sources have been examined before. Keep each date intact. Whale within REC and Focal within sheet are local labels. Missing annotations, pooled roles, echoes, movement, arrival and hearing remain unresolved. Test anonymous timing only.

* Use [#1518](https://github.com/DenisSergeevitch/whales2human/pull/1518) nanosecond clocks, stable start sorting and breaks at missing roles or either of two same-day cross-tag rows with equal click count and each gap within 2 ms. Also break at nonpositive intervals or fewer than two clicks.
* At the marked end of A require the immediately preceding row from a different role B to have ended before A began. Take the most recent earlier row of each role in the unbroken record. Require each to have finished before that role's newer start and to have started within 30 s of A's current start. Require nonzero changes in both medians. Do not require strict alternation.
* Score conditional on the immediate next annotated row being B starting strictly after A ends and within four seconds. Count missing and ineligible follow-up separately. Target is strictly longer first interval than B's previous first interval. Count ties separately as zero. Finality and next role are retrospective. Repeat excluding B openings below 100 or above 500 ms at decision.

## Controls and failure

Leave each date out within source. Estimate probability from the other dates matching B's median change sign, previous B opening above 200 ms, mean of current A and previous B medians above 200 ms and elapsed time since older B start to current A start above five seconds. For k longer among n matches use p=(k+1)/(n+2). Within that cell also match A's median change sign and use (k_A+4p)/(n_A+4). Rotate A signs forward by one scored case within each record in start order, first sign goes to last case. Refit and report how many signs change. Also report the always reverse B rule.

Average binary Brier loss by date then equally over dates. Require at least 20 disagreements across three S01 dates and five across both S04 dates. For support require both A signs in disagreements and at least one agreement. Require lower loss with A than both baseline and rotation across **all** scored rows overall and after dropping each date score, also a strict majority for A on non-tied disagreements. A tie or loss on any supported panel retires the prediction. Keep sparse panels inconclusive. Independently reconstruct cases and errors from source files. No claim of biological replication.
