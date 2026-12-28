# T-1362 · Which tag crossed first?

[Result](../../theories/current/left-before-click.md#did-the-later-list-belong-to-the-later-diver) · [Plan](plan.md) · [Expected output](output.txt)

Use Python 3.13 (tested with NumPy 2.5.5 and SciPy 1.18.1). Set DATA to a private directory outside the tree with the following files.

- [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) clall.txt directly under DATA, Tiago A. Marques and the tag and annotation teams including DSWP, f35af43, local use only. [Digest](../left-before-click/inputs.sha256).
- [S06](../../SOURCES.md#s06-depth-and-posture) v2, Ellen Jacobs, Shane Gero, Chloe Malinka, Pernille Tønnesen, Kristian Beedholm, Stacy DeRuiter and Peter Teglberg Madsen, CC BY 4.0. Under DATA/S06 use the 13 original files named sw14_119a through b, sw15_061a through c, sw15_078a through c, sw15_090a through c and sw15_091a through b, each followed by prh10.mat. [Digests](../inputs.sha256). Only depth and sample rate used. No manual matching.

```sh
python3 -I experiments/departure-order/audit.py "$DATA"
python3 -I experiments/departure-order/check.py "$DATA"
```

Run in order on the same files. The first command verifies all 14 hashes, reuses the [T-1384 pair selector](../left-before-click/left_before_click.py) and computes the comparisons. The second reads those verified files independently, forms pairs with ordered sets and a cursor and walks back sample by sample. It prints the same 16 pairs, gaps, 14 distinct B crossings relative to the first mark, 13 crossing differences and both occupied March 19 third-tag count ranges. It checks the decisive arithmetic, without reimplementing all guards. Both programs by Codex. The results are derived differences and counts, with no raw times or tracks.

Each row names A then B. S marks a shared run nearby, Q a short gap and F a fragile first-mark order. Raw reproduces #1384, speed marks exclusions by #1362. Each pair of signs compares B's crossing with the stated reference, first nominally and then under clock and path stress. A less-than sign means earlier, a greater-than sign later, a question mark overlap and a dash missing. History gives B's depth change in metres and the preceding minute (up throughout or deep at least once). Third gives status at the crossing and the range of preceding counts. All covered ranges lie wholly in either the zero or ≥20 class. Arrows show the 078 skip correction. The second table gives differences in seconds and a bit for each matching run check, with A shifted −60, 0 and +60 seconds. The final table includes every date-group omission.
