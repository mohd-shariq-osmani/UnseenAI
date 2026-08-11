# UnseenAI

UnseenAI is a completely invisible, highly modular, cross-platform AI desktop assistant designed to help you silently during meetings, technical interviews, and daily tasks. It lives on your desktop as a transparent overlay, remains completely hidden from screen-sharing applications, and seamlessly hooks into your clipboard, screen, and system audio.

## Features
- 👻 **Screen-Share Invisible**: Uses OS-level window affinity to remain completely invisible to Zoom, Teams, Google Meet, and Discord screen shares.
- 🎙️ **Dual-Channel Audio Intelligence**: Separates Microphone and System audio. Listen to the interviewer and generate answers in real-time, without getting stuck in a feedback loop when you speak.
- 👁️ **Vision & Clipboard**: Instantly attach your current screen or clipboard contents to any query.
- ☁️ **Modular AI Providers**: Connects to OpenRouter for access to Claude 3.5 Sonnet, GPT-4o, Llama 3, and more.
- 🚀 **Local First**: All processing, UI, and audio routing is done locally. No data is silently sent to a cloud provider without your consent.

## Installation

### Prerequisites
- Python 3.10 or higher
- Git

### Windows
1. Clone the repository:
   ```bash
   git clone https://github.com/mohd-shariq-osmani/UnseenAI.git
   cd UnseenAI
   ```
2. Create and activate a virtual environment:
   ```bash
   python -m venv .venv
   .\.venv\Scripts\activate
   ```
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. Run the application silently:
   ```bash
   Double-click `UnseenAI.bat` or run:
   .\.venv\Scripts\pythonw.exe main.py
   ```

### macOS / Linux
*Note: Advanced system-audio loopback (Meeting mode) is optimized for Windows (WASAPI). To use audio transcription on macOS/Linux, you may need to install `pyaudio` instead of `pyaudiowpatch`, and route loopback audio using a virtual cable like BlackHole (macOS) or PulseAudio (Linux).*

1. Clone the repository:
   ```bash
   git clone https://github.com/mohd-shariq-osmani/UnseenAI.git
   cd UnseenAI
   ```
2. Create and activate a virtual environment:
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   ```
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
   *(If pyaudiowpatch fails to install, replace it with `pyaudio` in requirements.txt)*
4. Run the application:
   ```bash
   python main.py
   ```

## Usage
- **Global Hotkey**: Press `Ctrl+Space` (or `Cmd+Space` on Mac) to toggle the UI visibility.
- **Resize**: Drag the bottom right corner of the frameless window to resize it.
- **Settings**: Click the gear icon to configure your API keys (e.g., OpenRouter) and select your preferred LLM.
- **Auto-Reply**: 
  - `Reply to Interviewer`: The AI will automatically answer any questions it hears coming from your System Audio (the other people in your meeting).
  - `Reply to You`: The AI will automatically answer anything you speak into your Microphone.

## License
MIT License
