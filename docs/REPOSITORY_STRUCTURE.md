# Repository Structure

This document describes the current scaffold. Directories marked as planned contain only `.gitkeep` placeholders; they do not contain implemented application code.

```text
.
├── README.md
├── PROJECT_CHARTER.md
├── DEVELOPMENT_STATUS.md
├── CHANGELOG.md
├── docs/
│   ├── REPOSITORY_STRUCTURE.md
│   └── architecture/
│       ├── OVERVIEW.md
│       └── decisions/
│           └── ADR-0001-initial-scaffolding.md
├── src/
│   ├── app/
│   └── engine/
│       ├── audio/
│       ├── lyrics/
│       ├── visuals/
│       └── responsive/
├── songs/
└── tests/
```

## Directory responsibilities

- `src/app/` — planned Presentation Layer for collection browsing, experience selection, navigation (including return to a collection), and user-facing composition and rendering. It does not own playback or lyric synchronization.
- `src/engine/` — planned reusable engine behavior for active experiences, independent of a specific song, recipient, or collection. It operates on supplied song-specific content and does not own collection navigation/management or song-specific content.
- `src/engine/audio/` — planned playback and audio-analysis responsibilities.
- `src/engine/lyrics/` — planned lyric timing and synchronization responsibilities.
- `src/engine/visuals/` — planned visual rendering and gradient responsibilities.
- `src/engine/responsive/` — planned responsive behavior across display classes. Playback and lyric synchronization must continue across layout changes; the division of individual layout responsibilities between engine and Presentation Layer remains unresolved.
- `songs/` — planned song-specific content for individual complete experiences, including associated audio, lyric timing, opening and closing messages, and song-specific presentation content. This content is supplied to the reusable engine and is distinct from reusable presentation behavior. No song content is present.
- `tests/` — planned automated test organization; no framework or tests are present.
- `docs/architecture/` — architecture proposals and decisions.

## Future organization

Additional structure (for example, public web assets, fixtures, or test subdivisions) should be added when the approved implementation architecture needs it. Avoid creating empty layers without a concrete use.

Recipient collections, individual song experiences, the reusable engine, and the presentation layer are conceptual responsibilities selected for architecture planning. They do not require four separately deployed components or applications, and this scaffold does not add directories or implementation layers solely to represent them. Collection references and link representation, along with the technical mechanism for adding prepared experiences under the approved owner/authorized-person rule, remain undecided.

The conceptual dependency is from collection selection through the Presentation Layer to an active experience operated by the engine. The engine does not need recipient or collection ownership information. No circular dependencies or additional responsibility/directory are currently identified. The four boundaries and their detailed ownership remain proposed for planning, not approved architecture.
