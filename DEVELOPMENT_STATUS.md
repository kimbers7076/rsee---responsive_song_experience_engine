# Development Status

**Current phase:** Reusable static publishing foundation
**Status:** Six recipient pages are generated from one JSON configuration and one shared template in the local reusable publisher. The latest deployed version is commit `2ee8332` (GitHub Actions run 3; build and Pages deploy succeeded). The reusable publisher and Blaine addition are local and uncommitted; this updated publisher has not yet been deployed.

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

The five pre-existing routes were checked in Chrome before Blaine was added. Audio metadata loaded; play, pause, resume, and seek to 1:00 passed; lyric files loaded and rendered at the expected section/line counts; and a 390px viewport showed no horizontal overflow. All five existing MP3 byte-range requests returned HTTP 206. Blaine's generated page has passed the local build and unit tests but has not yet received a browser playback check.

The current unit suite has 24 passing tests, including configuration validation, timing-file validation, chunk-planning/merge primitives, and generation of all six routes. The current working environment does not permit starting a local browser or preview server, so Blaine's page and the Lia timing editor have not received browser interaction checks in this environment.

## Hosting and remaining work

- GitHub Pages is the selected host. The local `.github/workflows/deploy-pages.yml` runs the validation tests and builder, then uploads only the public website files: root/404 pages, six generated recipient pages, shared CSS/JavaScript, and each configured MP3/lyric pair. ODT sources, the `my_created_songs` source archive, and project documentation are excluded from the Pages artifact.
- The repository is public and the local SSH remote can be read. The GitHub CLI credentials available in this environment are invalid, and the public GitHub Pages API currently reports that no Pages site is configured.
- The five-page delivery at `2ee8332` is committed, pushed, and has a successful GitHub Pages deployment. The reusable publishing foundation and Blaine addition are local and uncommitted. The latest workflow change has passed local tests and a six-page build but has not run in GitHub Actions.
- Before sharing Blaine's URL, deploy the updated publisher and verify its route, browser lyric loading, and MP3 seeking through HTTP byte ranges.
- The unlisted pages have no password protection. Search-engine `noindex` metadata discourages indexing but is not access control.

## Scope note

The generated pages replace hand-maintained HTML but remain a static publishing foundation, not the complete reusable song engine. Audio analysis, synchronized lyrics for other recipients, and growing recipient collections remain future capabilities; this Lia-only milestone does not constrain their later architecture.

Lia's word synchronizer is implemented but not active in the generated page because no verified timing file exists yet. Use `python3 scripts/serve_word_timing.py`, open `http://127.0.0.1:8765/tools/lia-word-timing.html`, mark and replay every word interval against the recording, and export `Lias_Song_word_timings.json`. Add the reviewed file under `songs/` and set Lia's `word_timing_file` in `experiences/songs.json`; the build then validates and packages it.

The original five MP3s and ODT lyric sources were not modified. Blaine's MP3 was copied into `my_created_songs/` byte-identically from the owner-supplied folder. The source folder is not copied into the Pages artifact. The reusable publishing implementation and Blaine addition remain uncommitted and unpushed.
