# Can two accurate reviews hide the same missed signal?

28 December 2026 · Performed by: @weals-theater with OpenAI Codex

## Decision before scoring

Use audited insertions in real stereo backgrounds to test the
**conditional** error requirement in
[#4421](https://github.com/DenisSergeevitch/whales2human/pull/4421).
A reviewer gets a schedule of five short pulses to check. The truth
is whether we added that waveform. On a sham we add nothing.
A sham may already contain genuine whale sound. This truth is
independent of detector decisions and says nothing about a verified
empty natural gap. There is no identified caller, receiver, listener
response or prospective behavioral prediction. No playback.

I predict that in the fixed 90% loud, 10% weak mixture below, on the
two original unsaturated scores in their primary order,

* each fixed decision has at most 20% error **in each truth class**,
* the second exceeds 20% misses on plants after a first miss, and
* even allowing a randomized rule to see both counts before giving
  either answer cannot keep the two errors at or below 20% for each
  truth and each reached previous answer.

All three requirements must hold. An unreached history gives no
positive evidence of failure. Report separately whether the same
combination occurs at any *single* tested strength. A failure only
under pooling would point to heterogeneous visibility. Do not select
an amplitude to replace the primary decision. No inference on a
population from this exact finite replay.

I expect a more difficult second review after a failed first review
because both methods can lose a barely visible addition. In a toy
limit one tenth of the plants could look identical to sham, while
the rest are obvious. Returning two negatives must then occur on at
least 64% of shams and hence at least 6.4% of plants. The allowed
plant probability is only 4%. I know this obstruction in advance.
Its presence in these counters on these backgrounds has not been
computed. I checked the file inventory, dimensions and digest only.

## Inputs and nearest work

Use [S07](../../SOURCES.md#s07-wham-clips), the complete set of 219
120 kHz, stereo, 16-bit PCM WAVs from the
[DSWP release](https://huggingface.co/datasets/orrp/DSWP/tree/a2e5d6dd02fc60343e1288c33314e14e8b7aa5be).
Keep them outside the repository. SHA-256 of concatenated original
files in numeric filename order is
`6fe865ff380017cb0ac26f2708d40deb67cfebbde7217ce2f760c54540f6417e`.
The [dataset card](https://huggingface.co/datasets/orrp/DSWP)
specifies [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
Credit the Dominica Sperm Whale Project for collection and
Orr Paradise, Pranav Muralikrishnan, Liangyuan Chen, Hugo Flores
García, Bryan Pardo, Roee Diamant, David F. Gruber, Shane Gero and
Shafi Goldwasser, [Towards A Translative Model of Sperm Whale
Vocalization](https://arxiv.org/abs/2512.02206), NeurIPS 2025.
Use only local cropping and synthetic additions. Publish code and
aggregate results without sound, clip identifiers or per-file values.

The clips may overlap. [#748](../../theories/current/caller-audio.md)
places almost all of them on one previously used tag day, with
uncertainty about the joins. Use no join, role or date to score.
Treat the set as a **single reused panel**. No training, reserved
split, independent recording or biological replication. Losing the
panel leaves no test. [Known faults](../../tools/known-faults.md)
include unreliable clip labels and saturation. Check a second
arithmetic variant with saturation.

[#1106](../../theories/current/coda-1106.md) reported no recovered
injected neighbors in nine attempts.
[#3235](https://github.com/DenisSergeevitch/whales2human/pull/3235)
tested weak terminal clicks. [#4440](https://github.com/DenisSergeevitch/whales2human/pull/4440)
has no placed strict shared-erasure control on another recording.
Here the timing of the challenge is known and every score is defined.
The new question concerns the best possible joint use of two small
scores after earlier answers.

## Exact finite challenge

1. Take the first second of every clip with channels numbered 0, 1.
   Use all 32 phases $j=0,\ldots,31$. The first scheduled sample is
   $18000+1536j$ in channel 0, three samples later in channel 1.
   Subsequent intervals are 73, 109, 91 and 117 ms (120 samples/ms).
   At each scheduled sample consider 60 consecutive samples including
   the start. Use separate copies for each phase. Background clip
   and phase are independently uniform in each class. Include every
   case, including ties and flat regions. Neither reviewer receives
   the clip index, level, truth or clean reference.
2. Build an integer shape by repeating the vector
   `[0,5,9,10,9,5,0,-5,-9,-10,-9,-5]` five times, multiplying the
   repeats by 1, 3, 5, 3 and 1 respectively. At each of the five
   slots in both channels add this shape times the chosen peak
   amplitude divided by 50, rounding to nearest integer with half
   away from zero. Keep integer sums without saturation. Repeat
   clipping each sum to [−32768,32767]. Use all powers of two from
   1 through 16384 in original sample units. The primary plant law
   gives weight 9/10 to 8192 and 1/10 to 1. This deliberately broad
   contrast is a stress case. It represents no measured distribution
   of whale sound. Shams always have amplitude zero.
3. Two procedures examine only their own channel. **Energy** is the
   sum of squares in a 60-sample slot. **Template** is the absolute
   value of its dot product with the original integer shape. For
   each procedure and channel use the first 200 consecutive,
   nonoverlapping 60-sample windows from sample zero as the reference.
   A slot passes if its statistic **exceeds** the 198th smallest
   reference statistic (one-based). Report the number of passing
   slots, 0 to 5. A fixed positive decision means at least three.
   Primary pair is energy on channel 0 then template on channel 1.
   Repeat with channels exchanged, and with the order of reviewers
   reversed for both channel assignments. No parameter tuning.
4. For each law count false positives and false negatives, then
   split the second errors by the first decision given the truth.
   Distinguish an empty conditioning event. Report joint error
   probabilities. For the primary mixture compare the actual
   joint law with three counterfactuals using the same two marginal
   methods. Redraw only the level independently for the second
   reviewer, redraw only the clip and phase together, or redraw
   both. In each case keep the same truth. Use exact products.
   Redrawing a plant or background is a mathematical control, with
   no implication that another review of the same recording can do it.

## Information check

For each class let P0 and P1 be the laws of the **pair of integer
counts**, with no side information. Allow arbitrary randomization
independent of the truth, even with access to both counts at once.
If each answer can have error at most $e=1/5$ given its truth class
and previous answer, two positive answers have probability at least
$(1-e)^2$ under plants and at most $e^2$ under shams. Two negatives
have the opposite requirement. Find the largest true probability at
false probability at most $e^2$ by sorting likelihood ratios, allowing
a fractional last bin. Test both directions. Failure in either one
is conclusive for these counts. Check independently, including ties.
Attempt the converse by assigning disjoint top and bottom bins under
the sum of the two laws and balancing their probability differences.
I have the construction in mind before the replay. Give the proof
or retain only the necessary condition.

The comparison is in the spirit of D. Blackwell,
[Equivalent Comparisons of Experiments](https://doi.org/10.1214/aoms/1177729032)
(1953). Derive all bounds here. No paper data, text or software used.
Report the criterion and fixed errors separately. A pass at the level
of the binary class averaged over this schedule could still fail for
a particular clip, level, longer history or real missed coda.
Uncompressed waveforms and a stronger instrument can supply information
these two counters discarded.
