# Architecture Overview

**State: Proposed; pending human review and approval.** This document describes intended boundaries, not implemented behavior.

## Established product requirements

RSEE is intended to combine song playback, synchronized lyrics, responsive presentation, personalized opening/closing messages, and audio-responsive gradient visuals. Song-specific content should be separable from reusable engine behavior.

## Approved product-scope boundary

RSEE has two initial responsibilities:

1. Create and prepare individual song experiences.
2. Present those experiences within each recipient's growing personal collection.

Each recipient's collection has one persistent, shareable link. Additional prepared experiences can be added to that collection over time without changing the link.

Approved recipient-collection product requirements are:

- RSEE prepares individual song experiences.
- RSEE presents experiences within recipients' growing collections.
- Each recipient has a persistent, shareable collection link.
- A collection can contain multiple individual experiences.
- Additional experiences can be added without changing the recipient's link.
- Each collection entry represents one complete song experience.

RSEE is not initially intended to be a public self-service platform. Initial scope does not require public registration, recipient-managed accounts, user uploads, or a complex content-management system. The approved initial publishing permissions are specified below; the technical mechanism remains to be designed.

This product-scope boundary is human-approved. It does not approve an implementation architecture or decide how authorization, collection updates, hosting, storage, or access control will work.

### Approved initial recipient access

Recipients do not need accounts, usernames, or passwords to access a collection. Each recipient has a persistent, unlisted, shareable collection link. Anyone possessing the link can access the collection; links may be forwarded. Collections are not publicly listed or searchable. Only the RSEE owner or someone explicitly authorized by the owner may add prepared experiences to collections. Recipients may browse and play experiences but cannot upload, edit, or publish them. Publishing permissions are separate from recipient collection access.

### Future compatibility goal

RSEE should be architected with the potential to expand beyond the initial private, link-based experience. Future versions may support authenticated creators managing and publishing experiences through their own accounts. Future versions may also introduce other user accounts, use a database if needed, distribute an application, or offer subscription services. These are compatibility goals only, not approved initial-release features. They do not bring creator accounts, subscription management, payment processing, a publishing interface, or application distribution into initial-release scope. Account-free recipient access must remain supported even if future versions introduce creator accounts.

The previous scope conflict is resolved: the no-accounts/no-database restriction applies to the initial release, not permanently. This classification does not select a database or any account, authentication, hosting, subscription, or distribution technology.

## Conceptual responsibilities selected for architecture planning

The following four responsibilities were selected for architecture planning. They are conceptual boundaries, not approved implementation architecture, and do not require four separately deployed components or applications.

1. **Recipient Collection:** Organizes references to a recipient's individual song experiences.
2. **Individual Song Experience:** Contains the song-specific content required for one complete experience, including its audio, lyric timing, opening and closing messages, and presentation content.
3. **Reusable RSEE Engine:** Provides shared playback, lyric synchronization, audio analysis, visual behavior, and responsive behavior.
4. **Presentation Layer:** Handles collection browsing, experience selection, navigation, and the user-facing playback presentation.

The collection contains references to complete individual experiences. The Presentation Layer selects an experience from the collection and opens it, and handles return navigation. An Individual Song Experience owns its song-specific content, including its presentation content. The Presentation Layer owns shared collection browsing, navigation, and user-facing composition and rendering; it does not thereby own the experience's song-specific content. The Reusable RSEE Engine operates the active experience using that content.

The reusable engine operates an individual active experience using its song-specific content without needing to know the recipient or collection that contains it. Playback and lyric synchronization remain engine responsibilities. Responsive behavior must preserve playback and lyric synchronization across layout changes; the division of individual layout responsibilities between the engine and Presentation Layer remains unresolved. Collection navigation and management are outside the playback engine, and song-specific content does not belong inside it.

No circular dependencies were identified in this conceptual model. No additional architectural responsibility or repository directory is currently required. The four conceptual responsibilities remain appropriate for the initial scope. The technical mechanism for adding prepared experiences under the approved publishing permissions remains unresolved.

These conceptual boundaries do not imply recipient-managed accounts. Recipient collection access and creator/operator publishing permissions are separate concerns. The initial authorization rule is approved, while its technical publishing mechanism remains unresolved. Hosting, storage, access control, authentication, and the technical representation of collections and links remain undecided.

## Proposed requirements selected for planning

The following requirements have been selected by the human reviewer for architecture planning. They are proposed planning inputs and do not constitute approval of the overall architecture or implementation.

### Proposed or unresolved collection architecture and behavior

- How collections and persistent links are technically represented and maintained remains undecided.
- Hosting, storage, authentication, and access control remain unresolved; no technologies have been selected.
- The technical mechanism for authorized people to prepare, add, publish, and maintain experiences remains undecided; no implementation approach has been approved.
- List/grid presentation and category-filtering behavior remain proposed and unresolved. Earlier examples such as All, Birthday, and Christmas are planning examples, not approved behavior.
- Collection browsing and entry-detail behavior remain proposed and unresolved.
- The collection product requirements above do not approve a collection architecture.

