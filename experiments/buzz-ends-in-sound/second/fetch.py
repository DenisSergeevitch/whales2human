"""Cuts the pieces of series.csv out of the public ADEON recordings, as ../fetch.py does for the first list. Usage: python3 fetch.py OUT     (needs curl and ffmpeg; about 2.6 GB of public sound, keeps 700 MB)"""
import subprocess
import sys
import wave
from pathlib import Path

from four import HERE
from reader import rows

SITE = {"Blake Escarpment": "ble", "Savannah Deep": "sav"}
URL = "https://storage.googleapis.com/noaa-passive-bioacoustic/adeon/audio/{0}/adeon_{0}_{1}.1-2-3-4.16/audio/{2}.flac"

if __name__ == "__main__":
    out, R = Path(sys.argv[1]), rows(HERE / "series.csv")
    out.mkdir(parents=True, exist_ok=True)
    for rec in sorted({r["recording"] for r in R}):
        need = [r for r in R if r["recording"] == rec and not (out / f"{r['id']}.wav").exists()]
        if not need:
            continue
        flac, raw = out / "now.flac", out / "now.raw"
        subprocess.run(["curl", "-sS", "--fail", "--retry", "5", "-o", flac, URL.format(SITE[need[0]["station"]], rec.split(".")[0].lower(), rec)], check=True)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", flac, "-f", "s24le", "-acodec", "pcm_s24le", raw], check=True)
        with open(raw, "rb") as f:
            for r in need:
                f.seek(int(r["first_sample"]) * 12)
                w = wave.open(str(out / f"{r['id']}.wav"), "wb")
                w.setnchannels(4), w.setsampwidth(3), w.setframerate(16000)
                w.writeframes(f.read(int(r["samples"]) * 12))
                w.close()
        flac.unlink(), raw.unlink()
        print(rec, len(need), "pieces", flush=True)
