"""Rebuild only relative positions and depths. No audio needed for this step."""
from hashlib import sha256
from pathlib import Path
import struct
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from score import BUOYS, F, inputs

PINS = {
    "2023-12-24--23-05-40": "fbd38b56d9587022f0976fa65a6e40e67361cd5ab0aeb723a9dfa2f4185123af",
    "2024-01-02--18-17-17": "4db2fb44f9c436c489a9457890a0e7178589313009a4c0beafca5c124ec11b3d",
    "2024-01-04--17-32-53": "71583bbe186b9085e0658c490379927eda4d20c49e6657d62bced378922180e1",
    "2024-01-04--20-55-35": "d7a7b90e3295e07d74d4146934344a7eecfac9f81a5911b5c0be966a673f7cb9",
    "2024-01-11--08-00-48": "403058329075f5789fc6203a1370e55d5db23ab8b22eac96429aa50089736a46",
}
AXES = struct.Struct("<12d")


def track(folder,name,connection):
    cache = folder/(name+".f64")
    if connection is None and cache.exists() and not (folder/name).exists():
        payload = cache.read_bytes()
    else:
        import h5py
        import numpy as np

        if connection is None:
            source = folder/name
        else:
            from s09_3of4_pace import KeepAliveHDF5
            source = KeepAliveHDF5(connection,name)
        with h5py.File(source,"r") as h:
            xyz = [h[f"recorders/Rec-{s}/track/{a}"][:] for s in BUOYS for a in "xyz"]
            n = min(map(len, xyz))
            payload = np.column_stack([v[:n] for v in xyz]).astype("<f8").tobytes()
    if sha256(payload).hexdigest() != PINS[name[:20]]:
        raise ValueError(name)
    return payload


def read_second(data, sec):
    if sec < 0:
        raise ValueError(sec)
    xyz = AXES.unpack_from(data, sec*AXES.size)
    return {s:(x,y,abs(z)) for s,x,y,z in zip(BUOYS,xyz[::3],xyz[1::3],xyz[2::3])}


def build(folder,out,connection):
    pairs, stations, _ = inputs()
    panel = [p for p in pairs if p.reference()]
    data = {fn:track(folder,fn,connection) for fn in sorted({p.group[3] for p in panel})}
    verified = 0
    for k,rows in stations.items():
        if k[3] in data:
            for sec,xyz in rows:
                actual = read_second(data[k[3]],int(k[4])+int(sec))
                if any(actual[i] != tuple(map(float,xyz[i])) for i in BUOYS):
                    raise ValueError((k,sec))
                verified += 1
    print("matched T-1469 snapshots",verified)
    fields = [f"{i}_{a}{row}_mm" for row in (1,2) for i in BUOYS for a in "xyh"]
    print("table","first","second",*fields,sep="\t",file=out)
    for p in panel:
        coords = []
        for marks in p.arrivals_us:
            for i in BUOYS:
                sec = int(p.group[4]) + round(F(marks[i],10**6))
                xyz = read_second(data[p.group[3]],sec)[i]
                coords.append(tuple(round(t*1000) for t in xyz))
        x0,y0,_ = coords[0]
        values = [v for x,y,h in coords for v in (x-x0,y-y0,h)]
        print(p.group[0], *p.lines, *values, sep="\t",file=out)


if __name__ == "__main__":
    folder,dest = map(Path,sys.argv[1:])
    dest.mkdir(parents=True,exist_ok=True)
    connection = None
    if sys.argv[1]=="--remote":
        sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
        from s09_3of4_pace import KeepAliveConn
        connection = KeepAliveConn()
    try:
        with (dest/"station-mm.tsv").open("w",encoding="utf8",newline="\n") as output:
            build(folder,output,connection)
    finally:
        if connection is not None:
            connection.close()
