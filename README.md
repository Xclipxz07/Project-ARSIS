# Arsis: The Local Multimodal AI Assistant

Arsis is a powerful, voice-activated AI assistant designed to act as your personal "Jarvis" on your desktop. Built entirely on local processing (via Ollama), it offers unmatched privacy while providing deep integration with your operating system.

## 🚀 Features

* **100% Local & Private**: Powered by local LLMs (like Gemma4/E2B via Ollama). Your voice, screenshots, and data never leave your home network.
* **Multimodal Vision**: Arsis can "see" your screen or use your webcam to analyze what you are looking at and assist you in real-time.
* **Hands-free Voice Control**: Features premium neural text-to-speech (Edge TTS) and lightning-fast local speech recognition (Faster Whisper).
* **System Automation**: Tell Arsis to open applications, click on coordinates, type text, or monitor folders for changes.
* **Network Matrix Offloading**: Run the heavy AI processing on a powerful remote PC (like a ThinkPad desktop) while talking to Arsis on a lightweight laptop.

## 🛠️ Prerequisites

Before running Arsis, you need to install [Ollama](https://ollama.com/) and pull the necessary models:

```bash
# Pull the default vision/text model
ollama run gemma4:e2b
```

## 📦 Installation

1. Clone this repository to your local machine.
2. Install the required Python dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Update the `config.json` file with your specific IP addresses (if using the remote matrix feature) and preferred models.

## 🏃‍♂️ Usage

You can start the assistant by running the main module:

```bash
python src/main.py
```

Upon starting, you will be prompted to select your computing core (Local or Remote Matrix) and your preferred microphone. 

### Commands & Modes
- **Chat Mode**: Type directly to Arsis or press `Enter` on an empty prompt to speak.
- **Conversation Mode**: Say *"conversation mode"* to go completely hands-free. Arsis will continuously listen and respond.
- **Action Triggers**: Use words like `"open"`, `"search"`, `"screenshot"`, or `"system status"` to trigger physical computer interactions.

## 🏗️ Building the Executable

If you want to package Arsis into a single, standalone executable that doesn't require users to install Python, run the provided build script:

```bash
python build.py
```

This will use PyInstaller to generate an executable file in the `dist/` directory.

## 🛡️ Privacy & Security
Arsis is built with privacy in mind. Because it utilizes local models through Ollama, no data is sent to cloud APIs (like OpenAI or Google). Web search tools (DuckDuckGo) and web scraping do fetch external data, but the processing of that data happens on your machine.
