# Repository Structure

The current site is built from one experience configuration and one shared HTML template. Recipient page HTML is generated into the ignored `public/` directory and uploaded by GitHub Pages Actions.

```text
.
├── .github/workflows/deploy-pages.yml
├── experiences/
│   └── songs.json                 # Recipient/page data and song asset references
├── templates/
│   └── recipient.html             # Reusable recipient page template
├── scripts/
│   └── build_site.py              # Standard-library validation and site builder
├── tests/
│   ├── test_build_site.py         # Validation and generated-site tests
│   └── .gitkeep
├── assets/
│   ├── recipient.css              # Shared responsive design
│   └── recipient.js               # Audio status and readable lyric rendering
├── songs/
│   ├── *_Song.mp3                 # Original audio recordings
│   ├── *_Song_lyrics.md           # UTF-8 readable lyric sources
│   └── .gitkeep
├── Lyrics/                        # Original ODT lyric sources; excluded from site artifact
├── public/                        # Generated Pages artifact; ignored by Git
├── src/app/.gitkeep               # Unused initial scaffold placeholder
├── index.html                     # No-listing root page
├── 404.html                       # Generic missing-page response
├── .gitignore                     # Ignores generated output and Python bytecode
├── README.md
├── PROJECT_CHARTER.md
├── DEVELOPMENT_STATUS.md
└── CHANGELOG.md
```

## Publishing responsibilities

- `experiences/songs.json` owns each page's recipient name, song title, route, audio path, lyrics path, and optional subtitle/opening/closing messages.
- `templates/recipient.html` owns the shared HTML composition. It keeps the native player and full readable lyrics beneath it.
- `scripts/build_site.py` validates the records and referenced assets, then writes `public/<path>/index.html` for every experience. It also copies the root pages, shared assets, audio, and lyric files into `public/`.
- `tests/test_build_site.py` exercises configuration validation, escaping, safe output handling, and generation of all six routes and their assets.
- `assets/` owns shared browser behavior and responsive styling. The current script renders lyrics; it does not synchronize them or analyze audio.
- `songs/` owns the current audio and Markdown lyric files. Original ODT files are source material and are not copied into the Pages artifact.
- `.github/workflows/deploy-pages.yml` runs tests and the builder, then uploads `public/` to Pages.

The generated routes are `/lia/`, `/erica/`, `/robin/`, `/ryan/`, `/peggy/`, and `/blaine/`. Adding a recipient adds one JSON record and its content files; new original MP3s are kept in `my_created_songs/`, while Markdown lyrics are kept in `songs/`. No page-specific HTML file is needed. Recipient collections and future engine behavior remain outside this static publishing milestone.
