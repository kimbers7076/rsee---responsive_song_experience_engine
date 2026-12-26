#!/usr/bin/env python3
"""Validate song experience data and build the static recipient website."""

from __future__ import annotations

import argparse
import html
import json
import math
import re
import shutil
import sys
from dataclasses import dataclass
from pathlib import Path
from string import Template
from urllib.parse import quote


REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_CONFIG = REPOSITORY_ROOT / "experiences" / "songs.json"
TEMPLATE_PATH = REPOSITORY_ROOT / "templates" / "recipient.html"
SHARED_FILES = (
    Path("index.html"),
    Path("404.html"),
    Path("assets/recipient.css"),
    Path("assets/recipient.js"),
)
REQUIRED_FIELDS = {"path", "recipient_name", "song_title", "audio_file", "lyrics_file"}
OPTIONAL_FIELDS = {"subtitle", "opening_message", "closing_message", "word_timing_file"}
PATH_PATTERN = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")


class ConfigError(ValueError):
    """Raised when experience data or the files it references are invalid."""


@dataclass(frozen=True)
class Experience:
    path: str
    recipient_name: str
    song_title: str
    audio_file: Path
    lyrics_file: Path
    word_timing_file: Path | None = None
    subtitle: str = ""
    opening_message: str = ""
    closing_message: str = ""


def _required_text(value: object, field: str, number: int) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ConfigError(f"experience {number}: '{field}' must be a non-empty string")
    return value


def _optional_text(value: object, field: str, number: int) -> str:
    if value is None:
        return ""
    if not isinstance(value, str):
        raise ConfigError(f"experience {number}: '{field}' must be a string when provided")
    return value


def _source_file(value: str, field: str, number: int, root: Path, suffix: str) -> Path:
    relative = Path(value)
    if relative.is_absolute() or ".." in relative.parts or not relative.parts:
        raise ConfigError(f"experience {number}: '{field}' must be a repository-relative path")
    root = root.resolve()
    source = (root / relative).resolve()
    try:
        source.relative_to(root)
    except ValueError as exc:
        raise ConfigError(f"experience {number}: '{field}' must stay inside the repository") from exc
    if source.suffix.lower() != suffix:
        raise ConfigError(f"experience {number}: '{field}' must refer to a {suffix} file")
    if not source.is_file():
        raise ConfigError(f"experience {number}: '{field}' file does not exist: {value}")
    if field == "lyrics_file":
        try:
            source.read_text(encoding="utf-8")
        except UnicodeDecodeError as exc:
            raise ConfigError(f"experience {number}: '{field}' must be UTF-8 text: {value}") from exc
    return source


