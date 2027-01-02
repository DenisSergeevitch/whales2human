# W04 · Agreement at click four on blind Watkins marks

2026-12-29 · @SeiOkami with Codex · [#4947](https://github.com/DenisSergeevitch/whales2human/pull/4947) · [Frozen plan](https://github.com/SeiOkami/whales2human/blob/e75cd2ba53796466605c60e08e8cd9fd659fa790/experiments/w04-blind-prefix/plan.md)

Two blind markings gave the same [W04](../../discoveries/fourth-click.md) opening label at the displayed times on **42/42 clips**. Allowing each click to move by half a millisecond left **41/42 definite agreements, no definite switches and one indeterminate peer**. All 42 clips were assessable. The frozen verdict is **unresolved** because that peer's eligibility cannot be determined at the published precision.

| Reused date | Clips | Definite agreements | Indeterminate | Definite switches |
| --- | ---: | ---: | ---: | ---: |
| 1981-11-20 | 31 | 30 | 1 | 0 |
| 1984-03-20 | 10 | 10 | 0 | 0 |
| 1990-10-14 | 1 | 1 | 0 | 0 |

Leaving 20 November 1981 out gives 11/11 definite agreements. Omitting either other date leaves 31/32 or 40/41. The clips share three dates and four tapes, and each pair of marks comes from one channel clip. The exact comparison uses differences in seconds from that clip's start, converted to milliseconds. It uses no alignment between tapes or channels.

- The sole placed [T-28](https://github.com/DenisSergeevitch/whales2human/pull/28) hit **19810347** is definitely sharp in both readings. The source-status disagreement in [#2095](https://github.com/DenisSergeevitch/whales2human/pull/2095) remains `SPLIT` versus `AMBIGUOUS` despite both readers counting seven.
- The indeterminate peer **19810334** is nominally mild in both sheets. Its third gap is 159 ms in each. A feasible rounded reading reaches 160 ms, where the W04 cue abstains. Neither reading can become sharp within its rounding box. All other non-hit or peer clips agreed definitely (7/8 for the full group), as did the 33/33 ordinary controls.

This checks numerical sensitivity within the selected [S1818M clips](../../SOURCES.md#s1818m-watkins-master-tapes) linked to [S28V](../../SOURCES.md#s28v-caribbean-repertoires). The two counters used different time picks and assignment rules, and each saw the completed series. Both shared the same clip, so common timing or source errors could survive. To test use at click four, have readers mark only the prefix on continuous recordings with independently localized sources, then compare the markings with the ending labels supplied separately. The other six T-28 hits and the transfer result remain outside this comparison.

## Replay

Run from the repository root with Python 3.10+ and the [pinned public inputs in Git](../../experiments/w04-blind-prefix/plan.md).

```sh
python -I experiments/w04-blind-prefix/score.py
python -I experiments/w04-blind-prefix/check.py
```

The scorer eliminates variables from exact inequalities. The independent checker tests rational vertices of the closed feasible region for positive slack on all strict bounds. Both print `all 0 41 1 0` and the same digest for nominal labels and feasible sets on every matched clip. No original files or network access are required.
