"""Run from the repository root. See plan.md for the source manifest."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import score
from censor import combined

if __name__ == '__main__':
    score.run(Path(sys.argv[1]))
    print('\nPost hoc, one censoring time per unscored wait')
    data, _ = score.panels(Path(sys.argv[1]))
    for panel in (data, [s for s in data if s.day != score.DAY]):
        all_events, by_tag = combined(panel, score.held_scores(panel))
        print('events', len(panel), 'lower bound and feasible gain')
        for title, pair in [('all events', all_events), ('restore by tag', by_tag)]:
            print(title, *(f'{v:+.8f}' for v in pair))
