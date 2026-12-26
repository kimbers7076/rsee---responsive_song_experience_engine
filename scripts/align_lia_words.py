#!/usr/bin/env python3
"""Generate a reviewable Lia word-timing candidate with OpenVPI TIFA."""

from __future__ import annotations

import argparse
import ast
import json
import re
import shutil
import subprocess
import sys
import tempfile
import unicodedata
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
DEFAULT_AUDIO = ROOT / "songs" / "Lias_Song.mp3"
DEFAULT_LYRICS = ROOT / "songs" / "Lias_Song_lyrics.md"
DEFAULT_OUTPUT = ROOT / "songs" / "Lias_Song_word_timings.candidate.json"
TIER_RE = re.compile(r"(?ms)^\s*item\s*\[(\d+)\]:\s*(.*?)(?=^\s*item\s*\[\d+\]:|\Z)")
INTERVAL_RE = re.compile(
    r"(?ms)^\s*intervals\s*\[\d+\]:\s*\n"
    r"\s*xmin\s*=\s*([+\-\d.eE]+)\s*\n"
    r"\s*xmax\s*=\s*([+\-\d.eE]+)\s*\n"
    r"\s*text\s*=\s*(\"(?:[^\"\\]|\\.)*\")\s*$"
)


class AlignmentError(ValueError):
    pass


def lyric_sections(lyrics_path: Path) -> list[dict[str, object]]:
    sections: list[dict[str, object]] = []
    current: dict[str, object] | None = None
    for line in lyrics_path.read_text(encoding="utf-8").replace("\r", "").splitlines():
        if line.startswith("## "):
            current = {"heading": line[3:], "lines": []}
            sections.append(current)
        elif line.strip() and current is not None:
            current["lines"].append(line)
    return sections


def lyric_tokens(sections: list[dict[str, object]]) -> list[str]:
    return [word for section in sections for line in section["lines"] for word in line.split()]


def normalize_word(word: str) -> str:
    word = word.casefold().replace("’", "'").replace("‘", "'")
    return "".join(char for char in word if unicodedata.category(char)[0] in {"L", "N"} or char == "'")


def parse_textgrid(textgrid_path: Path) -> list[tuple[float, float, str]]:
    content = textgrid_path.read_text(encoding="utf-8")
    for match in TIER_RE.finditer(content):
        block = match.group(2)
        name = re.search(r'^\s*name\s*=\s*"([^"]+)"\s*$', block, re.M)
        if not name or name.group(1) != "texts":
            continue
        intervals = []
        for interval in INTERVAL_RE.finditer(block):
            start, end = float(interval.group(1)), float(interval.group(2))
            label = ast.literal_eval(interval.group(3))
            if label.strip().casefold() not in {"", "sp", "sil"}:
                intervals.append((start, end, label))
        if intervals:
            return intervals
    raise AlignmentError(f"TextGrid has no non-empty semantic word tier: {textgrid_path}")


def ordered_exact_matches(source: list[str], aligned: list[str]) -> dict[int, int]:
    """Map only exact normalized words using an order-preserving LCS."""
    left = [normalize_word(word) for word in source]
    right = [normalize_word(word) for word in aligned]
    rows, columns = len(left), len(right)
    table = [[0] * (columns + 1) for _ in range(rows + 1)]
    for i in range(rows - 1, -1, -1):
        for j in range(columns - 1, -1, -1):
            if left[i] and left[i] == right[j]:
                table[i][j] = 1 + table[i + 1][j + 1]
            else:
                table[i][j] = max(table[i + 1][j], table[i][j + 1])
    matches: dict[int, int] = {}
    i = j = 0
    while i < rows and j < columns:
        if left[i] and left[i] == right[j] and table[i][j] == 1 + table[i + 1][j + 1]:
            matches[i] = j
            i += 1
            j += 1
        elif table[i][j + 1] >= table[i + 1][j]:
            j += 1
        else:
            i += 1
    return matches


def build_candidate(
    sections: list[dict[str, object]],
    intervals: list[tuple[float, float, str]],
    diagnostics: dict[str, object] | None,
    audio_duration: float,
) -> dict[str, object]:
    source = lyric_tokens(sections)
    aligned_labels = [label for _, _, label in intervals]
    matches = ordered_exact_matches(source, aligned_labels)
    interval_by_source = {source_index: intervals[aligned_index] for source_index, aligned_index in matches.items()}
    unmatched = [word for i, word in enumerate(source) if i not in matches]
    warnings = []
    if audio_duration > 60:
        warnings.append(
            "TIFA documents instability beyond about 60 seconds; this full-song run is a candidate and needs careful review."
        )
    if unmatched:
        warnings.append(f"{len(unmatched)} lyric words did not match an aligned word and have no timing.")

    lines = []
    source_index = 0
    previous_end = 0.0
    for section in sections:
        for text in section["lines"]:
            words = []
            for token in text.split():
                interval = interval_by_source.get(source_index)
                reasons = []
                if interval is None:
                    reasons.append("No exact aligned word was found")
                    start = end = None
                else:
                    start, end, _ = interval
                    if start < 0 or end <= start or end > audio_duration + 0.1:
                        reasons.append("Invalid interval or interval outside the recording")
                    if end - start > 4.0:
                        reasons.append("Unusually long word interval")
                    if start - previous_end > 2.0 and source_index > 0:
                        reasons.append("Long pause before this word; verify the vocal onset")
                    previous_end = end
                if audio_duration > 60:
                    reasons.append("Full-song context exceeds TIFA's documented stable context")
                words.append({
                    "text": token,
                    "start": start,
                    "end": end,
                    "needs_review": bool(reasons),
                    "review_reasons": reasons,
                })
                source_index += 1
            lines.append({"text": text, "section": section["heading"], "words": words})

    return {
        "version": 1,
        "alignment": {
            "tool": "OpenVPI TIFA",
            "status": "automatic candidate; unverified until every flagged interval is checked against playback",
            "diagnostics": diagnostics or {},
            "audio_duration": audio_duration,
            "matched_words": len(matches),
            "unmatched_words": unmatched,
            "warnings": warnings,
            "long_context_warning": warnings[0] if audio_duration > 60 else "",
        },
        "lines": lines,
    }


