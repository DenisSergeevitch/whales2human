# Correction to the history window

2026-12-21 · T02 · before fitting any forecast

I misread the [earlier count in #794](https://github.com/DenisSergeevitch/whales2human/blob/b4bf618d20cfc22e0d63b97ac3d2ccfb04ea0859/experiments/marked_grid.py#L205) as 8 times the 200 ms step. It is 8 times a **second**. The [reference plan](https://github.com/DenisSergeevitch/whales2human/blob/b4bf618d20cfc22e0d63b97ac3d2ccfb04ea0859/experiments/marked-grid-plan.md#L67-L70) agrees. Use older ages [.8,8) in both the original and the estimated histories. Check the first 8 seconds of section coverage, too. The initially planned [.8,1.6) version survives as a shorter history sensitivity. Retain the original plan, reader and initial support counts in history.

The training cut was .608928–.609934 s. The unchanged target cue had no switches on 4,235 later S19A clocks or May 23, with 12 removed on May 20, all negative. The first count run showed no later S19A differences using the **shorter** history. This does not establish equality under the correct history. No original, altered or refitted probability scores have been computed yet. All other comparisons and decision criteria stay fixed.
