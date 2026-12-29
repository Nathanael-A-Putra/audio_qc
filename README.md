# Audio QC

A small Python script that checks a folder of audio files against a delivery spec and saves a CSV report.

## What it checks

| Check | Default requirement |
|---|---|
| Sample rate | 48,000 Hz |
| Format | 24-bit PCM |
| Sample peak (not true peak) | No higher than -1 dBFS |
| Integrated loudness | -23 LUFS, ±1 |

It also flags silent, too-short and unreadable files. It reads `.wav`, `.flac`, `.aif` and `.aiff` files in the chosen folder, not in subfolders.

## Install

Requires Python 3.

    pip install numpy soundfile pyloudnorm

## Run

    python audio_qc.py path/to/folder

On Mac, use `python3` (and `python3 -m pip`). On Windows, you can use `py` (and `py -m pip`).

## Output

Each file is printed as PASS or FAIL with its problems. `qc_report.csv` is saved in the folder you run the command from, replacing any earlier report.

The script exits with code 0 if every file passes, and 1 if any file fails.

## Change the spec

Edit the values at the top of `audio_qc.py`: `SAMPLE_RATE`, `SUBTYPE`, `TARGET_LUFS`, `LUFS_TOLERANCE` and `MAX_PEAK_DBFS`.

## Note

The first version was written with AI assistance. I’m extending it as I learn Python.
