"""Recreate the two cases from the acoustic files and pinned T-4935 code."""
from pathlib import Path
from datetime import datetime
import sys
import hashlib
import json

PINS = {'lags.py': 'ef97255d57d070f1a81662bfceb73bf2de507e1304b23aa8ea65067217c40e1e', 'panel.py': '56570b51d6dab6583a31c539c0c27578b7947c0c98544cb4b0f90b96459f4323'}


def extract(folder, previous, heading, audio):
    for name, h in PINS.items():
        if hashlib.sha256((Path(folder)/name).read_bytes()).hexdigest() != h:
            raise ValueError("Use original T-4935 "+name)
    sys.path.insert(0, str(Path(folder).resolve()))
    import panel
    from lags import measure
    cases, _ = panel.prepare(previous, heading, audio)
    sensors = cases[1]["sites"]
    out = {"instruments": [{k:s[k] for k in ("device","stamp","matrix","mm")}
                           for s in sensors]}
    dt = [datetime.strptime(v["stamp"],"%Y%m%dT%H%M%SZ") for v in sensors]
    out["epoch"] = int((dt[1]-dt[0]).total_seconds())
    for n in (1,3):
        r = cases[n]
        m = measure(r, audio)
        obs = []
        for i,site in enumerate(r["sites"]):
            for k,v in out["instruments"][i].items():
                assert site[k] == v
            group = []
            for j,peak in enumerate(m[i]["pulses"]):
                assert not peak["reason"] and len(peak["best"]) == 3
                t = int(site["ticks"][j])
                group.append(dict(mark=[t,t+int(peak["shift"])], peaks=peak["best"]))
            obs.append(group)
        out[str(n)] = obs
    return out


if __name__ == "__main__":
    observed = extract(*sys.argv[1:5])
    text = json.dumps(observed, indent=1)+"\n"
    if len(sys.argv) == 6 and sys.argv[5] == "--print":
        print(text, end="")
    else:
        assert observed == json.loads(Path(__file__).with_name("readings.json").read_text())
        print("Same clocks, positions, 16 picks and 72 lags")
