# Build UnseenAI — Cross-Platform Invisible AI Desktop Assistant

You are an expert senior desktop application engineer, UI/UX designer, AI integration engineer, and security engineer.

Build a production-quality cross-platform desktop application called **UnseenAI**.

The application must run on:

- Windows 10/11
- macOS
- Apple Silicon Macs
- Intel Macs where practical

The primary purpose of UnseenAI is to provide a fast AI assistant that can understand what the user is currently doing on their computer while keeping the assistant interface unobtrusive and, where the operating system permits, excluded from normal screen-sharing/capture.

The application must support both:

1. **Local AI models through LM Studio**
2. **Cloud AI models through OpenRouter**

The architecture must make it easy to add additional providers later.

---

# 1. Core Product Concept

UnseenAI should behave as a desktop AI assistant that can be summoned with a global keyboard shortcut.

The user should be able to:

- Ask questions
- Analyze selected text
- Analyze clipboard contents
- Analyze screenshots
- Ask about the current screen
- Rewrite text
- Summarize content
- Explain errors
- Help with coding
- Generate responses
- Use AI while working in other applications

The application should feel extremely fast and lightweight.

Do NOT make it feel like a traditional large chat application.

The primary interaction should be a compact floating AI interface.

---

# 2. Application Name

Name:

**UnseenAI**

Use this name throughout the UI, application metadata, window title, installer, and branding.

Create a clean modern logo/icon concept for UnseenAI.

The visual identity should communicate:

- invisible
- private
- AI
- discreet
- modern

Avoid copying ParaKit's branding or UI exactly.

The application should be inspired by the concept of an invisible desktop AI assistant, but the implementation, UI, branding, code, and architecture must be original.

---

# 3. Technology Stack

Prefer:

- Tauri + React + TypeScript

or, if there is a strong technical reason:

- PySide6

Choose whichever provides the best combination of:

- Windows support
- macOS support
- low memory usage
- global hotkeys
- transparent/floating windows
- system tray
- screen capture
- clipboard integration
- keyboard shortcuts
- native OS integration
- reliable packaging

Explain the choice briefly before implementation.

Do NOT use Electron unless there is a compelling technical reason.

---

# 4. Architecture

Create a modular provider architecture.

The application should NOT contain provider-specific logic throughout the UI.

Use an abstraction similar to:

AIProvider
├── LMStudioProvider
├── OpenRouterProvider
└── Future providers

The UI should communicate with a common provider interface.

For example:

sendMessage()
streamResponse()
listModels()
testConnection()
getProviderStatus()

The user should be able to change providers without changing the rest of the application.

---

# 5. LM Studio Integration

Implement full LM Studio support.

LM Studio can act as a local LLM API server and exposes OpenAI-compatible endpoints.

Default LM Studio base URL:

http://localhost:1234/v1

Use the OpenAI-compatible API architecture.

Default chat endpoint:

http://localhost:1234/v1/chat/completions

Model discovery:

GET http://localhost:1234/v1/models

Do NOT hardcode a specific model name.

The application must automatically query LM Studio for available models.

Example workflow:

1. User opens UnseenAI.
2. UnseenAI checks whether LM Studio is reachable.
3. Query the available models.
4. Display the available models in the model selector.
5. User selects a model.
6. UnseenAI sends requests to that model.

Support streaming responses.

The user should see tokens appearing progressively rather than waiting for the entire response.

Allow the user to configure:

- Base URL
- API key if required
- Model
- Temperature
- Maximum output tokens
- Context-related settings where supported

Default:

Base URL:
http://localhost:1234/v1

API key:
not required by default

Make the base URL editable because the user may run LM Studio on another computer or port.

Also support a "Test Connection" button.

Connection states:

🟢 Connected
🟡 Connecting
🔴 Offline

If LM Studio is unavailable, do not crash the application.

Display a useful error such as:

"LM Studio is not reachable. Start the LM Studio server or choose another provider."

---

# 6. OpenRouter Integration

Implement OpenRouter support.

Use the OpenRouter API.

Default base URL:

https://openrouter.ai/api/v1

Chat endpoint:

/chat/completions

Models endpoint:

/models

The application must allow the user to enter their own OpenRouter API key.

NEVER hardcode an API key.

NEVER send the API key to an external backend owned by UnseenAI.

Store credentials securely using the operating system's secure credential storage/keychain where possible.

Support:

- model discovery
- model selection
- streaming
- temperature
- max tokens
- connection testing
- provider status

The user should be able to select any model available through OpenRouter.

Do NOT hardcode only GPT, Claude, Gemini, or any other particular model.

Instead, retrieve available models dynamically.

Display useful model metadata where available:

- model name
- provider
- context length
- pricing
- capabilities

