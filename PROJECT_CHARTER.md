# Project Charter

## Current delivery direction — 2026-12-25

For the current recipient delivery, the six simple pages for Lia, Erica, Robin, Ryan, Peggy, and Blaine are generated from one JSON configuration and a shared HTML template. Each generated page shows the recipient and song title, a native player for the original MP3, and complete static lyrics from a Markdown source. No lyric synchronization, visualizer, animation, collection browsing, account, or publishing interface is part of this delivery. Peggy's display title is inferred from the audio and lyric filenames because the ODT lyric source has no title. The earlier broader product and architecture plan below is deferred for this work and does not block these pages.

## Purpose

RSEE (Responsive Song Experience Engine) is intended to be a reusable, responsive browser-based application for turning individual songs into personalized listening experiences. It is planned to combine audio playback, synchronized lyrics, and visuals that respond to audio characteristics.

## Established requirements

- Support MP3 playback and lyrics synchronized with a song.
- Provide real-time RGB-style gradient visuals influenced by bass, midrange, high-frequency content, and overall audio energy.
- Adapt presentation to mobile portrait, mobile landscape, desktop, and television displays.
- Support personalized opening dedications and closing messages.
- Allow additional songs to be added through song-specific configurations and assets without rewriting shared engine behavior.
- Keep the engine independent of any individual song or artist.
- Keep development incremental, documented, traceable, and within this repository.
- Do not publish or deploy, change repository settings, add personal song material, or implement application functionality during initial scaffolding.
- Require human review and approval before later development phases.

## Objectives

1. Establish a clear repository and documentation foundation.
2. Plan a reusable engine architecture and define its boundaries before implementation.
3. Build and validate approved capabilities incrementally in later phases.

## Scope

The intended product scope includes browser audio playback, lyric synchronization, audio analysis, responsive visual presentation, personalized opening and closing messages, reusable per-song content/configuration, and presentation of prepared experiences within recipient collections. The experience is a responsive browser-based application.

### Approved initial product responsibilities

RSEE's two initial responsibilities are to create and prepare individual song experiences and to present those experiences within each recipient's growing personal collection. Each recipient's collection has a persistent, shareable link; additional experiences can be added over time without changing that link.

The approved collection product requirements also establish that a collection can contain multiple individual experiences and each entry represents one complete song experience. These product requirements do not approve how collections, links, entry browsing, or entry details are architected.

RSEE is not initially intended to be a public self-service platform. Public registration, recipient-managed accounts, user uploads, and a complex content-management system are not initial requirements. Initial-release publishing is limited to the RSEE owner or someone explicitly authorized by the owner. Recipients may browse and play experiences in their collections, but cannot upload, edit, or publish experiences. Publishing permissions are separate from recipient collection access. The technical publishing mechanism remains to be designed; no hosting, storage, authentication, access-control, or collection-management technology is selected.

### Approved initial recipient access

Recipients do not need accounts, usernames, or passwords to access a collection. Each recipient has a persistent, unlisted, shareable collection link; anyone possessing the link can access that collection. Collections are not publicly listed or searchable. A link may be forwarded, and access is based on possession of the link. Only the RSEE owner or someone explicitly authorized by the owner may add prepared experiences. Recipients may browse and play experiences, but cannot upload, edit, or publish them. Publishing permissions are separate from recipient access.

### Future compatibility goal, not initial-release scope

RSEE should be architected with the potential to expand beyond the initial private, link-based experience. Future versions may support authenticated creators managing and publishing experiences through their own accounts. Future versions may also introduce other user accounts, use a database if needed, distribute an application, or offer subscription services. These are compatibility goals only, not approved initial-release features. They do not authorize creator accounts, subscription management, payment processing, a publishing interface, or application distribution in the initial release. Account-free recipient access must remain supported even if future versions introduce creator accounts.

Collection presentation, category-filtering behavior, browsing behavior, and entry-detail behavior remain proposed or unresolved. The engine architecture, interfaces, data formats, and runtime relationships also remain pending architecture review and approval.

### Product exclusions

The product is not intended to include:

- A native mobile application.
- Video or image processing.
- Slideshows or AI-generated imagery.
- Complex animation sequences.
- Server-side audio processing.

These exclusions describe product scope. They are distinct from the initial-release restrictions below and temporary scaffolding limitations.

### Initial-release restrictions

- No user accounts.
- No recipient usernames or passwords.
- No database.
- Recipient collections remain accessible through persistent, unlisted, shareable links. Possession of a link grants access; collections are not publicly listed or searchable.

Recipient access and creator/operator publishing permissions are separate concerns. The initial publishing authorization rule is approved, but its technical mechanism remains unresolved. No future account, database, subscription, payment, distribution, or controlled-publishing mechanism has been selected.

## Guiding principles

- Separate reusable engine responsibilities from song-specific content.
- Prefer a small, understandable technology footprint.
- Keep documentation synchronized with changes and distinguish plans from delivered behavior.
- Preserve reviewable Git history and avoid unrelated changes.
- Treat accessibility, responsive behavior, and browser limitations as architecture topics to resolve before implementation.

## Temporary scaffolding limitations

This repository currently contains no application behavior, dependencies, personal songs, lyrics, audio, or deployment setup. These describe the current scaffolding state and do not add permanent product exclusions.

## Approval sequence

1. Review and approve the reusable Song Experience Engine architecture before implementation begins.
2. After architecture approval, conduct implementation in incremental phases.
3. Review and approve each subsequent implementation phase before proceeding to the next phase.

Technology selection, component contracts, audio-analysis approach, lyric data format, accessibility requirements, and testing strategy remain open for architectural review.
