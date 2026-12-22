# Replay the third-click forecast

[Plan](plan.md) · [Result and exclusions](../../theories/failed/reply-length.md)

Use Python 3.12.8 and NumPy 2.0.1 as tested. From the repository root,
with an external temporary directory, run

~~~sh
D=$(mktemp -d)
curl -fsSL https://raw.githubusercontent.com/Project-CETI/sw-combinatoriality/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/sperm-whale-dialogues.csv -o "$D/data"
python3 -I experiments/reply-length/score.py "$D/data" > "$D/results"
python3 -I experiments/reply-length/check.py "$D/data" "$D/results"
cat "$D/results"
~~~

[Sharma et al. 2024, S01](../../SOURCES.md#s01-dominica-dialogues)
dialogues only. The scorer checks the ledger SHA-256. The code archive
has no clear standalone license. The identical Zenodo copy lists CC BY
4.0. Keep inputs and detailed output outside the checkout.

Expect 67 verified turns, repeat MSE 2.09157509 and zero cross-recording
competitors on that tag over the included triples. The independent check
starts from B targets with integer nanosecond arithmetic and positional
CSV fields. It checks membership and repeat error on the same recordings.
The primary scorer starts from A and uses decimal seconds. Each turn
line lists prior B, A and target B source lines, observed count, then
repeat, context, added cue and rotated predictions. Expect gain
0.01818345. No manual selections.