Allow the user to search/filter models.

Example:

OpenRouter
├── Claude
├── GPT
├── Gemini
├── Qwen
├── DeepSeek
└── Other available models

Do not assume these models will always exist. Populate the list dynamically from the API.

---

# 7. Provider Selector

Create a simple provider/model selector.

Example:

Provider:
[ Local — LM Studio ▼ ]

Model:
[ Gemma / Qwen / DeepSeek ▼ ]

or:

Provider:
[ OpenRouter ▼ ]

Model:
[ Select model... ▼ ]

The selected provider and model should persist between sessions.

Include a quick provider switch.

Example:

LOCAL
Gemma 4

CLOUD
Claude

The user should be able to switch between local and cloud inference without restarting the application.

---

# 8. Privacy Architecture

Privacy is one of the core features of UnseenAI.

Clearly distinguish:

LOCAL MODE

Data stays on the user's machine except for communication with the configured local inference server.

CLOUD MODE

Relevant information is sent to the configured cloud provider.

Always clearly show which mode is active.

For example:

● LOCAL
Nothing sent to the cloud

or:

● CLOUD
Using OpenRouter

Never silently send screen captures or clipboard data to a cloud provider.

Before sending sensitive screen content to a cloud provider, provide a clear visual indication.

---

# 9. Invisible / Screen-Share-Aware UI

This is a critical feature.

The UnseenAI assistant window should be designed as a discreet floating overlay.

The user should be able to see the assistant locally while working.

Where supported by the operating system and capture API, configure the window so it can be excluded from screen capture/screen sharing.

On Windows investigate and implement the appropriate Windows display-affinity/capture-exclusion APIs.

On macOS investigate the appropriate native screen-capture/window-sharing APIs and implement the strongest supported exclusion behavior.

IMPORTANT:

Do not falsely claim that the window is invisible to every possible screen recorder.

Different capture mechanisms can behave differently.

The UI should have a setting:

"Hide from screen capture"

ON by default where supported.

Show a small explanation:

"Attempts to exclude UnseenAI from supported screen-sharing and capture methods."

Also support:

"Normal visibility"

for users who want the assistant captured normally.

---

# 10. Global Hotkey

Implement a global keyboard shortcut.

Default:

Windows:
Ctrl + Space

macOS:
Cmd + Space

However, detect conflicts and allow the user to change the shortcut.

When activated:

- show the UnseenAI overlay
- focus the input field
- preserve the current application
- allow immediate typing

The assistant should disappear/minimize when:

- Escape is pressed
- user clicks outside if configured
- the hotkey is pressed again

Add a setting for overlay behavior.

---

# 11. Clipboard Intelligence

Allow the user to send clipboard contents to UnseenAI.

Examples:

User copies:

"TypeError: Cannot read properties of undefined"

Then opens UnseenAI.

The app can automatically recognize that clipboard content exists.

Provide actions:

- Explain
- Rewrite
- Summarize
- Translate
- Analyze
- Ask AI

Do not automatically send clipboard contents without user action unless the user explicitly enables an automation setting.

---

# 12. Screenshot / Screen Understanding

Implement screen capture functionality.

Provide:

"Ask about screen"

The user can:

1. Press the hotkey.
2. Select "Capture Screen".
3. Capture the entire screen or a selected region.
4. Send the image to the currently selected AI provider if that provider supports vision.

Allow:

- full-screen capture
- region capture
- active-window capture where supported

Before sending an image, clearly indicate whether it is going to:

LOCAL

or:

CLOUD

Do not assume every local model supports vision.

Detect model capabilities where possible.

If the selected model cannot process images, explain that clearly.

---

# 13. Main Interface

Create a minimalist modern UI.

Primary window:

┌───────────────────────────────────────┐
│ UnseenAI                 ● LOCAL   ⚙  │
├───────────────────────────────────────┤
│                                       │
│             Ask anything...           │
│                                       │
│                                       │
├───────────────────────────────────────┤
│ 📎  🖼  📋             Model: Gemma ▼ │
└───────────────────────────────────────┘

The interface should be:

- dark
- minimal
- compact
- modern
- keyboard-first
- distraction-free

Avoid excessive gradients, giant cards, unnecessary animations, or clutter.

---

# 14. Chat History

Support conversations.

Allow:

- new conversation
- rename conversation
- delete conversation
- search conversations
- clear history

For LOCAL mode, store conversations locally.

For CLOUD mode, do not create an UnseenAI cloud database.

The application should be capable of operating without an UnseenAI backend.

---

# 15. Context Controls

Provide explicit context controls.

Example:

Context:

☐ Screen
☐ Clipboard
☐ Selected text
☐ Screenshot
☐ Current application

The user should know exactly what context is being sent.

Add:

"Clear context"

