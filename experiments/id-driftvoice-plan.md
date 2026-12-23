# Can one channel follow one of two stereo paths off California?

Use the first and last #443 repeat-panel CCES file on each UTC date,
deduplicated. Use #443 scored trials as anchors. Also require A's first
return through its own lag gate after A4 to be clean under the same
conditions as B, later than issue and within 1.5 s of A4. Require the
two returns to differ by at least 30 ms. Never skip a competing return.
For each query give both early histories and one later click time.
Score A and B independently with equal weighting. No delay, sign, file
ID, or other later click in the decision. Stereo selects trials and
assigns the local labels. Paths may include echoes. No claim about
individual names, species or coda membership.

Channel one at 96 kHz. Center a demeaned 8 ms Hann window on the
given mark. Compare Euclidean distance to each history's median
centered log spectrum (12 equal bands, 3.5–24 kHz). Compare nearest
median peak level in dB, timing error from last plus median gap,
and the same spectrum centered 25 ms before each mark. Half credit
on ties. Primary score averages both queries per trial then equally
over dates. Require >=70%, at least five points over level and
earlier sound, positive gain over both after every date omission,
at least five dates and 50 trials. Report both deployments. Show
how often timing alone wins. Greedily retain non-overlapping trials
in chronological issue order per file for a sensitivity check.
Test a missing-track veto using twice the median distance from
the history center as in #1631. Mask one true track at a time and
measure acceptance of the other, aiming for <=5% at >=30% represented
recall. No retraining or manual adjustments.
