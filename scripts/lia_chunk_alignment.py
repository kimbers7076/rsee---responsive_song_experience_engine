"""Pause-aware planning and reconciliation primitives for Lia's TIFA chunks.

This module deliberately requires line-time anchors from an aligner proposal.
It never estimates word times from line length or spreads words across audio.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Iterable


@dataclass(frozen=True)
class LineAnchor:
    """Coarse audio location of one exact source lyric line."""

    line_index: int
    first_word: int
    after_last_word: int
    start: float
    end: float


@dataclass(frozen=True)
class Chunk:
    index: int
    audio_start: float
    audio_end: float
    core_start: float
    core_end: float
    first_line: int
    after_last_line: int
    first_word: int
    after_last_word: int


@dataclass(frozen=True)
class WordHit:
    source_index: int
    start: float
    end: float
    chunk_index: int


@dataclass
class MergeResult:
    words: list[dict[str, object]]
    report: dict[str, object]


def _best_boundary(
    anchors: list[LineAnchor],
    start_line: int,
    core_start: float,
    pauses: list[tuple[float, float]],
    target_s: float,
    max_s: float,
    pause_radius_s: float,
) -> tuple[int, float]:
    """Choose an actual lyric-line transition near target, preferring a pause."""
    target = core_start + target_s
    candidates = [
        i for i in range(start_line + 1, len(anchors))
        if anchors[i].start - core_start <= max_s
        and anchors[i].start - core_start >= min(target_s * 0.45, max_s * 0.5)
    ]
    if not candidates:
        candidates = [
            i for i in range(start_line + 1, len(anchors))
            if anchors[i].start - core_start <= max_s
        ]
    if not candidates:
        return len(anchors), anchors[-1].end

    def score(i: int) -> tuple[float, float, int]:
        boundary = anchors[i].start
        nearby_pause = max(
            (min(1.0, (end - start) / 1.0) - abs(((start + end) / 2) - boundary) / pause_radius_s
             for start, end in pauses if abs(((start + end) / 2) - boundary) <= pause_radius_s),
            default=-1.0,
        )
        # A nearby sustained low-energy interval is preferred; target proximity
        # chooses among equivalent line transitions and remains within max_s.
        return (nearby_pause, -abs(boundary - target), -i)

    chosen = max(candidates, key=score)
    boundary = anchors[chosen].start
    safe_pauses = [
        (start, end) for start, end in pauses
        if start >= anchors[chosen - 1].end and end <= anchors[chosen].start
    ]
    if safe_pauses:
        start, end = max(safe_pauses, key=lambda p: (p[1] - p[0], -abs((sum(p) / 2) - boundary)))
        boundary = (start + end) / 2
    return chosen, boundary


def plan_chunks(
    anchors: list[LineAnchor],
    audio_duration: float,
    pauses: Iterable[tuple[float, float]] = (),
    *,
    target_s: float = 42.0,
    max_s: float = 54.0,
    overlap_s: float = 3.0,
    pause_radius_s: float = 4.0,
) -> list[Chunk]:
    """Group contiguous lines at their anchored line starts, capped under 60s.

    ``pauses`` are low-energy or vocal-gap candidates in global seconds. The
    caller must also provide line anchors from audio evidence; lines are never
    distributed according to count or duration.
    """
    if not anchors:
        return []
    if target_s <= 0 or max_s <= 0 or overlap_s < 0:
        raise ValueError("require positive target_s and max_s and non-negative overlap_s")
    if max_s >= 60:
        raise ValueError("max_s must remain below TIFA's approximately 60s context limit")
    core_limit_s = max_s - 2 * overlap_s
    if core_limit_s <= 0 or target_s > core_limit_s:
        raise ValueError("target_s must fit inside max_s after reserving overlap on both sides")
    if audio_duration <= 0:
        raise ValueError("audio_duration must be positive")
    ordered = sorted(anchors, key=lambda x: x.line_index)
    for i, anchor in enumerate(ordered):
        if anchor.line_index != i or not (0 <= anchor.start <= anchor.end <= audio_duration):
            raise ValueError("line anchors must be contiguous, ordered, and within the recording")
        if anchor.after_last_word <= anchor.first_word:
            raise ValueError("each line anchor must cover at least one source word")
        if i and (anchor.first_word != ordered[i - 1].after_last_word or anchor.start < ordered[i - 1].start):
            raise ValueError("line anchors must preserve contiguous lyric and audio order")

    pause_list = list(pauses)
    for start, end in pause_list:
        if start < 0 or end <= start or end > audio_duration:
            raise ValueError("pause candidates must be valid spans within the recording")

    chunks: list[Chunk] = []
    first_line = 0
    core_start = 0.0
    while first_line < len(ordered):
        boundary_line, proposed_end = _best_boundary(
            ordered, first_line, core_start, pause_list,
            target_s, core_limit_s, pause_radius_s,
        )
        after_line = boundary_line if boundary_line < len(ordered) else len(ordered)
        core_end = proposed_end
        if core_end - core_start > core_limit_s + 1e-6:
            raise ValueError("no lyric-line boundary can satisfy the configured maximum chunk duration")
        if after_line <= first_line:
            raise ValueError("chunk planner made no forward progress")
        chunks.append(Chunk(
            index=len(chunks),
            audio_start=max(0.0, core_start - (overlap_s if chunks else 0.0)),
            audio_end=min(audio_duration, core_end + (overlap_s if after_line < len(ordered) else 0.0)),
            core_start=core_start,
            core_end=core_end,
            first_line=first_line,
            after_last_line=after_line,
            first_word=ordered[max(0, first_line - 1)].first_word,
            after_last_word=ordered[min(len(ordered) - 1, after_line)].after_last_word,
        ))
        first_line = after_line
        core_start = core_end
    return chunks


def merge_word_hits(
    expected_words: list[str],
    chunks: list[Chunk],
    hits: Iterable[WordHit],
    *,
    disagreement_s: float = 0.20,
) -> MergeResult:
    """Convert local hits to global time and reconcile only by source index.

    Repeated lyric text remains distinct because identity is the original word
    index. Duplicates are selected from the chunk whose core contains the word
    midpoint; disagreements and edge-only hits are flagged for review.
    """
    by_chunk = {chunk.index: chunk for chunk in chunks}
    grouped: dict[int, list[tuple[float, float, int, bool]]] = {}
    invalid: list[dict[str, object]] = []
    for hit in hits:
        if hit.source_index < 0 or hit.source_index >= len(expected_words) or hit.chunk_index not in by_chunk:
            invalid.append({"source_index": hit.source_index, "chunk_index": hit.chunk_index, "reason": "unknown word or chunk"})
            continue
        chunk = by_chunk[hit.chunk_index]
        if hit.start < 0 or hit.end <= hit.start or hit.end > chunk.audio_end - chunk.audio_start + 0.1:
            invalid.append({"source_index": hit.source_index, "chunk_index": hit.chunk_index, "reason": "invalid local interval"})
            continue
        start, end = hit.start + chunk.audio_start, hit.end + chunk.audio_start
        midpoint = (start + end) / 2
        in_core = chunk.core_start <= midpoint <= chunk.core_end
        grouped.setdefault(hit.source_index, []).append((start, end, hit.chunk_index, in_core))

    chosen: dict[int, tuple[float, float]] = {}
    reasons: dict[int, list[str]] = {}
    for source_index, options in grouped.items():
        options.sort(key=lambda x: (not x[3], x[2]))
        start, end, _, in_core = options[0]
        chosen[source_index] = (start, end)
        if not in_core:
            reasons.setdefault(source_index, []).append("Only detected in an overlap, outside every chunk core")
        if len(options) > 1:
            if any(abs(a - start) > disagreement_s or abs(b - end) > disagreement_s for a, b, _, _ in options[1:]):
                reasons.setdefault(source_index, []).append("Overlapping chunks disagree on this word boundary")

    previous_start = -1.0
    previous_end: float | None = None
    words: list[dict[str, object]] = []
    unresolved: list[int] = []
    for index, text in enumerate(expected_words):
        interval = chosen.get(index)
        word_reasons = reasons.get(index, []).copy()
        if interval is None:
            unresolved.append(index)
            word_reasons.append("No chunk produced an alignment")
            start = end = None
        else:
            start, end = interval
            if start <= previous_start:
                word_reasons.append("Word order reverses or duplicates the previous onset")
            if previous_end is not None and start < previous_end - disagreement_s:
                word_reasons.append("Word intervals overlap beyond the allowed tolerance")
            previous_start, previous_end = start, end
        words.append({
            "text": text, "start": start, "end": end,
            "needs_review": bool(word_reasons), "review_reasons": word_reasons,
        })

    report = {
        "expected_words": len(expected_words),
        "aligned_words": len(chosen),
        "unresolved_word_indices": unresolved,
        "review_word_indices": [i for i, word in enumerate(words) if word["needs_review"]],
        "invalid_hits": invalid,
        "continuity": "global timestamps preserve chunk offsets and original instrumental gaps",
    }
    return MergeResult(words=words, report=report)
