"""Check a folder of audio files against delivery specs.

Usage:  python audio_qc.py FOLDER
"""
import csv
import sys
from pathlib import Path

import numpy as np
import pyloudnorm as pyln
import soundfile as sf

# Your delivery spec. Change these to suit the job.
SAMPLE_RATE = 48000
SUBTYPE = "PCM_24"          # 24-bit
TARGET_LUFS = -23.0         # EBU R128 programme loudness
LUFS_TOLERANCE = 1.0
MAX_PEAK_DBFS = -1.0        # sample peak, not true peak


def check_file(path):
    """Return (measurements, list of problems) for one file."""
    info = sf.info(str(path))
    audio, rate = sf.read(str(path), always_2d=True)
    problems = []

    if rate != SAMPLE_RATE:
        problems.append(f"sample rate {rate}")
    if info.subtype != SUBTYPE:
        problems.append(f"format {info.subtype}")

    peak = float(np.max(np.abs(audio))) if len(audio) else 0.0
    peak_db = 20 * np.log10(peak) if peak > 0 else float("-inf")
    if peak_db > MAX_PEAK_DBFS:
        problems.append(f"peak {peak_db:.1f} dBFS")

    lufs = None
    if peak == 0:
        problems.append("silent or empty")
    elif len(audio) < rate * 0.4:   # loudness needs at least 400 ms
        problems.append("too short to measure loudness")
    else:
        lufs = pyln.Meter(rate).integrated_loudness(audio)
        if abs(lufs - TARGET_LUFS) > LUFS_TOLERANCE:
            problems.append(f"loudness {lufs:.1f} LUFS")

    measurements = {
        "file": path.name,
        "seconds": round(len(audio) / rate, 2),
        "peak_dbfs": round(float(peak_db), 2),
        "lufs": None if lufs is None else round(float(lufs), 2),
    }
    return measurements, problems


def main():
    if len(sys.argv) != 2 or not Path(sys.argv[1]).is_dir():
        sys.exit("Usage: python audio_qc.py FOLDER")

    files = sorted(p for p in Path(sys.argv[1]).iterdir()
                   if p.suffix.lower() in {".wav", ".flac", ".aif", ".aiff"})
    if not files:
        sys.exit("No audio files found.")

    rows, failed = [], 0
    for path in files:
        try:
            row, problems = check_file(path)
        except Exception as error:      # one bad file shouldn't stop the run
            row, problems = {"file": path.name}, [f"unreadable: {error}"]
        row["result"] = "FAIL" if problems else "PASS"
        row["problems"] = "; ".join(problems)
        rows.append(row)
        failed += bool(problems)
        print(f"{row['result']}  {path.name}  {row['problems']}")

    with open("qc_report.csv", "w", newline="", encoding="utf-8") as f:
        fields = ["file", "result", "problems", "seconds", "peak_dbfs", "lufs"]
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)

    print(f"\n{len(files) - failed} passed, {failed} failed. Saved qc_report.csv")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