button.

Never secretly collect everything.

---

# 16. Settings

Create a comprehensive settings window.

Sections:

### General

- Start with system
- Global hotkey
- Overlay behavior
- Theme
- Language

### AI Providers

LM Studio
- Enabled
- Base URL
- API key
- Connection test

OpenRouter
- Enabled
- API key
- Base URL
- Connection test

### Model

- Provider
- Model
- Temperature
- Max tokens
- Streaming
- System prompt

### Privacy

- Hide from screen capture
- Clipboard permissions
- Screen capture permissions
- Store chat history
- Clear stored data

### Shortcuts

- Open UnseenAI
- Capture screen
- Ask about clipboard
- Hide window

### Advanced

- Debug logging
- API timeout
- Retry count
- Request logging
- Reset configuration

---

# 17. System Tray

UnseenAI should run primarily as a background desktop application.

Add a system tray/menu bar icon.

Tray menu:

Open UnseenAI
Ask about Clipboard
Capture Screen
Switch Provider
Settings
Pause Assistant
Quit

On macOS, use the menu bar appropriately.

On Windows, use the system tray.

---

# 18. Startup Behavior

Allow:

"Launch UnseenAI when computer starts"

If enabled, UnseenAI should start minimized to the tray/menu bar.

Do not automatically open the main interface.

---

# 19. Error Handling

Every API operation must have proper error handling.

Handle:

- LM Studio offline
- no model loaded
- invalid API key
- OpenRouter rate limit
- network failure
- timeout
- unsupported image input
- invalid model
- malformed API response
- context too large
- provider unavailable

Never show raw stack traces to normal users.

Provide useful human-readable errors.

Include a "Copy technical details" option.

---

# 20. Performance

UnseenAI should remain lightweight.

Do not continuously capture the screen.

Do not continuously send data to AI providers.

Do not poll the screen unnecessarily.

Only capture information when explicitly requested.

Use asynchronous/non-blocking API calls.

Use streaming responses.

The UI must remain responsive while the AI is generating.

---

# 21. Security

Security requirements:

- Never hardcode API keys.
- Store API keys using OS secure storage.
- Never send credentials to an UnseenAI server.
- Do not create a backend unless absolutely necessary.
- Avoid telemetry by default.
- Make telemetry opt-in if ever added.
- Do not collect screen contents.
- Do not collect clipboard contents automatically.
- Do not upload screenshots without explicit user action.
- Sanitize logs so API keys and sensitive content are not written to log files.

---

# 22. Offline Operation

UnseenAI must remain usable in local mode without internet access.

If LM Studio is running locally:

Internet should NOT be required.

The application should clearly show:

"Offline / Local AI"

when using LM Studio.

OpenRouter obviously requires internet connectivity.

---

# 23. Model Capability Detection

Implement a provider/model capability abstraction.

For each model, track capabilities where available:

- text
- vision
- tools
- streaming
- reasoning
- context length

The UI should adapt accordingly.

For example:

If the selected model does not support vision:

"Screen analysis unavailable for this model."

Do not allow an invalid request to be sent.

---

# 24. Future Provider Architecture

Design the provider system so additional providers can easily be added later.

Potential future providers:

- OpenAI
- Anthropic
- Google Gemini API
- Ollama
- custom OpenAI-compatible endpoint
- local llama.cpp server

Do NOT implement all of these now.

Only implement:

1. LM Studio
2. OpenRouter

But make the architecture extensible.

---

# 25. Custom OpenAI-Compatible Provider

Add a future-ready provider abstraction for custom OpenAI-compatible endpoints.

For example:

Provider:
Custom

Base URL:
http://localhost:8000/v1

API Key:
optional

Model:
custom-model

This should make it easy to support Ollama, llama.cpp, vLLM, or other compatible servers later.

Do not necessarily expose this feature in the first UI version unless implementation is straightforward.

---

# 26. First-Run Experience

When the user launches UnseenAI for the first time:

Show:

Welcome to UnseenAI

"Your private desktop AI assistant."

Then ask:

How would you like to use AI?

[ Use Local AI with LM Studio ]

[ Use OpenRouter ]

[ Configure Later ]

If LM Studio is selected:

Automatically test:

http://localhost:1234/v1/models

If models are found:

"LM Studio connected."

Show available models.

If not:

"LM Studio wasn't detected."

Provide instructions:

1. Open LM Studio.
2. Load a model.
3. Open Developer.
4. Start the local server.
5. Return to UnseenAI.

Do not attempt to download models automatically.

---

# 27. UI Status Indicator

Always display provider status.

Examples:

● LOCAL
Gemma 4

● CLOUD
Claude

○ OFFLINE
LM Studio

The user should immediately know where their request is going.

---

