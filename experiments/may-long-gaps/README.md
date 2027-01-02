# T-2992 · Audit of May returns

[Result and limits](../../theories/current/may-long-gaps.md) ·
[30 related comparisons](context.md) ·
[PR #2992](https://github.com/DenisSergeevitch/whales2human/pull/2992)
· @weals-theater with OpenAI Codex

The first question is why the selection in
[#2919](https://github.com/DenisSergeevitch/whales2human/pull/2919)
changes the sign. The follow-ups test whether the same difference
requires a neighbour and whether known omitted calls are in the right
places. Read the plans in execution order.

| Before inspecting | Frozen revision | Output |
| --- | --- | --- |
| New phase and matching scores | [Plan](https://github.com/weals-theater/whales2human/blob/932ba6275288d57db93b85e8d7cd3eedd4acddd9/experiments/may-long-gaps/plan.md) | [Score](scores.txt) and [independent recount](check.txt) |
| Broader selection and overlap split | [Follow-up](https://github.com/weals-theater/whales2human/blob/fc4e7b67af9e3a79c741f7061032bf7d2ec0f821/experiments/may-long-gaps/followup.md) | [All returns](all.txt), [recount](check_all.txt), [shared marks](sharing.txt) |
| Location of missing-call candidates | [Audio plan](https://github.com/weals-theater/whales2human/blob/077825b2d546b3188a07d5075045a50597829e01/experiments/may-long-gaps/audio-plan.md) | [Audio audit](audio.txt) and [independent window check](check_audio.txt) |

## Data and credit

Use an external directory D. Keep source files and exact timing outside
the checkout. No input files or audio excerpts are included. The source
ledger specifies provenance and terms. Article or code licences do not
establish permission to redistribute these data. Where dataset terms
are unclear, follow the original provider's terms and link to source.

* [S19A](../../SOURCES.md#s19a-retagged-deployment) Maor Assayag,
  Shane Gero, Orr Paradise and Roee Diamant, retagged deployment table,
  revision aab40e2. Place the original file at
  `D/S19A/dswp-2014-2016-retagged-maor-2025.csv`.
* [S01](../../SOURCES.md#s01-dominica-dialogues) Pratyusha Sharma,
  Shane Gero, Roger Payne, David F. Gruber, Daniela Rus, Antonio Torralba
  and Jacob Andreas, Project CETI and Dominica Sperm Whale Project,
  revision 7228c8e, `D/S01/DominicaCodas.csv`. Dates and rhythm bank only.
  S01 reuses the earlier encounters. For the audio step also make the
  same two files available as `D/s19a.csv` and `D/DominicaCodas.csv`
  respectively. Symbolic links are sufficient.
* [S04](../../SOURCES.md#s04-may-recordings) Guy Gubnitsky, Yaly Mevorach,
  Shane Gero, David F. Gruber and Roee Diamant. Credit to DSWP and
  Balaena crews for fieldwork, Gero and Mevorach for collection and
  annotation, Gubnitsky and Diamant for the detection work. In `D/S04`
  put the 27 XLS from [inputs](../inputs.sha256), plus the three
  extra overlapping views from [sensor-shape](../sensor-shape.sha256)
  for duplicate screening only. Audio step only requires the additional
  19 FLAC files named by the `finds` rows in [audio.txt](audio.txt),
  using [T-1647 hashes](../missed-codas/inputs.sha256). The second
  [model ratings](../missed-codas/answers.csv) are reused, with no
  new judgements. Counts conditional on the original search.
* All 14 earlier dates and both 2018 dates were used previously. No
  split or reservation. 140a and 140b are the same date. The 19
  recordings include 10 from 20 May and 9 from 23 May. They do not
  provide 19 independent encounters. Identity across dates is unresolved.

## Run

From the repository root with Python 3.12.16 and xlrd 2.0.1. The last two
commands also use NumPy 2.3.5, SciPy 1.17.0, soundfile 0.14.0 with
libsndfile 1.2.2. Use a virtual environment with these installed. The
last argument of the audio commands is worker count, reduce to 1 if
memory is limited. Do not use Python optimization that disables assertions.

```sh
E=experiments/may-long-gaps
python3 -I "$E/score.py" "$D" | diff -u "$E/scores.txt" -
python3 -I "$E/check.py" "$D" | diff -u "$E/check.txt" -
python3 -I "$E/all_returns.py" "$D" | diff -u "$E/all.txt" -
python3 -I "$E/check_all.py" "$D" | diff -u "$E/check_all.txt" -
python3 -I "$E/sharing.py" "$D" | diff -u "$E/sharing.txt" -
python3 -I "$E/baseline.py" "$D" | diff -u "$E/baseline.txt" -
python3 -I "$E/audio.py" "$D" 4 | diff -u "$E/audio.txt" -
python3 -I "$E/check_audio.py" "$D" 4 | diff -u "$E/check_audio.txt" -
```

All inputs used are checked by SHA-256. The main implementation reuses
the T-865 readers (Yevgeniy Movsesov, building on T-737) and
@yesetsissenov's T-1647 candidate search. No dependency on an unmerged
PR. A separate agent wrote the second implementation with rational
timestamps and direct B triples. It also checked the broader selection
from individual B transitions. A third pass verified the state and
window challenges. The audio check reuses the same detector, then
rebuilds the waits independently and scans from each candidate instead
of looking up peaks from each wait. This tests the join, not detector recall.

## Reading the numbers

In the main program each row in a shared cell gets the opposite panel's
fraction of that cell. Both sides therefore give the cell the same
total weight. Output shows counts before matching, number of shared
cells and retained counts, then weighted means and first minus second.
S is the short hit, H the longer hit, C circular coverage and R = H−C.
The main mix decomposition prints May minus early. The independent
program prints early minus May throughout, including its mix row.
Differences reflect that convention only. Dates present without a focus
case have zero contribution. No mean is imputed on absent support.

Expect 238 and 84 matched edges, R difference +0.147325. The screen gives
+0.094973. On 335 and 102 returns ≥4 s irrespective of neighbours, the
H difference is +0.115269. Of 54 candidate starts, at most one adds a hit
in this broader comparison and none on the focus edges. Results are
exploratory descriptions of labels. Do not treat 25 December's multiple
views of the same observations as independent evidence.

## Review follow-up

[Duration-preserving rotation](baseline.py) uses the original matched
cells and rational arc lengths. [Output](baseline.txt) gives the share
of the observed gap, the ratio of the expected ongoing gap to the
expected hit gap, and the share obtained keeping observed hit rates
but using the rotated ongoing fractions. These are 88.02%, 84.16%
and 83.23%. With the screen they are 82.77%, 81.48% and 81.85%.
This comparison was requested after the main scores were known.
