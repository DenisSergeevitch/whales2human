# T02 · Reproduce the margin check

[Report](../../theories/current/margin-count.md) · [Plan](plan.md)
· [Expected output](results.txt). Run from the repository root with
Python 3.10+, curl and GNU coreutils. No manual peak picks. The cache
holds the pinned CSV and 20 small WAVs outside Git.

```sh
set -eu
D=$(mktemp -d)
E=experiments/margin-count
curl --max-time 25 -fsSL https://raw.githubusercontent.com/Project-CETI/sw-combinatoriality/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/sperm-whale-dialogues.csv -o "$D/S01.csv"
timeout 300 python3 -I "$E/measure.py" "$D/S01.csv" "$D" --fetch > "$D/measured.txt"
diff -u "$E/results.txt" "$D/measured.txt"
timeout 30 python3 -I "$E/check.py" "$D/S01.csv" "$D"
```

Expect no diff and `Verified 20 clips: 12 12 17 17`. Omit --fetch to
reuse the cache. Use --select alone to print the panel. A missing file
or digest mismatch stops the replay, leaving the test incomplete.
In results.txt, line counts the CSV header, other counts additional
marked starts within the indexed span, L/R are channel peak counts,
and time requires both count and relative timing on both channels.

[Sharma et al. 2024](../../SOURCES.md#s01-dominica-dialogues) supplied
the reference via S01 revision 7228c8e. Shane Gero and the Dominica
Sperm Whale Project collected and annotated the observations, curated
by Sharma, Gero and colleagues. Separate CSV terms unclear.
[Paradise et al. 2025](../../SOURCES.md#s07-wham-clips) released DSWP
audio under CC BY 4.0, revision a2e5d6dd. We reuse the inferred
[clip index](../recipient/wham.csv) and [hashes](../stereo-caller-label.sha256).
Only code and derived counts are included.
