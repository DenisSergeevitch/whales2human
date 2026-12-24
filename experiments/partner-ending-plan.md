# T02 · Predict the second voice's last click

@artkruglov with OpenAI Codex · 22 December 2026 · [Shared rhythm](../theories/current/shared-rhythm.md)

**Exploratory.** These encounters have been used for many timing
questions, including [following gaps](https://github.com/DenisSergeevitch/whales2human/pull/1513)
and [unexpected intervals](https://github.com/DenisSergeevitch/whales2human/pull/1534).
[Entry during a call](https://github.com/DenisSergeevitch/whales2human/pull/42)
and [changes in endings](https://github.com/DenisSergeevitch/whales2human/pull/1404)
also concern endings. Here A starts first. Do its first **two gaps**
reduce absolute error in **time left in B's coda**, beyond B's
own rhythm and the delay between starts? B's opening may already
specify its form. Shared call styles can mimic a partner effect.

## One forecast per B

Take adjacent valid annotated codas A then B in one REC with
different known local labels, unique starts at most 3 s apart.
Stop at B's third click. Require A's third at least 50 ms earlier
and no new start through the forecast. No requirement about A
finishing or B continuing. Score to B's last marked click, including
zero time left. Abstain on ties, missing prefixes or failed screens.
Full-row validity is a retrospective annotation check. Never treat
missing sound as silence or a role number as an identified listener.

Use medians among 21 nearest eligible early pairs (ties by source
line). Distance is the sum of squared differences in log B gaps,
plus 0.1 times that for log(start delay in seconds + 0.2),
0.05 each for log(1 + number of B / all starts in the 15 s before
A in that REC), and 0.1 for log B's latest previous first gap
completed in that window (default 200 ms). Add 0.5 each for log
A gaps. Also compare using B gaps alone on the same pairs and
on **all** valid B prefixes. No target-date fitting.

## Test and challenges

Fit on [S19A](../SOURCES.md#s19a-retagged-deployment) 2014 Apr
16/24/29 and 2015 Mar 2/19/26/31. Exclude the entire scored date,
including other tags, even in development. Test on 2015 Apr 1/7/10
and 2016 Apr 12/24, May 12/13. Average absolute errors in ms within
each date, then equally across dates. Require 50 later pairs on
five dates, else inconclusive. Retire this forecast unless later
error falls by at least 5% against context and both B-only models,
with positive gain over context in development and after dropping
any later date and one-sided exact later date sign flips p ≤ .05.

Show accuracy within 100 ms, including cases with time left.
Compare other eligible A openings from the same REC and ordered
roles. Try B clicks two and four, longer separations, different
neighborhoods, timing offsets, stricter credits, one tag per day,
no reused rows and competing clicks. Check prior motion for focal
Bs, possible copies across tags and May waveforms. Independently
rebuild the main comparison from raw rows.

Keep [S01](../SOURCES.md#s01-dominica-dialogues) and
[S81A](../SOURCES.md#s81a-april-annotations) as separate overlapping
views with the same date exclusions. Check all 30 May 2018
[S04](../SOURCES.md#s04-may-recordings) files (20/23 May), dropping
three repeated views and then two disputed clips. No pooling.
New synchronized encounters with independently localized callers
would test transfer. No inference about hearing or cause here.
