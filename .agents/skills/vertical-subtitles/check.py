"""Measure SRT timing and readability against one prepared vertical episode."""
import argparse
import json
from pathlib import Path
import re
import subprocess
import sys

import pysubs2

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
from publish import load_post, probe


def review(path, duration_ms):
    source = path.read_text(encoding="utf-8-sig")
    track = pysubs2.SSAFile.from_string(source, format_="srt")
    count = len(re.findall(r"(?m)^\s*\d+\s*\n[^\n]*-->[^\n]*$", source))
    if not track or count != len(track):
        raise ValueError(f"{path.name}: check SRT sequence numbers and time ranges.")
    previous_end = 0
    speeds = []
    max_lines = max_width = 0
    for index, cue in enumerate(track, start=1):
        if not previous_end <= cue.start < cue.end <= duration_ms:
            raise ValueError(f"{path.name}: cue {index} overlaps or falls outside the video.")
        lines = cue.plaintext.splitlines()
        if not lines or not all(line.strip() for line in lines):
            raise ValueError(f"{path.name}: cue {index} has empty text.")
        previous_end = cue.end
        max_lines = max(max_lines, len(lines))
        max_width = max(max_width, max(map(len, lines)))
        text = " ".join(lines)
        speeds.append({"cue": index, "start_ms": cue.start, "end_ms": cue.end,
                       "characters_per_second": round(len(text) * 1000 / cue.duration, 2), "text": text})
    speeds.sort(key=lambda row: row["characters_per_second"], reverse=True)
    return {"file": path.name, "cues": len(track), "max_lines": max_lines,
            "longest_line_characters": max_width, "fastest_cues": speeds[:3]}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("manifest", type=Path)
    cli.add_argument("subtitles", nargs="+", type=Path)
    args = cli.parse_args()
    try:
        manifest, video, digest = load_post(args.manifest)
        metadata = probe(video, manifest["instagram"].get("thumb_offset_ms", 0))
        duration_ms = round(metadata["seconds"] * 1000)
        tracks = [review(path, duration_ms) for path in args.subtitles]
    except (OSError, ValueError, KeyError, subprocess.CalledProcessError) as exc:
        cli.exit(1, str(exc) + "\n")
    print(json.dumps({"video_sha256": digest, "duration_ms": duration_ms, "tracks": tracks}, indent=2))


if __name__ == "__main__":
    main()