- **Core product model:** One song package produces one complete personalized song experience: a personalized opening dedication or introduction, one MP3 audio track with synchronized lyrics and real-time audio-reactive visuals, and a personalized closing message.
- **Package contents:** Each song package contains exactly one primary audio track, one opening message, and one closing message.
- **Lyric synchronization:** Support both line-level and word-level timestamps. Word-level synchronization requires individual timing for each word while preserving the grouping of words into their corresponding lyric lines. Timestamps may be entered manually or generated automatically and then corrected by a human; human-reviewed corrections take precedence over automatically generated timestamps. Synchronization follows the actual audio playback position.
- **Lyric presentation:** Display the current lyric line prominently while keeping surrounding lyric lines visible for context. If a listener manually scrolls away from the active lyric, the display automatically returns to the currently active lyric; manual scrolling does not permanently interrupt synchronization.
- **Visual response:** Visuals respond in real time to actual audio playback using browser audio analysis. Bass frequencies influence deeper visual pulses; midrange frequencies influence gradient movement and color shifts; high frequencies influence brightness and highlights; and overall audio energy influences visual intensity and movement. These influences work together as one combined visual system. Lyrics remain readable and visually prominent, and visual effects must not interfere with lyric readability. Visual behavior is driven by audio analysis rather than manually assigned emotional or visual timelines.
- **Responsive presentation:** RSEE delivers one song experience that adapts to the available display. Mobile portrait uses a compact layout with prominent current lyrics and background visuals. Mobile landscape reorganizes the layout to use the wider display. Desktop supports a larger lyric presentation, surrounding lyric context, and expansive visuals. Television presentation prioritizes large, readable lyrics and visuals suitable for viewing at a distance. Layout adaptation responds automatically to available screen dimensions and orientation changes. Layout changes must not interrupt, restart, or desynchronize audio playback or lyric synchronization. These are responsive layouts of one experience, not separate song versions or presentation profiles.
- **Opening, playback, closing, and replay:** Show the personalized opening dedication before playback; the listener starts playback when ready. Fade the opening presentation as song playback begins. The single MP3 track then plays with synchronized lyrics and real-time audio-reactive visuals, and responsive layout changes must not interrupt playback or synchronization. After the audio track finishes, show the personalized closing message and keep it visible until the listener leaves or chooses replay. Replay returns the experience to its opening state and allows the song to be played again.

## Deferred expansion possibilities

The following possibilities are explicitly deferred and must not drive the initial architecture or implementation:

- Multiple audio tracks or alternate mixes in one song package.
- Multiple presentation profiles for the same song.
- Alternate musical styles or arrangements within one package.
- A system for generating multiple experiences from one song.

These may be reconsidered as future expansion, but are outside the initial architecture scope.

Responsive layout behavior is a proposed requirement. Its implementation details, including specific CSS and framework choices, remain undecided.

## Proposed high-level boundaries

```text
 Recipient Collection
   └── references complete Individual Song Experiences
                         │ select/open
                         ▼
 Presentation Layer
   ├── collection browsing and navigation
   └── selects active experience and presents its content
                         │ operates selected experience
                         ▼
 Reusable RSEE Engine
   ├── audio playback ───────────────┐
   ├── lyric synchronization ────────┴── coordinated to playback
   ├── real-time audio analysis ───────── informs visual behavior
   └── visual behavior
```

The diagram is a proposed conceptual view of the four planning responsibilities. The Presentation Layer selects and opens an experience, while that experience owns its song-specific content and the Engine operates it. It distinguishes collection navigation from engine behavior; playback from analysis; and song-specific content from reusable behavior. Responsive presentation must preserve playback and lyric synchronization, while the division of layout responsibilities between the Engine and Presentation Layer remains undecided. The engine is independent of recipient and collection ownership. The diagram does not specify detailed interfaces, data formats, runtime relationships, or deployment units. Those remain undecided.

## Open architecture questions

- Which browser capabilities and fallback behavior are required for audio analysis?
- What lyric timing format and authoring workflow should be supported?
- How should song configuration reference audio and other assets?
- What accessibility behavior is required for lyrics, motion, contrast, and playback controls?
- What responsive breakpoints and television interaction assumptions should guide presentation?
- Which lightweight build approach, if any, best fits the product and team workflow?
- What test layers and browser coverage are appropriate?

## Not implemented

There is no selected framework, package manager, build configuration, application code, audio pipeline, lyric synchronizer, visualizer, responsive UI, song schema, or test suite. The scaffold deliberately adds no runtime dependencies.

All architecture boundaries and relationships shown above remain proposed pending human review and approval. No implementation approach or technology choice has been selected.
