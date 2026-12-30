"""Cross-check a JSON report from extras.py, including negative controls."""
import json
from pathlib import Path
import sys
from math import isclose


def check(report):
    assert report and set(report) <= {'nv','rescue','history'}
    if 'nv' in report:
        for tag, expected, bounds in [
            ('N',(2154,780,2578,109,525,497,479,102,669),(.11404444444444,-.21086611111111,.246,.107)),
            ('V',(2235,963,2682,308,244,456,717,250,778),(.10453333333333,-.202155,.25162465277778,.079121875))]:
            data = report['nv'][tag]
            full, mix = data['all']['total'], data['all']['mix']
            def count(policy):
                t = data[policy]['mix']['SR']
                bg, target = t['background'],t['target']
                return sum(bg[i]+target[i] for i in range(9) if i%3!=2), sum(bg[1::3]+target[0::3])
            assert (full['SX']['target'][0],full['SR']['target'][0],full['SX']['background'][4],
                    full['SR']['background'][4],mix['SX']['target'][0],mix['SR']['target'][0],
                    *count('global80'),count('within80')[1]) == expected
            assert count('within80')[0] == 2000
            for key, edge in zip(('joint_miss_reduction','joint_false_increase','gain80','gain_mix80'), bounds):
                assert isclose(data['bootstrap'][key]['bound'],edge,abs_tol=1e-12)
    if 'rescue' in report:
        for tag, expected, lower in [('N',(1199,1030,736,738,1317),141/3000),
                                     ('V',(557,458,297,332,608),73/3000)]:
            data = report['rescue'][tag]
            regular = data['normal']
            a, weak = regular['all'], regular['weak']
            assert a['accepted_old'] == a['accepted_new']
            assert a['old_miss']-a['new_miss'] == a['old_fp']-a['new_fp']
            assert (a['old_miss'],a['new_miss'],weak['old_miss'],weak['new_miss'],
                    data['flipped']['all']['new_miss']) == expected
            assert isclose(regular['bootstrap']['lower'],lower,abs_tol=1e-12)
        assert report['rescue']['pooled']['normal']['all']['new_miss'] == 1461
    if 'history' in report:
        for tag, error, misses, edge in [('Q',580,275,.3465),('W',743,333,.305)]:
            data = report['history'][tag]
            assert isclose(data['summary']['lower_gain'], edge, abs_tol=1e-12)
            table = data['tn_fp_fn_tp']
            assert table['H_all']['combined'][2] == misses
            assert sum(table['H_all']['total'][1:3]) == error
            for k in 'SXR':
                assert sum(table[k+'_all']['total'][1:3]) == 2000
                assert sum(table[k+'_global80']['total'][1:3]) == 1600


if __name__ == '__main__':
    if not __debug__ or len(sys.argv) != 2:
        raise SystemExit('Run python3 -IB check_extras.py FILE.json')
    result = json.loads(Path(sys.argv[1]).read_text(encoding='utf-8'))
    check(result)
    print('Synthetic result checks passed:', ', '.join(sorted(result)))