# 28. AI Request Pipeline

Implement the following conceptual pipeline:

User action
↓
Context collector
↓
Context confirmation
↓
Provider manager
↓
Selected provider
↓
Selected model
↓
Streaming response
↓
UI

Context collector should only collect the requested context.

Example:

User selects:

"Ask about screen"

Then:

Screen capture
↓
Image
↓
Vision-capable model
↓
Response

Example:

User copies text
↓
Open UnseenAI
↓
Clipboard context
↓
Selected model
↓
Response

---

# 29. Streaming

Streaming is mandatory.

Do not wait for the complete AI response.

Render tokens/chunks as they arrive.

Show:

Generating...

and allow:

Stop generation

The user should be able to cancel a request.

---

# 30. Prompt Management

Allow a system prompt in settings.

Default system prompt should be concise and designed for desktop assistance.

The user can modify it.

Also allow task-specific prompts such as:

Explain
Rewrite
Summarize
Translate
Code
Analyze

These should be implemented as reusable prompt templates rather than hardcoded logic.

---

# 31. Keyboard-First Experience

Every important action should have a keyboard shortcut.

Example:

Ctrl/Cmd + Space
Open assistant

Esc
Close

Ctrl/Cmd + Enter
Send

Ctrl/Cmd + Shift + S
Capture screen

Ctrl/Cmd + Shift + C
Ask about clipboard

Allow customization.

---

# 32. Packaging

Create production-ready builds for:

Windows:
.exe installer

macOS:
.app / .dmg

Use appropriate code signing/notarization documentation where required.

The project should include clear build instructions.

---

# 33. Project Structure

Use a clean modular structure.

Separate:

UI
Provider system
LM Studio integration
OpenRouter integration
Screen capture
Clipboard
Hotkeys
Secure storage
Settings
Chat history
OS-specific functionality

Do not put everything into one huge file.

---

# 34. Development Requirements

Before implementing:

1. Explain the architecture.
2. Explain the chosen framework.
3. Explain how Windows/macOS screen-capture exclusion will work.
4. Explain the provider abstraction.
5. Explain LM Studio integration.
6. Explain OpenRouter integration.
7. Explain secure API-key storage.
8. Explain the project structure.

Then implement the application.

Do not create fake functionality.

If a feature cannot be implemented reliably on a particular OS, explicitly identify the limitation and implement the best supported alternative.

---

# 35. Important LM Studio Details

Use LM Studio as an OpenAI-compatible local provider.

Default:

http://localhost:1234/v1

Use:

GET /models

and:

POST /chat/completions

with streaming support.

The model identifier must come from LM Studio rather than being hardcoded.

Design the code so the same OpenAI-compatible client abstraction can potentially support other local servers later.

Reference the current LM Studio documentation when implementing the integration.

---

# 36. Important OpenRouter Details

Use:

https://openrouter.ai/api/v1

Models:

GET /models

Chat:

POST /chat/completions

Use:

Authorization: Bearer <API_KEY>

Do not hardcode the API key.

Retrieve the model catalog dynamically.

Allow the user to select any compatible model.

Support streaming.

Reference the current OpenRouter API documentation when implementing the integration.

---

# 37. Critical UX Rule

The application should never make the user wonder:

"Where is my data going?"

Always make the active provider obvious.

For example:

┌───────────────────────────────┐
│ ● LOCAL                       │
│ LM Studio · Gemma 4          │
└───────────────────────────────┘

or:

┌───────────────────────────────┐
│ ● CLOUD                       │
│ OpenRouter · Claude           │
└───────────────────────────────┘

---

# 38. MVP Priority

Build features in this order:

PHASE 1
- Desktop shell
- Floating overlay
- Global hotkey
- System tray
- Basic chat UI

PHASE 2
- LM Studio
- Model discovery
- Streaming
- Provider switching

PHASE 3
- OpenRouter
- API key storage
- Dynamic model discovery
- Streaming

PHASE 4
- Clipboard context
- Screenshot capture
- Vision models

PHASE 5
- Screen-share exclusion
- Windows/macOS native integrations

PHASE 6
- Settings
- Chat history
- Keyboard customization
- Packaging

Do not attempt to build every feature simultaneously.

Get the MVP working first, then progressively add functionality.

---

# 39. Final Goal

The finished application should feel like:

"A private AI assistant living on my desktop that I can summon instantly, use with local models when privacy matters, and switch to powerful cloud models through OpenRouter when I need more capability."

The application name is:

# UnseenAI

Build it as a serious, polished desktop application rather than a prototype.

Prioritize:

1. Reliability
2. Privacy
3. Speed
4. Excellent UX
5. Cross-platform compatibility
6. Modular AI provider architecture
7. Screen-share-aware behavior
8. Local-first operation