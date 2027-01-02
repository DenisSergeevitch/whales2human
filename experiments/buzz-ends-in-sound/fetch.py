"""Cuts the pieces of series.csv out of the public ADEON recordings. Usage: python3 fetch.py OUT [recording ...]     (needs curl and ffmpeg)
A recording is a FLAC file of 10 to 35 MB with four channels, 16 kHz, 24 bit. It is deleted after cutting."""
import csv, os, subprocess, sys, wave
from pathlib import Path
SITE = {"Blake Escarpment": "ble", "Savannah Deep": "sav"}
URL = "https://storage.googleapis.com/noaa-passive-bioacoustic/adeon/audio/{0}/adeon_{0}_{1}.1-2-3-4.16/audio/{2}.flac"
out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True); rows = list(csv.DictReader(open(Path(__file__).with_name("series.csv"))))
for rec in sorted({r["recording"] for r in rows}):
    if len(sys.argv) > 2 and rec not in sys.argv[2:]: continue
    need = [r for r in rows if r["recording"] == rec and not (out / f"{r['id']}.wav").exists()]
    if not need: continue
    flac, raw = out / "now.flac", out / "now.raw"; subprocess.run(["curl", "-sS", "--fail", "--retry", "5", "-o", flac, URL.format(SITE[need[0]["station"]], rec.split(".")[0].lower(), rec)], check=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", flac, "-f", "s24le", "-acodec", "pcm_s24le", raw], check=True)
    with open(raw, "rb") as f:
        for r in need:
            f.seek(int(r["first_sample"]) * 12); w = wave.open(str(out / f"{r['id']}.wav"), "wb"); w.setnchannels(4); w.setsampwidth(3); w.setframerate(16000); w.writeframes(f.read(int(r["samples"]) * 12)); w.close()
    flac.unlink(); raw.unlink(); print(rec, len(need), "pieces", flush=True)
