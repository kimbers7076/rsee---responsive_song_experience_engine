# RSEE — Personal Song Pages

The current recipient-facing deliverable is five simple, standalone song pages. Each page shows one recipient's name, that song's title, a native browser audio player for the original MP3, and the complete written lyrics below the player. The lyric wording is loaded from the song's Markdown source.

The pages have no shared song directory or links to one another. They use a warm responsive layout, require no account or installation, and include `noindex` metadata to discourage search indexing. An unlisted link is not password protection: anyone who obtains a link may access the page and recording.

## Current implementation

- Lia: `lia/`
- Erica: `erica/`
- Robin: `robin/`
- Ryan: `ryan/`
- Peggy: `peggy/`

The root page does not list recipients or songs. The pages use plain HTML, CSS, JavaScript, native audio controls, and no added dependencies.

## Local preview

Serve the repository through HTTP. The server must support byte-range requests for reliable MP3 seeking. A server without byte-range support may play the audio but fail to seek correctly.

## Hosting status

GitHub Pages is the selected host. The deployment workflow at `.github/workflows/deploy-pages.yml` assembles only the five recipient pages, their shared CSS/JavaScript, and the five MP3/lyric pairs. It does not publish the ODT lyric sources or project documentation. The Pages site is not live yet: an administrator must set **Settings → Pages → Build and deployment → Source** to **GitHub Actions**. Until the workflow completes successfully, the expected project-site base is `https://kimbers7076.github.io/rsee---responsive_song_experience_engine/`, but the recipient URLs are not verified or ready to share.

The pages include `noindex` metadata, which asks search engines not to index them. It is not access control; anyone who obtains a recipient URL can open that page and recording.

## Project records

- [Development status](DEVELOPMENT_STATUS.md) — current implementation and verification.
- [Project charter](PROJECT_CHARTER.md) — earlier broader product scope and the current-delivery clarification.
- [Changelog](CHANGELOG.md) — dated project changes.
- [Repository structure](docs/REPOSITORY_STRUCTURE.md) — repository map.

Earlier architecture documents record a broader reusable-engine and collection plan. That plan is deferred for this five-page delivery and does not require lyric synchronization, visuals, accounts, databases, or publishing infrastructure here.
