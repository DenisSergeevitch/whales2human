"""One plain table of days and one of hours out of the MATLAB files of Baumann-Pickering and others (Zenodo 24044208)

python3 make.py FOLDER          writes days.csv and hours.csv.gz, FOLDER holds the files of the release
python3 make.py FOLDER check    makes them again and compares
python3 make.py FOLDER nights   which dolphins have more minutes in a night than on its whole date? Writes common-dolphin-nights.csv
"""

import gzip
import io
import pathlib
import sys
import zipfile

import numpy as np
import pandas as pd
import scipy.io

HERE = pathlib.Path(__file__).resolve().parent
IN = pathlib.Path(sys.argv[1])
# new name, name in the release, digits
WHALES = [
    ("sperm_whale_min", "Pm_perDay", 4),
    ("goose_beaked_min", "Zc_perDay", 4),
    ("hubbs_beaked_min", "Mc_perDay", 4),
    ("ginkgo_toothed_beaked_min", "Mg_perDay", 4),
    ("stejneger_beaked_min", "Ms_perDay", 4),
    ("kogia_min", "Kspp_perDay", 4),
    ("rissos_dolphin_min", "Gg_perDay", 4),
    ("white_sided_dolphin_min", "Lo_perDay", 4),
    ("common_dolphin_min", "UO_perDay", 4),
    ("killer_whale_min", "Oo_perDay", 4),
    ("humpback_min", "Mn_perDay", 4),
    ("blue_b_calls", "BmB_perDay", 0),
    ("blue_d_calls", "BmD_perDay", 0),
    ("fin_20hz_index", "Bp20Hz_perDay", 4),
    ("fin_40hz_hours", "Bp40Hz_perDay", 0),
]
LAYERS = ["0_50", "50_100", "150_200", "250_300", "350_400", "450_500"]
WATER = {75: "OMP/x_error_depth75_id1004.csv", 150: "OMP/x_error_depth150_id1003.csv", 301: "OMP/x_error_depth301_id1002.csv"}


def dates(datenum):
    """MATLAB counts days from year 0"""
    return pd.to_datetime(np.asarray(datenum, float).ravel() - 719529, unit="D")


def days():
    d = scipy.io.loadmat(IN / "CCE1_WBAT_HARP_daily.mat")
    t = pd.DataFrame({"date": dates(d["full_day"]).strftime("%Y-%m-%d")})
    period = np.zeros(len(t), int)
    for i, (a, z) in enumerate(d["boundaries"], 1):
        period[(d["full_day"].ravel() >= a) & (d["full_day"].ravel() <= z)] = i
    t["water_period"] = period
    for new, old, digits in WHALES:
        t[new] = np.round(d[old].ravel(), digits)
        if not digits:
            t[new] = t[new].astype(int)
    for i, name in enumerate(LAYERS):
        t[f"echo_{name}m"] = np.round(d["NASC_perDay"][:, i], 2)
    layer = pd.read_csv(IN / "MSL_night_seedWalk.csv")
    night = pd.to_datetime(layer.nightStart, format="%d-%b-%Y %H:%M:%S")
    layer.index = night.dt.strftime("%Y-%m-%d")
    assert layer.index.is_unique
    for new, old, digits in (("layer_top_m", "medianEdgeM", 1), ("layer_core_m", "medianCoreDepthM", 1), ("layer_core_echo", "medianCoreAmplitude", 2)):
        t[new] = layer[old].round(digits).reindex(t.date).to_numpy()
    depth = [int(z) for z in d["depth_ctd"].ravel()]
    for name, old, digits in (("temp", "temp_perDay", 3), ("salt", "psal_perDay", 3)):
        for i, z in enumerate(depth):
            t[f"{name}_{z}m"] = np.round(d[old][:, i], digits)
    t["oxygen_509m"] = np.round(d["O2_509_perDay"].ravel(), 2)
    t["nitrate_40m"] = np.round(d["NO3_40_perDay"].ravel(), 3)
    t["chlorophyll_41m"] = np.round(d["Chl_41_perDay"].ravel(), 3)
    with zipfile.ZipFile(IN / "OMP.zip") as z:
        for depth, name in WATER.items():
            w = pd.read_csv(io.BytesIO(z.read(name)))
            w.index = pd.to_datetime(w[["year", "month", "day"]].astype(int)).dt.strftime("%Y-%m-%d")
            w = w.reindex(t.date)
            for new, old in (("subarctic", "psuw_26.6_230"), ("equatorial", "pew_26.8_399"), ("central", "enpcw_25.8_219")):
                t[f"{new}_{depth}m"] = w[old].to_numpy()
    return t


def hours():
    d = scipy.io.loadmat(IN / "CCE1_WBAT_hourly.mat")
    v = np.round(d["NASC_All"][:, 1:11], 2)
    v[d["Sv_mean_All"][:, 1:11] == -999] = np.nan
    t = pd.DataFrame(v, columns=[f"echo_{a}_{a + 50}m" for a in range(0, 500, 50)])
    t.insert(0, "utc", dates(d["dates_All"]).round("s").strftime("%Y-%m-%d %H:%M:%S"))
    return t


def nights():
    """The release gives three dolphins for each night, too. A night lies within one date of universal time, so it cannot have more minutes than the date"""
    d = scipy.io.loadmat(IN / "CCE1_WBAT_HARP_daily.mat")
    night, end = (dates(d["night"][:, i]).strftime("%Y-%m-%d") for i in (0, 1))
    assert (night == end).all()
    for title, name in (("common dolphins", "UO"), ("Risso's dolphins", "Gg"), ("Pacific white-sided dolphins", "Lo")):
        whole = pd.Series(d[f"{name}_perDay"].ravel(), dates(d["full_day"]).strftime("%Y-%m-%d"))
        t = pd.DataFrame({"date": night, "night_min": d[f"{name}_night"].ravel()})
        t["date_min"] = whole.reindex(t.date).to_numpy()
        more = t[t.night_min > t.date_min + 1e-6]
        print(f"{title}: {len(more)} of {len(t)} nights have more minutes than the whole date")
        if name == "UO":
            more.round(4).to_csv(HERE / "common-dolphin-nights.csv", index=False, lineterminator="\n")


if __name__ == "__main__":
    if sys.argv[2:] == ["nights"]:
        sys.exit(nights())
    made = {"days.csv": days().to_csv(index=False, lineterminator="\n").encode(), "hours.csv.gz": hours().to_csv(index=False, lineterminator="\n").encode()}
    for name, text in made.items():
        if sys.argv[2:] == ["check"]:
            old = (HERE / name).read_bytes()
            assert (gzip.decompress(old) if name.endswith(".gz") else old) == text, name
            print(name, "is the same")
        else:
            (HERE / name).write_bytes(gzip.compress(text, mtime=0) if name.endswith(".gz") else text)
            print(name, len(text), "bytes")
