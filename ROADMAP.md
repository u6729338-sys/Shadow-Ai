# SHADOW AI — DEVELOPMENT ROADMAP

**Project:** SHADOW AI  
**Target platforms:** Android and Windows  
**Status:** Initial development

This roadmap defines the intended development sequence. A milestone is complete only after its implementation has been tested and verified.

## Development Rules

- Build in small, reviewable changes.
- Keep the main branch stable.
- Use feature branches for substantial work.
- Do not commit API keys, passwords, signing keys, or private credentials.
- Add tests alongside new functionality.
- Document setup steps and known limitations.
- Never mark a planned feature as complete.
- Preserve working versions before major changes.

## Phase 0 — Repository and Project Foundation

- [ ] Establish the repository structure.
- [ ] Document architecture and technology decisions.
- [ ] Add `.gitignore`.
- [ ] Add contribution and development instructions.
- [ ] Set up automated checks with GitHub Actions.
- [ ] Define coding standards and test strategy.

**Exit criteria:** A clean repository with documented setup instructions and passing basic automated checks.

## Phase 1 — Application and Backend Skeleton

- [ ] Create the Flutter application structure.
- [ ] Confirm Android build configuration.
- [ ] Confirm Windows build configuration.
- [ ] Create the FastAPI backend structure.
- [ ] Add a health-check endpoint.
- [ ] Add configuration loading through environment variables.
- [ ] Add basic automated tests.
- [ ] Document how to run each component locally.

**Exit criteria:** The app shells build for the supported development environments, the backend starts, and its health check and tests pass.

## Phase 2 — Core Chat

- [ ] Build the chat interface.
- [ ] Add message composition and display.
- [ ] Add streaming-response support where the chosen provider supports it.
- [ ] Define a provider-independent AI interface.
- [ ] Add safe error and timeout handling.
- [ ] Keep provider credentials on the backend.
- [ ] Add conversation storage.
- [ ] Test chat flows and failure cases.

**Exit criteria:** A tested chat flow works with a deliberately configured AI provider. No provider integration should be represented as working before it is configured and tested.

## Phase 3 — Memory and Personalisation

- [ ] Add conversation history controls.
- [ ] Add user-approved memory creation.
- [ ] Add memory review, editing, and deletion.
- [ ] Add personality settings.
- [ ] Add private mode.
- [ ] Add data export and deletion tests.

**Exit criteria:** Users can inspect and control saved information, and tests verify that deletion and private mode behave as documented.

## Phase 4 — Voice Interaction

- [ ] Add microphone permission handling.
- [ ] Add speech-to-text integration.
- [ ] Add text-to-speech integration.
- [ ] Add selectable voices where supported.
- [ ] Add speech speed settings.
- [ ] Handle interruptions and recognition errors.
- [ ] Show clear microphone and listening status.

**Exit criteria:** Voice input and output are tested on supported devices, with permissions and limitations documented.

## Phase 5 — Anime Companion

- [ ] Establish an original character asset pipeline.
- [ ] Add character selection and customisation.
- [ ] Add idle and talking animations.
- [ ] Add facial expressions.
- [ ] Add eye movement and blinking.
- [ ] Investigate lip synchronisation.
- [ ] Profile rendering and battery performance.

**Exit criteria:** The companion renders and animates reliably on supported hardware. Unsupported animation features remain clearly labelled.

## Phase 6 — Assistant Tools

- [ ] Notes
- [ ] Tasks and reminders
- [ ] Calculator and unit conversion
- [ ] Study assistance
- [ ] Document import and summarisation
- [ ] Online research with source links
- [ ] Notifications where supported

**Exit criteria:** Each tool has tests, error handling, and clear permission requirements.

## Phase 7 — Offline Capabilities

- [ ] Define which features work without internet.
- [ ] Add local storage and offline access to saved data.
- [ ] Evaluate local AI model options against device requirements.
- [ ] Add model download and storage management if feasible.
- [ ] Display online/offline status accurately.
- [ ] Test behaviour without network access.

**Exit criteria:** Offline features are verified on target hardware. Do not claim offline AI until a local model is integrated and tested.

## Phase 8 — Synchronisation and Release Preparation

- [ ] Design optional account and sync services.
- [ ] Secure communication and authentication.
- [ ] Add conflict handling for synced data.
- [ ] Add backup and restore.
- [ ] Test Android and Windows separately.
- [ ] Review privacy, security, accessibility, and performance.
- [ ] Prepare release notes and known-issues documentation.

**Exit criteria:** Sync and release features pass documented tests. Any unsupported platform or feature is disclosed.

## Version Milestones

| Milestone | Intended scope |
|---|---|
| 1.0 | Repository, app/backend foundation, and core architecture |
| 1.1 | AI chat, history, and user-controlled memory |
| 1.2 | Voice interaction and companion foundation |
| 1.3 | Assistant tools and document support |
| 1.4 | Windows support and cross-device sync |
| 2.0 | Expanded offline AI and advanced companion capabilities |

Version numbers are planning targets, not claims of completed functionality.

## Progress Reporting

For every milestone, record:
- Implemented features
- Tests executed and their results
- Supported platforms and devices
- Known bugs and limitations
- Security or privacy considerations
- Changes needed before the next milestone
