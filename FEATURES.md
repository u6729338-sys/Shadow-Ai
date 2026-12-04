# SHADOW AI — FEATURE SPECIFICATION

**Status:** Planned specification  
**Purpose:** Define expected behaviour before implementation.

A feature is not complete merely because it appears in the interface. It must be implemented, tested, and verified on the platforms it claims to support.

## 1. AI Conversations

### Intended behaviour
- Users can start, rename, search, and delete conversations.
- Messages appear in chronological order.
- The interface indicates when a response is being generated.
- Users can stop generation where supported.
- Network, provider, and timeout errors are explained clearly.
- Conversation history is stored locally by default.

### Acceptance checks
- A user can create and reopen a conversation.
- Messages remain in the correct order after restarting the app.
- Failed requests do not appear as successful AI responses.
- Deleting a conversation removes its locally stored messages.

## 2. Personality and Companion Behaviour

### Intended behaviour
- Users can select and customise the companion's personality.
- Tone and response style can adapt to the conversation context.
- The companion may display expressive states such as happy, curious, surprised, calm, or concerned.
- Expressions must be presented as simulated AI behaviour, not proof of human feelings or consciousness.
- Users can adjust or disable expressive behaviour.

### Acceptance checks
- Personality settings persist after restarting the app.
- The assistant follows the selected style within configured limits.
- Users can reset personalisation settings.

## 3. User-Controlled Memory

### Intended behaviour
- The system may save information only according to clear user controls and consent.
- Users can inspect, edit, and delete saved memories.
- Users can disable memory.
- Private mode should avoid saving conversation content to persistent memory.
- Memory retrieval should use relevant saved information, not unrelated details.

### Acceptance checks
- A user can view all saved memory entries.
- Editing and deleting an entry changes stored data.
- Disabled memory does not create new persistent memory entries.
- Private mode behaviour is covered by automated tests.

## 4. Voice Interaction

### Intended behaviour
- Users can start and stop speech input.
- The app requests microphone permission before recording.
- A clear indicator shows when the microphone is active.
- Recognised speech can be reviewed before sending, where practical.
- Responses can be spoken using an available text-to-speech voice.
- Users can select available voices and adjust speech speed.
- Users can interrupt spoken output.

### Acceptance checks
- Denied microphone permission is handled without crashing.
- The microphone indicator accurately reflects recording state.
- Speech recognition and speech output failures are communicated.
- Voice features are tested separately on supported Android and Windows configurations.

## 5. Anime Companion

### Intended behaviour
- Users can choose from available original or properly licensed characters.
- Users can customise supported appearance options.
- The companion supports idle and talking animation states.
- Facial expressions can respond to conversation state.
- Eye movement, blinking, and lip synchronisation may be added when technically supported.
- Users can reduce animation quality or disable animations for performance.

### Acceptance checks
- The selected character persists after restarting the app.
- Animation state changes do not block chat interaction.
- Rendering performance is measured on target devices.
- Unsupported animation features are not shown as completed.

## 6. Notes and Tasks

### Intended behaviour
- Users can create, view, edit, complete, and delete notes and tasks.
- Tasks may include due dates and reminder settings.
- Data is stored locally.
- Notifications are used only where platform permissions and capabilities allow.

### Acceptance checks
- Created items persist after restarting the app.
- Editing and deletion update the stored records.
- Reminder permission denial is handled gracefully.
- Due dates and times are displayed consistently.

## 7. Document Assistance

### Intended behaviour
- Users can select supported documents through the platform file picker.
- The app can extract text from supported file types.
- Users can request summaries or ask questions about extracted content.
- The app identifies when a document cannot be read.
- Imported files are not uploaded to an online service without clear user action and disclosure.

### Acceptance checks
- Supported formats are documented.
- Invalid, encrypted, or unsupported files produce clear errors.
- Extracted content is associated with the correct selected document.
- Large-file handling is tested.

## 8. Research and Online Tools

### Intended behaviour
- Online research is clearly marked as requiring internet access.
- Responses should provide source links when research sources are used.
- The app must distinguish retrieved information from generated explanation.
- Tools such as weather or translation must disclose when a network connection is required.

### Acceptance checks
- Offline state is handled clearly.
- Source links open the intended destination.
- Failed searches are not presented as successful research.

## 9. Offline Operation

### Intended behaviour
- Saved notes, settings, and locally stored conversation history remain accessible offline.
- The app clearly identifies which features require internet access.
- Local AI is a separate capability that requires a compatible model and sufficient device resources.
- The app must not claim to provide offline AI until a local model is installed and tested.

### Acceptance checks
- Core local data can be accessed with network access disabled.
- Online-only features show an appropriate offline state.
- Local model requirements and limitations are documented.

## 10. Android and Windows Support

### Android
Planned capabilities:
- Touch-friendly interface
- Android microphone permissions
- Notifications where supported
- File selection
- Optional floating companion, subject to Android system restrictions and user permission

### Windows
Planned capabilities:
- Resizable desktop interface
- Keyboard and mouse interaction
- File selection
- Desktop notifications where supported
- Optional system-tray or floating companion, subject to platform testing

### Acceptance checks
- Android and Windows builds are tested independently.
- Platform-specific limitations are documented.
- Unsupported operating-system features are not represented as available.

## 11. Privacy and Security

### Requirements
- No API keys or passwords in source code.
- Backend secrets are loaded from secure configuration.
- Microphone access is permission-based and visibly indicated.
- Users can inspect and delete saved memory and local data.
- Network communication uses secure transport in deployed environments.
- Logs must not expose credentials or sensitive conversation content.
- Data export and deletion behaviour must be documented.

### Acceptance checks
- Secret scanning and dependency checks are included in development workflows where practical.
- Permission denial and data deletion are tested.
- No sensitive credentials are committed to the repository.

## 12. Feature Status Definitions

Use only these status labels:

- **Planned:** Described but not implemented.
- **In progress:** Implementation has started.
- **Implemented:** Code exists, but verification may be incomplete.
- **Tested:** Relevant tests pass in the stated environment.
- **Verified:** Tested on the stated target platform and accepted against its requirements.
- **Blocked:** Cannot proceed until a dependency or decision is resolved.

Every status update should identify the platform and test evidence where applicable.
