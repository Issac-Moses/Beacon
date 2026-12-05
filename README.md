<div align="center">
  <img src="logo.ico" alt="Beacon Logo" width="120" height="120">
  
  # Beacon Desktop Assistant

  **An offline-capable, voice-controlled AI assistant for Windows that sees what you see.**

  [![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
  [![Python 3.9+](https://img.shields.io/badge/python-3.9+-blue.svg)](https://www.python.org/downloads/)
  [![Platform Windows](https://img.shields.io/badge/platform-Windows-0078d7.svg)](https://microsoft.com/windows)
  [![AI Gemini](https://img.shields.io/badge/AI-Google%20Gemini-8E75B2)](https://ai.google.dev/)
  [![Speech Vosk](https://img.shields.io/badge/Speech-Vosk-green)](https://alphacephei.com/vosk/)
  [![Transcription Whisper](https://img.shields.io/badge/Transcribe-Whisper.cpp-purple)](https://github.com/ggerganov/whisper.cpp)

</div>

---

## 🖼️ First run

<img src="docs/setup.png" alt="Beacon first-run setup" width="420">

On first launch Beacon asks for a Gemini API key and stores it locally. Nothing else
needs configuring — both models ship with the repo.

---

## 🚀 Overview

**Beacon** is a powerful desktop assistant designed to be your intelligent companion on Windows. Unlike standard voice assistants, Beacon combines offline wake-word detection with state-of-the-art vision capabilities.

It can **see your screen**, allowing you to ask context-aware questions about what you're looking at. Whether you need to summarize a document, debug code on your screen, or just check the time, Beacon is ready.

### ✨ Key Features

- **👀 Vision-Enabled**: Takes intelligent screenshots to understand your context when you ask questions.
- **🔒 Private Wake Word**: Uses **Vosk** for fully offline, on-device detection of "Hey Beacon". No audio leaves your device until you activate it.
- **🧠 Advanced AI**: Powered by **Google Gemini 2.5 Flash**, offering lightning-fast and multimodal responses.
- **🗣️ High-Accuracy Speech**: Integrates **Whisper.cpp** for industry-leading speech recognition.
- **🎒 Portable**: Available as a standalone `.exe` that runs on any Windows PC without installation.
- **⚡ Lightweight**: Sits quietly in your system tray, using minimal resources until summoned.

---

## 📥 Download

### Portable Executable (Recommended)
No installation required! Just download and run.

1. Download the latest **Beacon.zip** release.
2. Extract the folder.
3. Run `Beacon.exe`.
4. Enter your [Gemini API Key](https://aistudio.google.com/app/apikey) on first launch.

---

## 🛠️ Installation from Source

If you prefer to run from source or contribute to development:

### Prerequisites
- Python 3.9 or higher
- [Gemini API Key](https://aistudio.google.com/app/apikey)
- Microphone

> `pyaudio` ships as a prebuilt wheel on Windows and macOS. On Linux you need
> `sudo apt install portaudio19-dev python3-dev` first.

### Steps

1. **Clone the repository**
   ```bash
   git clone https://github.com/Issac-Moses/Beacon.git
   cd Beacon
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```
   *Note: You may need to install [ffmpeg](https://ffmpeg.org/download.html) and add it to your PATH for audio processing.*

3. **Resources Setup**
   Ensure you have the following in your project root:
   - `models/vosk-model-small-en-us-0.15/` (Download from [Vosk Models](https://alphacephei.com/vosk/models))
   - `models/ggml-tiny.en-q5_1.bin` (Download Whisper model)
   - `whisper.cpp/whisper-cli.exe` (Compile or download [Whisper.cpp](https://github.com/ggerganov/whisper.cpp))

4. **Run**
   ```bash
   python accuracy.py
   ```

---

## 🎮 How to Use

1. **Activate**: Say **"Hey Beacon"** clearly.
   - You'll hear a confirmation beep or voice response.
   
2. **Speak**: Ask your question within 3 seconds.
   - *"What is on my screen?"*
   - *"Summarize this article."*
   - *"Help me fix this error code."*
   
3. **Receive**: Beacon will analyze both your voice command and your current screen content to provide a helpful answer using Windows TTS.

---

## 📦 Building Portable Executable

Want to build the `.exe` yourself? We use **PyInstaller**.

```bash
# Install PyInstaller
pip install pyinstaller==6.17.0

# Build
build_portable.bat
```
The output will be in `dist/Beacon/`.

---

## 🔧 Troubleshooting

| Issue | Solution |
|-------|----------|
| **"Hey Beacon" not working** | Check microphone input. Ensure Vosk model path is correct. Speak clearly. |
| **API Key Error** | Delete `gemini_key.txt` and restart to enter a new key. |
| **Crash on startup** | Check `requirements.txt` dependencies. Run in console to see error logs. |

---

## 📄 License

Distributed under the MIT License. See `LICENSE` for more information.

---

<div align="center">
  <sub>Built with ❤️ using Python, Vosk, Whisper, and Gemini.</sub>
</div>
