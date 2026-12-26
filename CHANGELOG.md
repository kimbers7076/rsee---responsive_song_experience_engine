# Changelog

All notable repository changes are recorded here. This project has not yet released an application.

## Unreleased — 2026-12-26

- Copied the owner-supplied `my_created_songs` folder into the repository and added Blaine's original recording and exact lyric lines as a sixth generated recipient page. The existing five routes and playback implementation are retained. The new reusable publishing build passes locally; this change has not been committed, pushed, or deployed.

## Unreleased — 2026-12-24

- Established the initial RSEE directory scaffold.
- Added project charter, status, repository structure, architecture overview, and initial architecture decision record.
- Added a repository README and documented the absence of application implementation and automated checks.
- Clarified permanent product exclusions, approval sequencing, repository remote status, and proposed playback/lyric/audio-analysis architecture relationships.
- Recorded human approval of the initial repository scaffold and documentation; the engine architecture remains pending separate approval.
- 2026-12-24: Added proposed planning requirements for line- and word-level lyric synchronization, current-line presentation with surrounding lyrics available, and combined real-time audio influence on visuals.
- 2026-12-24: Narrowed proposed initial architecture scope to one complete personalized experience per song package, clarified lyric timing and responsive presentation requirements, and deferred multi-track, multi-profile, alternate-style, and multi-experience generation capabilities.
- 2026-12-24: Recorded human-selected lyric presentation and synchronization behavior, including timestamp correction precedence, playback-position synchronization, and return to the active lyric after manual scrolling.
- 2026-12-24: Recorded human-selected real-time audio-reactive visual behavior, combined frequency/energy influence, lyric readability protection, and audio-analysis-driven timing.
- 2026-12-24: Added proposed responsive presentation requirements for mobile portrait, mobile landscape, desktop, and television, including automatic adaptation and uninterrupted playback/lyric synchronization.
- 2026-12-24: Recorded human-selected opening, playback, closing, and replay behavior for the personalized song experience.
- 2026-12-24: Added the proposed recipient collection model, including persistent shareable links, expandable categorized entries, browsing/filtering behavior, and boundaries for unresolved platform and presentation decisions.
- 2026-12-24: Recorded human approval of RSEE's two initial responsibilities and collection scope, including persistent recipient links, additions over time, and exclusion of public self-service and recipient-managed content workflows from initial scope.
- 2026-12-24: Clarified which recipient-collection requirements are approved product scope and which collection behavior and architecture decisions remain proposed or unresolved.
- 2026-12-24: Recorded four conceptual responsibilities selected for architecture planning and clarified collection, presentation, active experience, engine, and song-content boundaries without adding repository layers.
- 2026-12-24: Recorded dependency and ownership review findings, including engine independence from recipient/collection context, Presentation Layer navigation and rendering ownership, responsive continuity, and unresolved layout responsibility split.
- 2026-12-24: Recorded approved account-free recipient access and future compatibility goals for distribution, subscriptions, creator/customer accounts, and publishing; flagged the existing permanent accounts/database exclusion for human reconciliation.
- 2026-12-24: Recorded human approval that no accounts or database is an initial-release restriction rather than a permanent product exclusion; clarified future compatibility and retained account-free recipient collection access.
- 2026-12-24: Recorded approved initial publishing permissions for the RSEE owner or owner-authorized people, recipient browse/play-only permissions, and the separate future goal of authenticated creator publishing.
- 2026-12-25: Added the Lia's Song Milestone A local playback page and verified browser loading, play/pause/resume, seeking, progress/time display, and absence of JavaScript runtime exceptions. The original MP3 was not changed.
- 2026-12-25: Expanded Lia's Song into the first complete local experience prototype with lyrics loaded from the existing Markdown source, provisional contiguous section timing, section highlighting, Web Audio/Canvas-reactive visuals, an opening transition, completion state, and replay to the listener-initiated opening. Browser checks covered playback, seeking, analysis response, end/replay flow, and narrow/wide layouts. Timing and personal message wording remain provisional; Chrome revised its reported duration after a near-end seek, so the target sharing environment needs a duration check. No other songs or platform features were added.
- 2026-12-25: Replaced the elaborate Lia prototype as the current recipient direction with four simple standalone pages for Lia, Erica, Robin, and Ryan. Each page uses the original MP3, native audio controls, and visible lyrics from its existing Markdown source; visualizer and synchronization features are out of this delivery. Local Chrome checks passed for all four audio files, lyric loading, playback, pause/resume, seek, and mobile-width layout. Online hosting remains blocked until an authorized hosting account is available; no links are published.
- 2026-12-25: Added a GitHub Pages Actions workflow that packages only the four recipient pages, shared assets, MP3s, and Markdown lyrics. The repository is public, but the Pages site is not configured yet; an administrator must choose GitHub Actions under Settings → Pages → Build and deployment → Source before deployment and public URL verification.
- 2026-12-25: Added Peggy's original MP3 from the owner-supplied source folder, created Peggy's standalone page and Markdown lyric copy from the supplied ODT source, and extended the Pages artifact allowlist to include them. The display title is inferred from the audio/lyric filenames because the ODT contains no embedded title. Local Chrome checks passed for audio metadata, play/pause/resume, seeking, lyrics, and a 390px viewport.
- 2026-12-25: Replaced hand-maintained recipient HTML with one JSON experience list, one shared page template, and a Python standard-library build/validation script. Added unit tests and updated Pages Actions to validate, generate, then deploy an allowlisted artifact. The five routes and original page features are retained; this milestone does not implement lyric synchronization, audio analysis, or recipient collections.
- 2026-12-25: Began Lia-only word-level lyric synchronization. Added playback-driven seven-line window rendering, an interval timing format and validation, and a local editor that records word boundaries from the original player for human review. No timings are fabricated; Lia's synchronized page stays inactive until the complete timing file is reviewed and added.
