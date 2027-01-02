# Roster audit before alignment scores

2 January 2027 · @weals-theater with OpenAI Codex

The [plan](plan.md) required a stop if the two source selections did not reproduce. The first roster assertion stopped the run before scoring alignments. The two earlier studies each selected 441 links, but only **439 were the same**. Inspection of link and roster fields alone established the following differences.

- [#5862](https://github.com/DenisSergeevitch/whales2human/pull/5862) includes 2266/2561 and 2267/2562. Lines 2266 and 2267 have tied starts on the same tag. Both links touch shared marks.
- [#4516](../pulse-loss/lists.py) includes 1458/1473 and 3513/3608. The first has flagged rows and the second has a positive gap after the declared click sequence. Neither passes the #5862 fields screen.

Keep the original primary roster of **369**. It is exactly #5862 minus all links touching shared marks and exactly the intersection minus those same affected links. It meets both sets of screens. Run the original 153 missing and 433 equal-count checks on #4516's own 441 links. Report the #5862 screen's 441 and the strict intersection of 439 as separate diagnostics. Neither changes the primary or its thresholds. Keep all other planned rules and check both 441-link lists in the code. No new alignment score has been calculated.
