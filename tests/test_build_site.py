from __future__ import annotations

import json
import sys
import tempfile
import unittest
from html import unescape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from build_site import (  # noqa: E402
    ConfigError,
    Experience,
    build_site,
    load_experiences,
    render_page,
    validate_config,
    validate_word_timing_data,
)


class ExperienceValidationTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        (self.root / "songs").mkdir()
        (self.root / "songs" / "Test.mp3").write_bytes(b"test audio")
        (self.root / "songs" / "Test.md").write_text("# Test\n\n## Verse\n\nA line.\n", encoding="utf-8")

    def tearDown(self) -> None:
        self.temp.cleanup()

    def record(self, **updates: object) -> dict[str, object]:
        record: dict[str, object] = {
            "path": "test",
            "recipient_name": "Test Recipient",
            "song_title": "Test Song",
            "audio_file": "songs/Test.mp3",
            "lyrics_file": "songs/Test.md",
        }
        record.update(updates)
        return record

    def test_valid_record_loads(self) -> None:
        result = validate_config({"experiences": [self.record()]}, self.root)
        self.assertEqual([item.path for item in result], ["test"])
        self.assertEqual(result[0].audio_file.name, "Test.mp3")

    def test_missing_audio_fails(self) -> None:
        data = {"experiences": [self.record(audio_file="songs/Missing.mp3")]}
        with self.assertRaisesRegex(ConfigError, "audio_file.*does not exist"):
            validate_config(data, self.root)

    def test_missing_lyrics_fails(self) -> None:
        data = {"experiences": [self.record(lyrics_file="songs/Missing.md")]}
        with self.assertRaisesRegex(ConfigError, "lyrics_file.*does not exist"):
            validate_config(data, self.root)

    def test_duplicate_recipient_path_fails(self) -> None:
        data = {"experiences": [self.record(), self.record(recipient_name="Another")]}
        with self.assertRaisesRegex(ConfigError, "duplicate recipient path"):
            validate_config(data, self.root)

    def test_invalid_fields_fail(self) -> None:
        data = {"experiences": [self.record(recipient="typo") ]}
        with self.assertRaisesRegex(ConfigError, "unknown fields: recipient"):
            validate_config(data, self.root)

    def test_paths_cannot_escape_repository(self) -> None:
        data = {"experiences": [self.record(audio_file="../outside.mp3")]}
        with self.assertRaisesRegex(ConfigError, "repository-relative"):
            validate_config(data, self.root)

    def test_lyrics_must_be_utf8(self) -> None:
        (self.root / "songs" / "Test.md").write_bytes(b"\xff")
        with self.assertRaisesRegex(ConfigError, "must be UTF-8"):
            validate_config({"experiences": [self.record()]}, self.root)

    def test_word_timings_require_exact_lyrics_and_ordered_measured_intervals(self) -> None:
        data = {"version": 1, "lines": [{"text": "A line.", "words": [
            {"text": "A", "start": 1.25, "end": 1.5},
            {"text": "line.", "start": 1.7, "end": 2.1},
        ]}]}
        validate_word_timing_data(data, self.root / "songs" / "Test.md")

        changed_lyric = {"version": 1, "lines": [{"text": "A line!", "words": [
            {"text": "A", "start": 1.25, "end": 1.5},
            {"text": "line!", "start": 1.7, "end": 2.1},
        ]}]}
        with self.assertRaisesRegex(ConfigError, "exactly match"):
            validate_word_timing_data(changed_lyric, self.root / "songs" / "Test.md")

        unordered = {"version": 1, "lines": [{"text": "A line.", "words": [
            {"text": "A", "start": 1.7, "end": 2.0},
            {"text": "line.", "start": 1.25, "end": 1.5},
        ]}]}
        with self.assertRaisesRegex(ConfigError, "ordered"):
            validate_word_timing_data(unordered, self.root / "songs" / "Test.md")

        missing_start = {"version": 1, "lines": [{"text": "A line.", "words": [
            {"text": "A", "start": 1.25, "end": 1.5},
            {"text": "line.", "start": None, "end": 2.0},
        ]}]}
        with self.assertRaisesRegex(ConfigError, "no measured start/end"):
            validate_word_timing_data(missing_start, self.root / "songs" / "Test.md")

    def test_messages_are_escaped_in_template(self) -> None:
        experience = Experience(
            path="test",
            recipient_name="A <B>",
            song_title='A "title"',
            audio_file=self.root / "songs" / "Test.mp3",
            lyrics_file=self.root / "songs" / "Test.md",
            opening_message="Hello <script>",
            closing_message="Love & care",
        )
        html = render_page(experience)
        self.assertIn("A &lt;B&gt;", html)
        self.assertIn("Hello &lt;script&gt;", html)
        self.assertIn("Love &amp; care", html)
        self.assertIn('id="closing-message"', html)
        self.assertIn('class="recipient-note closing-message" hidden', html)
        self.assertNotIn("Hello <script>", html)

    def test_word_sync_assets_are_added_only_for_configured_page(self) -> None:
        experience = Experience(
            path="lia",
            recipient_name="Lia",
            song_title="Test Song",
            audio_file=self.root / "songs" / "Test.mp3",
            lyrics_file=self.root / "songs" / "Test.md",
            word_timing_file=self.root / "songs" / "Test_timings.json",
        )
        html = render_page(experience)
        self.assertIn('data-word-timings="../songs/Test_timings.json"', html)
        self.assertIn('<script src="../assets/lia-word-sync.js" defer></script>', html)


