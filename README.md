# Arsis — Private Desktop AI Companion (by Apex Innovation)

**Arsis** is a 100% local, voice-native, multimodal desktop AI assistant built with a native Apple Liquid Glass HUD. Powered locally via **Ollama**, **Whisper**, **Kokoro Neural TTS**, **ChromaDB**, **Universal App-MCP**, and **OpenClaw** skills — your voice, screen context, and memory stay completely on your machine.

---

## Demo Video

https://github.com/Xclipxz07/Project-ARSIS/raw/main/Arsis_Demo_Promo.mp4

*(Direct download: [Arsis_Demo_Promo.mp4](https://github.com/Xclipxz07/Project-ARSIS/releases/download/v3.1.1/Arsis_Demo_Promo.mp4))*

---

## Download & Install (Zero Python / Zero Internet Required)

### macOS Standalone Installer (`Apple Silicon`)
Download the latest release installer directly from GitHub Releases:

- **[Download Arsis-Installer.pkg (v3.1.1 — 1.39 GB)](https://github.com/Xclipxz07/Project-ARSIS/releases/download/v3.1.1/Arsis-Installer.pkg)**
- **[All Releases](https://github.com/Xclipxz07/Project-ARSIS/releases/latest)**

> **What is bundled inside `Arsis-Installer.pkg`?**  
> Embedded `Python3.framework`, all required desktop & AI runtime packages, local **Whisper (`small.en`)**, **Kokoro ONNX Voice (`bf_isabella`)**, **ChromaDB (`all-MiniLM-L6-v2`)**, Liquid Glass HUD app (`/Applications/Arsis.app`), **Ask Arsis** Finder/Context Service, and pre-installed **Jarvis Core + ClawHub skills**.

---

## Quick Setup for End Users

1. **Install [Ollama](https://ollama.com/)** and pull your local model:
   ```bash
   ollama pull gemma4:e2b
   ```
   *(Or any local vision/tool model you prefer inside Ollama.)*
2. **Double-click `Arsis-Installer.pkg`** to install `/Applications/Arsis.app`.
3. **Launch Arsis** from Applications or Spotlight (`Cmd + Space` → `Arsis`), or trigger anywhere with:
   - **`Hey Arsis`** (hands-free wake word)
   - **`Option + Space`** (global HUD shortcut)
   - **Right-click → Services → `Ask Arsis`** (on-screen vision assistant)
4. On first use, allow **Microphone**, **Screen Recording**, and **Automation (Messages / Contacts / Notes)** when prompted by macOS.

---

### Links
- **Apex Innovation Website**: [xclipxz07.github.io/Portfolio/apex](https://xclipxz07.github.io/Portfolio/apex/)
- **Releases & Installers**: [github.com/Xclipxz07/Project-ARSIS/releases](https://github.com/Xclipxz07/Project-ARSIS/releases)
