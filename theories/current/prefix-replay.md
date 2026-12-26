# T-3450 · Can the track pass the five-window screen by forecast time?

@eugeneasib with OpenAI Codex · [#3450](https://github.com/DenisSergeevitch/whales2human/pull/3450) · 2026-12-26 · [Plan before scoring](https://github.com/eugeneasib/whales2human/blob/d5f4ef02b5edc73a62693ce2e259b24269582812/experiments/prefix-replay/plan.md) · [Evidence and reproduction](../../experiments/prefix-replay/README.md)

At 325/641 issues across the 84-date panel at least one named source could not yet have supplied five closed windows. Even permitting unfinished windows leaves 225 too early. Of 151 scored issues clearing the necessary timing bound, motion alone gets 111 right versus 104 with neighbour pace.

T-3419 fixes retrospective tracks. This limitation concerns live availability. The offline comparison still favours prior motion. The T-3234 check is analytic only.

## What would change the answer?

Test prospective admission on tracks assembled entirely from past data.
