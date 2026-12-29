# Buzz time at search onset

Does the fraction of completed marked time spent buzzing in the previous minute improve prediction of the same whale's next mode at an archived regular-click train onset? [T-2472](s299r-search-to-buzz.md) used completed train summaries; [#3056](https://github.com/DenisSergeevitch/whales2human/pull/3056) audited their warning time.

On 464 starts the added share raised equal-date log loss from 0.546196 to 0.554934 nats. The one-predecessor comparison on 2,232 starts also worsened, from 0.532202 to 0.532479. Independent reconstruction checked 7,269 candidates and 3,160 predictions. Only 20/500 and 24/500 planted +10-point contrasts cleared the respective decision rules. The effect remains unresolved.

The archived onset and interpolated position are not verified real-time inputs. Seek independent dates with measured onset latency, causal position fixes and continuous motion. See the [frozen plan](../../experiments/recheck-s299r-prior-buzz-duty-share-next-mode-at-search-onset/plan.md) and [analysis and replay](../../experiments/recheck-s299r-prior-buzz-duty-share-next-mode-at-search-onset/README.md).
