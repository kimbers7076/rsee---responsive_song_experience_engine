# Repository Structure

The current deliverable is five standalone recipient pages. Each page uses the shared styles/status script and its own original MP3 and Markdown lyric source. The root page does not list recipients or songs.

```text
.
├── .github/workflows/deploy-pages.yml  # Builds an allowlisted Pages artifact and deploys it
├── index.html                 # No-listing root page
├── 404.html
├── assets/
│   ├── recipient.css          # Shared warm responsive styling
│   └── recipient.js           # Markdown lyrics and player status
├── lia/index.html
├── erica/index.html
├── robin/index.html
├── ryan/index.html
├── peggy/index.html
├── songs/
│   ├── Lias_Song.mp3
│   ├── Lias_Song_lyrics.md
│   ├── Ericas_Song.mp3
│   ├── Ericas_Song_lyrics.md
│   ├── Robins_Song.mp3
│   ├── Robins_Song_lyrics.md
│   ├── Ryans_Song.mp3
│   ├── Ryans_Song_lyrics.md
│   ├── Peggys_Song.mp3
│   └── Peggys_Song_lyrics.md
├── Lyrics/                    # Original ODT lyric sources
├── README.md
├── PROJECT_CHARTER.md
├── DEVELOPMENT_STATUS.md
├── CHANGELOG.md
├── docs/
│   └── architecture/          # Earlier broader architecture planning
├── src/app/.gitkeep           # Unused scaffold placeholder
└── tests/.gitkeep             # No automated test suite
```

## Current page responsibilities

- `lia/`, `erica/`, `robin/`, `ryan/`, and `peggy/` — separate recipient pages. Each page identifies one recipient and song, loads that song's original MP3, and shows its complete lyrics below the native player. The pages do not link to one another.
- `assets/recipient.css` — shared layout and visual styling.
- `assets/recipient.js` — loads the page's lyric Markdown as text and reports basic player states/errors. It does not synchronize lyrics or modify their wording.
- `songs/` — original MP3 recordings and their existing Markdown lyric sources.
- `index.html` — a neutral root page with no recipient or song listing.
- `404.html` — generic missing-page response.

The recipient pages are static files. The Pages workflow copies only the listed website files into its artifact, leaving ODT lyric sources and project documentation out of the deployed site. Reliable seeking depends on the host honoring MP3 byte-range requests. The Pages site is not yet published because its GitHub source setting still needs to be set to GitHub Actions. Earlier architecture documents describe a broader engine and collection plan; that plan is deferred for the current five-page delivery.
