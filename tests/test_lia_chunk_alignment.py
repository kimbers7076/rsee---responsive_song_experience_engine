import unittest

from scripts.lia_chunk_alignment import LineAnchor, WordHit, merge_word_hits, plan_chunks


def anchors(starts, line_seconds=8.0):
    return [
        LineAnchor(i, i * 3, (i + 1) * 3, start, start + line_seconds)
        for i, start in enumerate(starts)
    ]


class ChunkPlannerTests(unittest.TestCase):
    def test_prefers_pause_near_line_transition_and_uses_overlap(self):
        lines = anchors([0, 10, 20, 30, 40, 50, 60, 70])
        chunks = plan_chunks(
            lines, 80, pauses=[(18, 20), (48, 50)],
            target_s=30, max_s=36, overlap_s=3,
        )
        self.assertEqual(chunks[0].core_end, 19)
        self.assertEqual(chunks[1].audio_start, 16)
        self.assertEqual(chunks[1].core_start, 19)
        self.assertLessEqual(max(c.audio_end - c.audio_start for c in chunks), 36)
        for left, right in zip(chunks, chunks[1:]):
            self.assertEqual(left.core_end, right.core_start)
            self.assertGreater(left.audio_end, right.audio_start)
        self.assertLess(chunks[1].first_word, chunks[0].after_last_word)

    def test_refuses_chunk_limit_at_or_above_context_limit(self):
        with self.assertRaises(ValueError):
            plan_chunks(anchors([0, 10]), 20, max_s=60)

    def test_refuses_to_split_when_no_line_transition_fits(self):
        with self.assertRaises(ValueError):
            plan_chunks(anchors([0, 70]), 80, target_s=40, max_s=54)


class ChunkMergeTests(unittest.TestCase):
    def setUp(self):
        self.chunks = plan_chunks(
            anchors([0, 10, 20, 30]), 38, target_s=19, max_s=26, overlap_s=3,
        )

    def test_local_times_are_offset_and_instrumental_gap_is_preserved(self):
        chunk = self.chunks[1]
        self.assertEqual(chunk.audio_start, 17)
        merged = merge_word_hits(
            ["first", "next"], self.chunks,
            [WordHit(0, 9.0, 9.5, 0), WordHit(1, 14.0, 14.5, 1)],
        )
        self.assertEqual(merged.words[1]["start"], 31.0)
        self.assertEqual(merged.words[1]["end"], 31.5)
        self.assertEqual(merged.words[0]["end"], 9.5)
        self.assertEqual(merged.words[1]["start"] - merged.words[0]["end"], 21.5)

    def test_same_word_in_overlap_is_deduplicated_by_source_index(self):
        merged = merge_word_hits(
            ["crosses"], self.chunks,
            [WordHit(0, 19.0, 20.5, 0), WordHit(0, 2.0, 3.5, 1)],
        )
        self.assertEqual(merged.report["aligned_words"], 1)
        self.assertEqual(merged.words[0]["start"], 19.0)
        self.assertFalse(merged.words[0]["needs_review"])

    def test_disagreeing_overlap_is_flagged(self):
        merged = merge_word_hits(
            ["crosses"], self.chunks,
            [WordHit(0, 19.0, 20.0, 0), WordHit(0, 2.4, 3.4, 1)],
        )
        self.assertTrue(merged.words[0]["needs_review"])
        self.assertIn("Overlapping chunks disagree on this word boundary", merged.words[0]["review_reasons"])

    def test_repeated_text_remains_two_distinct_source_words(self):
        merged = merge_word_hits(
            ["go", "go"], self.chunks,
            [WordHit(0, 1.0, 1.2, 0), WordHit(1, 2.0, 2.2, 0)],
        )
        self.assertEqual([word["text"] for word in merged.words], ["go", "go"])
        self.assertEqual(merged.report["aligned_words"], 2)
        self.assertEqual(merged.report["unresolved_word_indices"], [])

    def test_missing_word_is_explicitly_unresolved(self):
        merged = merge_word_hits(["one", "missing"], self.chunks, [WordHit(0, 1, 2, 0)])
        self.assertEqual(merged.report["unresolved_word_indices"], [1])
        self.assertIsNone(merged.words[1]["start"])
        self.assertTrue(merged.words[1]["needs_review"])

    def test_reversed_or_overlapping_intervals_are_flagged(self):
        merged = merge_word_hits(
            ["one", "two"], self.chunks,
            [WordHit(0, 2, 4, 0), WordHit(1, 1, 3, 0)],
        )
        self.assertTrue(merged.words[1]["needs_review"])
        self.assertTrue(any("reverses" in reason or "overlap" in reason.lower()
                            for reason in merged.words[1]["review_reasons"]))

    def test_complete_lyric_coverage_is_reported(self):
        merged = merge_word_hits(
            ["a", "b", "c"], self.chunks,
            [WordHit(0, 1, 1.2, 0), WordHit(1, 2, 2.2, 0), WordHit(2, 3, 3.2, 0)],
        )
        self.assertEqual(merged.report["expected_words"], 3)
        self.assertEqual(merged.report["aligned_words"], 3)
        self.assertEqual(merged.report["unresolved_word_indices"], [])


if __name__ == "__main__":
    unittest.main()