class SiteBuildTests(unittest.TestCase):
    def test_configured_word_timing_is_copied_and_only_enables_target_page(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp) / "repo"
            (root / "assets").mkdir(parents=True)
            (root / "templates").mkdir()
            (root / "songs").mkdir()
            for relative in ("index.html", "404.html", "assets/recipient.css", "assets/recipient.js", "assets/lia-word-sync.js", "templates/recipient.html"):
                source = ROOT / relative
                destination = root / relative
                destination.parent.mkdir(parents=True, exist_ok=True)
                destination.write_bytes(source.read_bytes())
            (root / "songs" / "Test.mp3").write_bytes(b"audio")
            lyric_text = "# Song\n\n## Verse\n\nA line.\n"
            (root / "songs" / "Test.md").write_text(lyric_text, encoding="utf-8")
            (root / "songs" / "timings.json").write_text(json.dumps({"version": 1, "lines": [{
                "text": "A line.",
                "words": [{"text": "A", "start": 1, "end": 1.2}, {"text": "line.", "start": 1.3, "end": 1.6}],
            }]}), encoding="utf-8")
            config = root / "experiences.json"
            config.write_text(json.dumps({"experiences": [{
                "path": "lia", "recipient_name": "Lia", "song_title": "Song",
                "audio_file": "songs/Test.mp3", "lyrics_file": "songs/Test.md",
                "word_timing_file": "songs/timings.json",
            }]}), encoding="utf-8")
            output = Path(temp) / "public"

            build_site(config, root, output)

            page = (output / "lia" / "index.html").read_text(encoding="utf-8")
            self.assertIn('data-word-timings="../songs/timings.json"', page)
            self.assertTrue((output / "assets" / "lia-word-sync.js").is_file())
            self.assertTrue((output / "songs" / "timings.json").is_file())

    def test_all_six_experiences_build_with_existing_routes_and_assets(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            output = Path(temp) / "public"
            experiences = build_site(ROOT / "experiences" / "songs.json", ROOT, output)
            self.assertEqual({item.path for item in experiences}, {"lia", "erica", "robin", "ryan", "peggy", "blaine"})
            for item in experiences:
                page = output / item.path / "index.html"
                self.assertTrue(page.is_file())
                text = unescape(page.read_text(encoding="utf-8"))
                self.assertIn(item.recipient_name, text)
                self.assertIn(item.song_title, text)
                self.assertIn(f"../songs/{item.audio_file.name}", text)
                self.assertIn(f"../songs/{item.lyrics_file.name}", text)
                self.assertTrue((output / "songs" / item.audio_file.name).is_file())
                self.assertTrue((output / "songs" / item.lyrics_file.name).is_file())
            self.assertTrue((output / "index.html").is_file())
            self.assertTrue((output / "404.html").is_file())
            self.assertTrue((output / "assets" / "recipient.css").is_file())
            self.assertTrue((output / "assets" / "recipient.js").is_file())
            self.assertEqual(len(list(output.rglob("*.mp3"))), 6)
            self.assertEqual(len(list(output.rglob("*_lyrics.md"))), 6)
            self.assertFalse(list(output.rglob("*.odt")))
            self.assertFalse((output / "my_created_songs").exists())
            blaine = next(item for item in experiences if item.path == "blaine")
            self.assertEqual(blaine.audio_file.relative_to(ROOT).as_posix(), "my_created_songs/Blaines_Song.mp3")

    def test_nonempty_output_is_not_overwritten(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            output = Path(temp) / "public"
            output.mkdir()
            keep = output / "keep.txt"
            keep.write_text("user data", encoding="utf-8")
            with self.assertRaisesRegex(ConfigError, "new or empty directory"):
                build_site(ROOT / "experiences" / "songs.json", ROOT, output)
            self.assertEqual(keep.read_text(encoding="utf-8"), "user data")

    def test_invalid_json_is_reported(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            config = Path(temp) / "broken.json"
            config.write_text("{not json", encoding="utf-8")
            with self.assertRaisesRegex(ConfigError, "invalid JSON"):
                load_experiences(config, ROOT)


if __name__ == "__main__":
    unittest.main()