def run_tifa(audio: Path, lyrics: Path, tifa_root: Path, model: Path, python: Path) -> tuple[Path, dict[str, object] | None, float]:
    try:
        duration_probe = subprocess.run(
            ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", str(audio)],
            check=True, capture_output=True, text=True,
        )
        duration = float(duration_probe.stdout.strip())
    except (OSError, ValueError, subprocess.CalledProcessError) as exc:
        raise AlignmentError(f"Cannot read source audio duration: {exc}") from exc
    if duration >= 60:
        raise AlignmentError(
            f"Refusing a {duration:.1f}s full-recording TIFA run. TIFA's published context is about 60s; "
            "use independently anchored, overlapping chunks instead."
        )

    with tempfile.TemporaryDirectory(prefix="rsee-lia-tifa-") as temporary:
        work = Path(temporary)
        input_dir = work / "input"
        output_dir = work / "output"
        input_dir.mkdir()
        sample = input_dir / "lia.mp3"
        shutil.copyfile(audio, sample)
        transcript = "\n".join(
            line for section in lyric_sections(lyrics) for line in section["lines"]
        ) + "\n"
        sample.with_suffix(".txt").write_text(transcript, encoding="utf-8")
        command = [
            str(python), str(tifa_root / "infer.py"), str(sample),
            "--model", str(model), "--language", "en", "--output-dir", str(output_dir),
            "--stat", "--plot",
        ]
        subprocess.run(command, cwd=tifa_root, check=True)
        textgrid_path = output_dir / "lia.TextGrid"
        if not textgrid_path.is_file():
            candidates = list(output_dir.rglob("*.TextGrid"))
            if not candidates:
                raise AlignmentError("TIFA completed without a TextGrid output")
            textgrid_path = candidates[0]
        diagnostics_path = next(iter(output_dir.rglob("diagnosis.json")), None)
        diagnostics = None
        if diagnostics_path:
            records = json.loads(diagnostics_path.read_text(encoding="utf-8"))
            diagnostics = records[0] if isinstance(records, list) and records else records
        # Copy the candidate file before TemporaryDirectory removes TIFA's output.
        descriptor, saved_path = tempfile.mkstemp(prefix="rsee-lia-tifa-grid-", suffix=".TextGrid")
        import os
        os.close(descriptor)
        saved_grid = Path(saved_path)
        shutil.copyfile(textgrid_path, saved_grid)
        return saved_grid, diagnostics, duration


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--audio", type=Path, default=DEFAULT_AUDIO)
    parser.add_argument("--lyrics", type=Path, default=DEFAULT_LYRICS)
    parser.add_argument("--textgrid", type=Path, help="Convert an existing TIFA TextGrid candidate")
    parser.add_argument("--diagnostics", type=Path, help="Optional TIFA diagnosis.json")
    parser.add_argument("--tifa-root", type=Path, help="Local OpenVPI/TIFA checkout")
    parser.add_argument("--model", type=Path, help="Local TIFA English model.pt")
    parser.add_argument("--python", type=Path, default=Path(sys.executable), help="Python in the TIFA environment")
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    args = parser.parse_args(argv)

    if args.textgrid:
        grid_path = args.textgrid
        duration = float(subprocess.run(
            ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", str(args.audio)],
            check=True, capture_output=True, text=True,
        ).stdout.strip())
        diagnostics = json.loads(args.diagnostics.read_text(encoding="utf-8")) if args.diagnostics else None
        if isinstance(diagnostics, list):
            diagnostics = diagnostics[0] if diagnostics else None
    else:
        if not args.tifa_root or not args.model:
            parser.error("provide --textgrid, or both --tifa-root and --model")
        grid_path, diagnostics, duration = run_tifa(args.audio, args.lyrics, args.tifa_root, args.model, args.python)

    candidate = build_candidate(lyric_sections(args.lyrics), parse_textgrid(grid_path), diagnostics, duration)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(candidate, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote automatic candidate: {args.output}")
    print(f"Matched {candidate['alignment']['matched_words']} of {len(lyric_tokens(lyric_sections(args.lyrics)))} lyric words")
    for warning in candidate["alignment"]["warnings"]:
        print(f"WARNING: {warning}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (AlignmentError, OSError, subprocess.CalledProcessError) as exc:
        print(f"Lia alignment failed: {exc}", file=sys.stderr)
        raise SystemExit(2)
