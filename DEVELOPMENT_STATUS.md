# Development Status

**Current phase:** Four-page personal song delivery
**Status:** Four local recipient pages are implemented and browser-tested. They are not published online, so no recipient URLs are available yet. No commit or push has been made for this work.

## Implemented

- Added standalone pages at `lia/`, `erica/`, `robin/`, and `ryan/` with the recipient's name, the title from that song's lyric source, a native audio player, and readable lyrics below it.
- Each page loads only its matching original MP3 and lyric Markdown file. The lyric parser preserves text, section labels, and order; it does not synchronize or rewrite lyrics.
- Added one shared warm, responsive stylesheet and a small shared script for lyric loading and player status/error messages.
- Added `noindex` metadata. The site root has no recipient/song directory or links between pages. Link possession is not access control; a forwarded link can be used by anyone who obtains it.
- Removed the previous Lia-only visualizer, opening/ending flow, section timing, and synchronized presentation from the recipient page.
- Added no frameworks, packages, accounts, backend, database, or publishing system.

## Browser verification

Tested with headless Google Chrome 155 using a temporary localhost static server that supports byte-range requests.

| Recipient | Song title shown | Audio duration reported by Chrome | Lyrics loaded | Playback / pause / seek / resume | 390px layout |
|---|---|---:|---:|---|---|
| Lia | My Baby, Always | 6:09 | 9 sections, 77 lines | Passed; seek to 1:00 reached 1:00 | No horizontal overflow |
| Erica | MY MISS AMERICA | 4:17 | 7 sections, 50 lines | Passed; seek to 1:00 reached 1:00 | No horizontal overflow |
| Robin | That's My Big Sister | 3:55 | 7 sections, 52 lines | Passed; seek to 1:00 reached 1:00 | No horizontal overflow |
| Ryan | MY ONLY SON | 5:02 | 8 sections, 64 lines | Passed; seek to 1:00 reached 1:00 | No horizontal overflow |

The MP3 requests returned HTTP 206 for byte ranges, and lyric/page requests loaded successfully. No application JavaScript errors were observed during the tested interactions. Actual recipient devices and browsers have not been tested.

## Hosting and remaining work

- GitHub Pages is the selected host. `.github/workflows/deploy-pages.yml` assembles only the public website files: the root/404 pages, four recipient pages, shared CSS/JavaScript, and each MP3/lyric pair. ODT sources and project documentation are excluded from the Pages artifact.
- The repository is public and the local SSH remote can be read. The GitHub CLI credentials available in this environment are invalid, and the public GitHub Pages API currently reports that no Pages site is configured.
- The workflow and website changes are prepared for `main`. A repository administrator must set **Settings → Pages → Build and deployment → Source** to **GitHub Actions** before the site can deploy. No live recipient URL has been verified yet.
- After that setting is enabled, verify the Actions deployment, each of the four project-site URLs, browser lyric loading, and MP3 seeking through HTTP byte ranges before sharing.
- The unlisted pages have no password protection. Search-engine `noindex` metadata discourages indexing but is not access control.

## Scope note

This four-page delivery supersedes the previous elaborate Lia prototype for the current recipient experience. The broader reusable engine, recipient collection, lyric synchronization, and audio-visualizer planning remains in older project documents as deferred planning; none of it is required by these pages.

Original MP3 recordings and ODT lyric sources were not modified. The Markdown lyric files are included as page content. The initial scaffold commit remains `81b7feb`; earlier local Milestone A work remains in Git history. Website and deployment files are committed and pushed to `origin/main` as `2c02b1d`; the Pages source setting remains pending.
