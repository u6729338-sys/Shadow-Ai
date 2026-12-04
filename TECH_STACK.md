# SHADOW AI — TECHNOLOGY STACK

## 1. Purpose

This document records the proposed technologies for SHADOW AI. Choices are initial decisions and may be revised when implementation or device testing reveals a better option.

## 2. Frontend Application

### Flutter
**Purpose:** Shared application code for Android and Windows.

Planned use:
- User interface and navigation
- Chat experience
- Settings and personalisation
- Companion presentation
- Local application state
- Platform-specific integrations through supported plugins

Platform-specific features must be tested separately on Android and Windows.

## 3. Backend

### Python
**Purpose:** Backend implementation language.

### FastAPI
**Purpose:** HTTP API for application services.

Planned responsibilities:
- Health checks
- AI provider communication
- Conversation services
- Memory services
- Authentication integration
- Sync services
- Assistant tool endpoints

The backend should be modular so that AI providers and storage implementations can be changed without rewriting the frontend.

## 4. Local Data Storage

### SQLite
**Purpose:** Initial local relational database.

Potential data:
- Conversations and messages
- User-approved memories
- Notes and tasks
- Application settings
- Companion preferences

Database migrations and backup/restore behaviour must be tested before release.

## 5. AI Integration

Use a provider-independent interface between SHADOW and AI services.

Requirements:
- Keep provider API keys on the backend.
- Load secrets from environment configuration or a secure secret store.
- Support timeouts and clear error handling.
- Record provider/model configuration without logging private credentials.
- Clearly distinguish online AI from local AI.

A local model runtime is a future decision. Select one only after evaluating target-device performance, model licensing, storage needs, and compatibility.

## 6. Voice

Evaluate platform-compatible speech services for:
- Speech-to-text
- Text-to-speech
- Voice selection
- Speech speed controls

Voice providers and plugins must be selected after checking Android and Windows support, privacy implications, offline availability, and licensing.

## 7. Companion Graphics

Use original or properly licensed character assets.

Evaluate animation formats and rendering approaches based on:
- Flutter compatibility
- Android performance
- Windows performance
- Facial expression support
- Lip-synchronisation requirements
- Asset size and memory use

Do not treat a static image as a completed animated companion.

## 8. Development and Source Control

### GitHub
**Purpose:** Source control and project collaboration.

Use:
- Git commits for change history
- Branches for isolated work
- Pull requests or reviewed changes for significant updates
- Issues for bugs and planned work
- GitHub Actions for automated checks

Never commit credentials, private signing keys, or personal data.

## 9. Testing

Planned testing tools:
- Python unit tests for backend logic
- Flutter tests for application logic and widgets
- API tests for backend endpoints
- GitHub Actions for repeatable automated checks
- Manual testing on real Android devices
- Separate Windows build and runtime testing

Exact test dependencies should be recorded in the relevant project manifests.

## 10. Initial Repository Layout

```text
Shadow-Ai/
├── README.md
├── ARCHITECTURE.md
├── ROADMAP.md
├── TECH_STACK.md
├── .gitignore
├── docs/
├── app/
├── backend/
└── .github/
    └── workflows/
```

## 11. Technology Decision Policy

Before adding a major dependency:
1. Confirm that it supports the required platforms.
2. Review maintenance status and documentation.
3. Check licensing and usage restrictions.
4. Consider privacy and security.
5. Evaluate performance on target devices.
6. Add a short decision record when the choice materially affects architecture.

## 12. Current Status

This document describes the proposed stack. It does not mean the application, backend, AI provider, voice system, or companion has already been implemented.