def validate_config(data: object, repository_root: Path) -> list[Experience]:
    """Return validated experience records or raise ConfigError."""
    if not isinstance(data, dict) or set(data) != {"experiences"}:
        raise ConfigError("configuration must be an object with only an 'experiences' array")
    records = data["experiences"]
    if not isinstance(records, list) or not records:
        raise ConfigError("'experiences' must be a non-empty array")

    experiences: list[Experience] = []
    seen_paths: set[str] = set()
    asset_names: dict[str, Path] = {}
    for number, record in enumerate(records, start=1):
        if not isinstance(record, dict):
            raise ConfigError(f"experience {number}: each entry must be an object")
        unknown = set(record) - REQUIRED_FIELDS - OPTIONAL_FIELDS
        missing = REQUIRED_FIELDS - set(record)
        if unknown:
            raise ConfigError(f"experience {number}: unknown fields: {', '.join(sorted(unknown))}")
        if missing:
            raise ConfigError(f"experience {number}: missing fields: {', '.join(sorted(missing))}")

        route = _required_text(record["path"], "path", number)
        if not PATH_PATTERN.fullmatch(route):
            raise ConfigError(f"experience {number}: 'path' must be lowercase letters/numbers separated by single hyphens")
        normalized_route = route.casefold()
        if normalized_route in seen_paths:
            raise ConfigError(f"experience {number}: duplicate recipient path: {route}")
        seen_paths.add(normalized_route)

        recipient = _required_text(record["recipient_name"], "recipient_name", number)
        title = _required_text(record["song_title"], "song_title", number)
        audio_value = _required_text(record["audio_file"], "audio_file", number)
        lyrics_value = _required_text(record["lyrics_file"], "lyrics_file", number)
        audio = _source_file(audio_value, "audio_file", number, repository_root, ".mp3")
        lyrics = _source_file(lyrics_value, "lyrics_file", number, repository_root, ".md")
        timing_value = record.get("word_timing_file")
        timing_file = None
        if timing_value is not None:
            if route != "lia":
                raise ConfigError(f"experience {number}: word-level timing is currently supported only for Lia")
            timing_value = _required_text(timing_value, "word_timing_file", number)
            timing_file = _source_file(timing_value, "word_timing_file", number, repository_root, ".json")
            validate_word_timing_file(timing_file, lyrics)

        sources = (audio, lyrics, *((timing_file,) if timing_file else ()))
        for source in sources:
            previous = asset_names.setdefault(source.name.casefold(), source)
            if previous != source:
                raise ConfigError(
                    f"experience {number}: asset basename collision in generated songs directory: {source.name}"
                )

        experiences.append(
            Experience(
                path=route,
                recipient_name=recipient,
                song_title=title,
                audio_file=audio,
                lyrics_file=lyrics,
                word_timing_file=timing_file,
                subtitle=_optional_text(record.get("subtitle"), "subtitle", number),
                opening_message=_optional_text(record.get("opening_message"), "opening_message", number),
                closing_message=_optional_text(record.get("closing_message"), "closing_message", number),
            )
        )
    return experiences


def _lyric_lines(lyrics_file: Path) -> list[str]:
    lines: list[str] = []
    in_section = False
    for line in lyrics_file.read_text(encoding="utf-8").replace("\r", "").splitlines():
        if line.startswith("## "):
            in_section = True
        elif line.strip() and in_section:
            lines.append(line)
    return lines


def validate_word_timing_data(data: object, lyrics_file: Path) -> None:
    """Require one exact lyric word and a measured interval per source token."""
    if not isinstance(data, dict) or set(data) != {"version", "lines"} or data.get("version") != 1:
        raise ConfigError("word timing data must contain only version 1 and a lines array")
    rows = data.get("lines")
    expected = _lyric_lines(lyrics_file)
    if not isinstance(rows, list) or len(rows) != len(expected):
        raise ConfigError("word timing line count does not match the lyric source")

    previous_start = -1.0
    for line_number, (row, source_line) in enumerate(zip(rows, expected, strict=True), start=1):
        if not isinstance(row, dict) or set(row) != {"text", "words"} or row.get("text") != source_line:
            raise ConfigError(f"word timing line {line_number} does not exactly match the lyric source")
        words = source_line.split()
        word_times = row.get("words")
        if not isinstance(word_times, list) or len(word_times) != len(words):
            raise ConfigError(f"word timing line {line_number} needs one interval per source word")
        for word_number, (word, word_time) in enumerate(zip(words, word_times, strict=True), start=1):
            if not isinstance(word_time, dict) or set(word_time) != {"text", "start", "end"} or word_time.get("text") != word:
                raise ConfigError(f"word timing line {line_number} word {word_number} does not match the lyric source")
            start = word_time.get("start")
            end = word_time.get("end")
            if any(isinstance(value, bool) or not isinstance(value, (int, float)) for value in (start, end)):
                raise ConfigError(f"word timing line {line_number} word {word_number} has no measured start/end")
            if not math.isfinite(start) or not math.isfinite(end) or start < 0 or start <= previous_start or end <= start:
                raise ConfigError("word intervals must be non-negative, ordered, and have positive duration")
            previous_start = float(start)


def validate_word_timing_file(timing_file: Path, lyrics_file: Path) -> None:
    try:
        data = json.loads(timing_file.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError) as exc:
        raise ConfigError(f"cannot read word timing file: {timing_file}") from exc
    except json.JSONDecodeError as exc:
        raise ConfigError(f"invalid JSON in word timing file {timing_file}: {exc}") from exc
    validate_word_timing_data(data, lyrics_file)


