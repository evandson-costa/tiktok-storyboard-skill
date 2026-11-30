"""
ffmpeg_helpers.py
-----------------
Utilitários compartilhados de ffmpeg/ffprobe usados por trim_silences.py e validate_mp4.py.
"""

import re
import json
import subprocess


def run(cmd, **kw):
    return subprocess.run(cmd, capture_output=True, text=True, **kw)


def probe_duration(path):
    """Retorna duração em segundos do arquivo de áudio/vídeo."""
    r = run(["ffprobe", "-v", "error",
             "-show_entries", "format=duration",
             "-of", "json", str(path)])
    if r.returncode != 0:
        return 0.0
    return float(json.loads(r.stdout)["format"]["duration"])


def detect_silences(path, threshold="-35dB", min_duration=0.35):
    """
    Roda silencedetect e retorna lista de dicts {start, end, duration}.

    threshold:    nível de ruído, ex.: "-35dB"
    min_duration: duração mínima de silêncio a detectar (segundos)
    """
    r = run(["ffmpeg", "-y", "-i", str(path),
             "-af", f"silencedetect=n={threshold}:d={min_duration}",
             "-f", "null", "-"])
    combined = r.stderr + r.stdout
    intervals = []
    start = None
    for line in combined.splitlines():
        m = re.search(r"silence_start:\s*([\d.]+)", line)
        if m:
            start = float(m.group(1))
        m = re.search(r"silence_end:\s*([\d.]+)\s*\|\s*silence_duration:\s*([\d.]+)", line)
        if m and start is not None:
            end = float(m.group(1))
            dur = float(m.group(2))
            intervals.append({"start": start, "end": end, "duration": dur})
            start = None
    return intervals
