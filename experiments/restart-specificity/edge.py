"""Secondary diagnostic. Never use a previous time's sign for a prediction."""
from fractions import Fraction
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from specificity import parent


def compute(raw):
    source, _ = parent.load_sources(raw)
    train = [r for g in ('182','186','259')
             for r in parent.collect_group(source,g,0)['scored']]
    grid = {}
    for ms in range(15000,15101):
        rows = parent.collect_group(source,'241',Fraction(ms,1000))['scored']
        ev = parent.score_rows(rows,train)
        score = parent.weighted_losses(ev)
        grid[ms] = score['C']-score['F'], ev
    boundary = min(ms for ms,(gain,_) in grid.items() if gain<=0)
    print('nonpositive',sum(gain<=0 for gain,_ in grid.values()),'of',len(grid))
    assert boundary>15000
    left, before = grid[boundary-1]
    right, after = grid[boundary]
    print('last positive ms',boundary-1,f'{left:+.9f}')
    print('first nonpositive ms',boundary,f'{right:+.9f}')
    old = {r['key']:r for r in before}
    same = set(old)=={r['key'] for r in after}
    print('identical keys',same,'rows',len(after))
    if not same:
        common = set(old) & {r['key'] for r in after}
        print('exit',len(old)-len(common),'entry',len(after)-len(common))
        before, after = [[r for r in rows if r['key'] in common] for rows in (before,after)]
        def gain_of(ev):
            losses = parent.weighted_losses(ev)
            return losses['C']-losses['F']
        left, right = gain_of(before), gain_of(after)
        print('intersection',len(common),'directions',len(set(r['b'] for r in after)),
              f'old {left:+.9f} new {right:+.9f}')
    for name in ('sound','a_depth_row','direction','y'):
        print('changed',name,sum(old[r['key']]['row'][name]!=r['row'][name] for r in after))
    w = parent.row_weights(after)
    assert w==parent.row_weights(before)
    gain = 0.
    for r in after:
        d = old[r['key']]['direction'] if r['sound']=='restart' else 0
        alt = parent.log_odds_update(r['p']['C'],d)
        gain += w[r['key']]*(r['losses']['C']-(alt-r['y'])**2)
    print(f'new C with previous sign {gain:+.9f}')
    print(f'total change {right-left:+.9f} sign at new C {right-gain:+.9f} remainder {gain-left:+.9f}')


if __name__ == '__main__':
    compute(Path(sys.argv[1]))
