# RSEE — Responsive Song Experience Engine

The current delivery is a small, data-driven static publisher for six personal song pages. Each generated page shows the recipient and song title, a native browser audio player for the original MP3, and the complete readable lyrics. Pages retain the existing `/lia/`, `/erica/`, `/robin/`, `/ryan/`, and `/peggy/` routes and add `/blaine/`.

The builder uses Python's standard library. It validates one JSON configuration, renders one shared HTML template, and copies the referenced MP3 and Markdown lyrics into a static site artifact. No recipient-specific HTML page needs to be authored for another song.

## Add another song

1. Put the original MP3 in `my_created_songs/` and keep its existing filename.
2. Add or verify a UTF-8 Markdown lyric file in `songs/`. Preserve the approved lyric wording and section order.
3. Add one object to the `experiences` array in `experiences/songs.json`:

   ```json
   {
     "path": "new-recipient",
     "recipient_name": "Recipient Name",
     "song_title": "Song Title",
     "audio_file": "my_created_songs/New_Song.mp3",
     "lyrics_file": "songs/New_Song_lyrics.md",
     "subtitle": "Optional subtitle",
     "opening_message": "Optional opening message",
     "closing_message": "Optional closing message"
   }
   ```

   `path` is the lowercase URL segment and must be unique. The `subtitle`, `opening_message`, and `closing_message` fields can be omitted.
4. Run the validation tests:

   ```bash
   python3 -m unittest discover -s tests -p 'test_*.py' -v
   ```

5. Build into a new or empty output directory and check the generated page at `<output>/<path>/`:

   ```bash
   python3 scripts/build_site.py --output /tmp/rsee-site-check
   ```

The build validates the JSON, route uniqueness, MP3/Markdown paths and file types, lyric encoding, and required shared files before writing any pages. It refuses to overwrite a non-empty output directory. The same tests and build command run in the GitHub Pages workflow.

## Current implementation

- `experiences/songs.json` — recipient, title, asset paths, and optional messages.
- `templates/recipient.html` — shared page template.
- `scripts/build_site.py` — validation and static page generation.
- `assets/recipient.css` and `assets/recipient.js` — shared responsive presentation, native player status, and readable lyrics.
- `public/` — generated Pages artifact directory; ignored by Git.

The current runtime does not synchronize lyrics or analyze audio. The broader engine, collection, audio analysis, and lyric timing plans remain future work; this publishing foundation does not make a technology decision for those features.

## GitHub Pages status

The workflow at `.github/workflows/deploy-pages.yml` tests and builds the allowlisted static artifact. The five-page baseline at commit `2ee8332` deployed successfully through GitHub Actions. This local six-page publisher update, including Blaine, will become live after its workflow deployment succeeds.

The pages use `noindex` metadata, which discourages indexing but is not access control. Anyone who obtains a page URL can access its recording and lyrics.

## Project records

- [Development status](DEVELOPMENT_STATUS.md)
- [Project charter](PROJECT_CHARTER.md)
- [Repository structure](docs/REPOSITORY_STRUCTURE.md)
- [Changelog](CHANGELOG.md)
- [Architecture overview](docs/architecture/OVERVIEW.md)