def load_experiences(config_path: Path, repository_root: Path) -> list[Experience]:
    try:
        data = json.loads(config_path.read_text(encoding="utf-8"))
    except OSError as exc:
        raise ConfigError(f"cannot read configuration: {config_path}") from exc
    except json.JSONDecodeError as exc:
        raise ConfigError(f"invalid JSON in {config_path}: {exc}") from exc
    return validate_config(data, repository_root)


def _message_markup(class_name: str, message: str) -> str:
    if not message:
        return ""
    hidden = ' hidden aria-live="polite"' if class_name == "closing-message" else ""
    identifier = ' id="closing-message"' if class_name == "closing-message" else ""
    return f'        <p{identifier} class="recipient-note {class_name}"{hidden}>{html.escape(message)}</p>'


def render_page(experience: Experience) -> str:
    template = Template(TEMPLATE_PATH.read_text(encoding="utf-8"))
    return template.substitute(
        recipient_name=html.escape(experience.recipient_name, quote=True),
        song_title=html.escape(experience.song_title, quote=True),
        subtitle_markup=_message_markup("song-note", experience.subtitle),
        opening_message_markup=_message_markup("opening-message", experience.opening_message),
        closing_message_markup=_message_markup("closing-message", experience.closing_message),
        audio_url="../songs/" + quote(experience.audio_file.name, safe=""),
        lyrics_url="../songs/" + quote(experience.lyrics_file.name, safe=""),
        word_timing_markup=(
            ' data-word-timings="../songs/' + quote(experience.word_timing_file.name, safe="") + '"'
            if experience.word_timing_file else ""
        ),
        word_sync_script=(
            '<script src="../assets/lia-word-sync.js" defer></script>'
            if experience.word_timing_file else ""
        ),
    )


def build_site(config_path: Path, repository_root: Path, output_dir: Path) -> list[Experience]:
    repository_root = repository_root.resolve()
    experiences = load_experiences(config_path, repository_root)
    for relative in (*SHARED_FILES, Path("templates/recipient.html")):
        if not (repository_root / relative).is_file():
            raise ConfigError(f"required publishing file is missing: {relative}")
    sync_script = repository_root / "assets" / "lia-word-sync.js"
    if any(experience.word_timing_file for experience in experiences) and not sync_script.is_file():
        raise ConfigError("required Lia word synchronization script is missing: assets/lia-word-sync.js")

    output_dir = output_dir.resolve()
    if output_dir == repository_root or output_dir in repository_root.parents:
        raise ConfigError("build output cannot replace the repository or one of its parent directories")
    if output_dir.exists() and (not output_dir.is_dir() or any(output_dir.iterdir())):
        raise ConfigError(f"build output must be a new or empty directory: {output_dir}")
    output_dir.mkdir(parents=True, exist_ok=True)

    for relative in SHARED_FILES:
        destination = output_dir / relative
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(repository_root / relative, destination)

    songs_dir = output_dir / "songs"
    songs_dir.mkdir(parents=True, exist_ok=True)
    copied_assets: set[Path] = set()
    for experience in experiences:
        if experience.word_timing_file:
            shutil.copy2(sync_script, output_dir / "assets" / sync_script.name)
        sources = (experience.audio_file, experience.lyrics_file, experience.word_timing_file)
        for source in sources:
            if source is None:
                continue
            if source not in copied_assets:
                shutil.copy2(source, songs_dir / source.name)
                copied_assets.add(source)
        page_dir = output_dir / experience.path
        page_dir.mkdir(parents=True, exist_ok=True)
        (page_dir / "index.html").write_text(render_page(experience), encoding="utf-8")
    return experiences


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, default=DEFAULT_CONFIG)
    parser.add_argument("--repo-root", type=Path, default=REPOSITORY_ROOT)
    parser.add_argument("--output", type=Path, required=True, help="new or empty output directory")
    args = parser.parse_args(argv)
    try:
        experiences = build_site(args.config, args.repo_root, args.output)
    except ConfigError as exc:
        print(f"Build validation failed: {exc}", file=sys.stderr)
        return 2
    print(f"Built {len(experiences)} recipient pages into {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
