# ADR-0002: Data-driven static recipient page generation

**Status:** Accepted for the current publishing implementation. This does not approve the broader RSEE architecture.

**Date:** 2026-12-25

## Context

The five recipient pages shared the same layout and browser behavior but were maintained as separate HTML files. Adding a song required copying and editing another page, which could cause layout or path drift.

## Decision

- Store recipient, title, route, asset paths, and optional messages in `experiences/songs.json`.
- Render all recipient pages with `templates/recipient.html`.
- Use `scripts/build_site.py` and only Python's standard library to validate configuration/assets and generate a static Pages artifact.
- Preserve the existing lowercase routes and shared CSS/player/lyrics runtime.
- Run validation and automated tests in the Pages workflow before artifact upload.

## Consequences

- Adding a recipient requires content files and one configuration record, not a hand-authored HTML file.
- Invalid routes, missing files, malformed configuration, and unsafe output replacement fail the build before deployment.
- Generated files are disposable output in ignored `public/`; the JSON and template are the page source of truth.
- The runtime remains static. This decision does not implement audio analysis, lyric timing/synchronization, recipient collections, authentication, or publishing management, and it does not settle the broader engine architecture.
