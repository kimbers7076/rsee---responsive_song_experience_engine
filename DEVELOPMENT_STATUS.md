# Development Status

**Current phase:** Reusable static publishing foundation
**Status:** Six recipient pages are generated from one JSON configuration and one shared template. Commit `3a7bac6` is deployed; GitHub Actions run 4 passed both build and Pages deployment.

## Implemented

- Added `experiences/songs.json` as the single source for recipient name, title, audio, lyrics, and optional subtitle/opening/closing messages.
- Added one HTML template and a Python standard-library builder. The builder validates the full configuration and generates all six URL paths into a clean static artifact.
- Replaced manually maintained recipient page HTML files with generated output. The shared CSS and player/lyrics script remain the browser runtime.
- Added validation for missing assets, invalid file types/encoding, path traversal, duplicate page paths, asset-name collisions, unknown/missing fields, malformed JSON, and unsafe output replacement.
- Added optional opening and closing message rendering without changing the current songs' content.
- Kept the deployment artifact allowlisted to the root/404 pages, shared assets, generated recipient pages, MP3s, and Markdown lyrics. ODT sources and project documentation are excluded.
- No framework or third-party package was introduced; the build and tests use Python's standard library.
- Added a Lia-only timing format and playback renderer, plus a local word-timing editor that captures word start/end positions from the original audio player. Timings remain unfilled until they are reviewed against playback; the editor does not estimate them.
- Added builder checks that timing intervals match every exact source word and occur in chronological order. The word-sync runtime is only added to a page configured with Lia timing data; the other recipient pages remain unchanged.

## Browser verification

Tested with headless Google Chrome 155 using a temporary localhost static server that supports byte-range requests. Also ran Python `unittest` tests for validation and generation.

| Recipient | Song title shown | Audio duration reported by Chrome | Lyrics loaded | Playback / pause / seek / resume | 390px layout |
|---|---|---:|---:|---|---|
| Lia | My Baby, Always | 6:09 | 9 sections, 77 lines | Passed; seek to 1:00 reached 1:00 | No horizontal overflow |
| Erica | MY MISS AMERICA | 4:17 | 7 sections, 50 lines | Passed; seek to 1:00 reached 1:00 | No horizontal overflow |
| Robin | That's My Big Sister | 3:55 | 7 sections, 52 lines | Passed; seek to 1:00 reached 1:00 | No horizontal overflow |
| Ryan | MY ONLY SON | 5:02 | 8 sections, 64 lines | Passed; seek to 1:00 reached 1:00 | No horizontal overflow |
| Peggy | Peggy's Song (filename-derived) | 5:02 | 10 sections, 63 lines | Passed; seek to 1:00 reached 1:00 | No horizontal overflow |
| Blaine | Blaine's Song | 4:12 | 7 sections, 54 lines | Passed; seek to 1:00 reached 1:00 | No horizontal overflow |

All six generated routes were checked in headless Chrome 155. Audio metadata loaded; play, pause, resume, and seek to 1:00 passed; lyric files exactly matched their source section and line order; and a 390px viewport showed no horizontal overflow. Each page retained native audio controls and the expected simple background. All six deployed MP3 and lyric assets returned HTTP 206 for byte-range requests.

The current unit suite has 24 passing tests, including configuration validation, timing-file validation, chunk-planning/merge primitives, and generation of all six routes. The Lia timing editor has not received browser interaction checks.

## Hosting and remaining work

- GitHub Pages is the selected host. The local `.github/workflows/deploy-pages.yml` runs the validation tests and builder, then uploads only the public website files: root/404 pages, six generated recipient pages, shared CSS/JavaScript, and each configured MP3/lyric pair. ODT sources, the `my_created_songs` source archive, and project documentation are excluded from the Pages artifact.
- The repository is public and the local SSH remote is reachable. The GitHub Pages project site is active, with all six recipient pages deployed.
- The five-page baseline at `2ee8332` and the six-page publisher at `3a7bac6` are committed and pushed. GitHub Actions run 4 passed its test, build, artifact upload, and Pages deploy jobs. The six recipient URLs and their MP3/lyric byte-range requests have been verified live.
- The unlisted pages have no password protection. Search-engine `noindex` metadata discourages indexing but is not access control.

## Scope note

The generated pages replace hand-maintained HTML but remain a static publishing foundation, not the complete reusable song engine. Audio analysis, synchronized lyrics for other recipients, and growing recipient collections remain future capabilities; this Lia-only milestone does not constrain their later architecture.

Lia's word synchronizer is implemented but not active in the generated page because no verified timing file exists yet. Use `python3 scripts/serve_word_timing.py`, open `http://127.0.0.1:8765/tools/lia-word-timing.html`, mark and replay every word interval against the recording, and export `Lias_Song_word_timings.json`. Add the reviewed file under `songs/` and set Lia's `word_timing_file` in `experiences/songs.json`; the build then validates and packages it.

The original five MP3s and ODT lyric sources were not modified. Blaine's MP3 was copied into `my_created_songs/` byte-identically from the owner-supplied folder. The source folder and ODT source archive are not copied into the Pages artifact. The six-page publisher is committed and deployed in `3a7bac6`.
