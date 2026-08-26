# ⚡ SAMRAT JARVIS (Just A Rather Very Intelligent System)

<div align="center">

![JARVIS Banner](https://img.shields.io/badge/JARVIS-AI%20Operating%20System-cyan?style=for-the-badge&logo=google)
![Version](https://img.shields.io/badge/version-2.0.0-blue?style=for-the-badge)
![License](https://img.shields.io/badge/license-MIT-green?style=for-the-badge)
![FastAPI](https://img.shields.io/badge/FastAPI-005571?style=for-the-badge&logo=fastapi)
![React](https://img.shields.io/badge/React-20232A?style=for-the-badge&logo=react&logoColor=61DAFB)
![Three.js](https://img.shields.io/badge/Three.js-black?style=for-the-badge&logo=three.js&logoColor=white)
![Gemini Live](https://img.shields.io/badge/Gemini%20Live-Streaming%20Audio-orange?style=for-the-badge)

**A Real-Time, Autonomous, Multimodal AI Operating System & Desktop Assistant**  
*Created & Engineered by **Samrat Prateek Raj***

</div>

---

## 🌟 Overview

**SAMRAT JARVIS** is a futuristic, full-duplex conversational AI assistant inspired by the MCU's JARVIS. Built with Google's real-time **Gemini Live API**, **FastAPI**, **Socket.IO**, **Vite React**, and **Electron**, JARVIS provides bidirectional voice streaming, autonomous multi-step execution, and complete control across 30 functional domains with **zero lag**.

---

## 🚀 Key Architectural Highlights & 30 Capabilities

```
                       ┌─────────────────────────────────────┐
                       │     SAMRAT JARVIS Core Agent        │
                       │   (Gemini Live Multimodal PCM)      │
                       └──────────────────┬──────────────────┘
                                          │
            ┌─────────────────────────────┼─────────────────────────────┐
            ▼                             ▼                             ▼
   ┌─────────────────┐           ┌─────────────────┐           ┌─────────────────┐
   │  PC Controller  │           │  File Manager   │           │Robotics & Code  │
   │  • Power/Lock   │           │  • PC Search    │           │  • Arduino/ESP32│
   │  • Volume/Bright│           │  • Temp Cleanup │           │  • Pinout Check │
   │  • App Control  │           │  • Auto-Organize│           │  • Scaffolding  │
   └─────────────────┘           └─────────────────┘           └─────────────────┘
            │                             │                             │
            ▼                             ▼                             ▼
   ┌─────────────────┐           ┌─────────────────┐           ┌─────────────────┐
   │Automation Engine│           │  Vision Agent   │           │3D CAD & Smart   │
   │  • Work/Robotics│           │  • Screen OCR   │           │  • CAD Iteration│
   │  • Reminders    │           │  • PDF Reader   │           │  • 3D Printing  │
   │  • Clipboard    │           │  • Screenshot   │           │  • Kasa IoT     │
   └─────────────────┘           └─────────────────┘           └─────────────────┘
```

### 1. Core AI System & Multi-Step Agent
- **Bidirectional Live Audio**: 16kHz PCM streaming input with 24kHz neural speech output.
- **Polyglot Protocol**: Auto-detects and speaks naturally in Hindi, English, Spanish, French, etc.
- **Multi-Step Planner**: Breaks complex composite commands (e.g. *"Open VS Code, switch to work mode, and check battery"*) into sequential tool executions with live progress pills on the HUD.

### 2. Full PC & Power Management
- Workstation Lock, Sleep, Hibernate, Scheduled Shutdown, Scheduled Restart, and Abort Shutdown.
- Master Volume and Screen Brightness sliders with granular step controls.
- Process manager with graceful termination and forced shutdown of frozen tasks.

### 3. Smart File & Disk Management
- **Smart PC Search**: High-speed multi-drive indexing across `C:`, `D:`, `E:`, and user folders.
- **Temp Cleaner**: Reclaims disk space by purging `%TEMP%` junk files.
- **Auto-Organizer**: One-click categorizer for Downloads & Desktop into clean subfolders.
- **Archive Suite**: Built-in ZIP compression and extraction.

### 4. Automations, Modes & Reminders
- **Preset Protocols**: Work Mode, Robotics Mode, Gaming Mode, and Night Routine.
- **Persistent Reminders**: Background scheduler that notifies verbally and visually when tasks are due.
- **Clipboard Intelligence**: Detects copied code (Python, JS, C++, Arduino) and syntax errors.

### 5. Arduino & Embedded Robotics Studio
- **Firmware Generator**: Generates clean C++ code for Arduino Uno, ESP32, ESP8266, OLED SSD1306, Sonar HC-SR04, Servos, and Wi-Fi IoT Web Servers.
- **Pin Conflict Checker**: Analyzes hardware pinouts to avoid I2C/SPI strapping conflicts.

### 6. Computer Vision & Screen Intelligence
- Full desktop screenshot capture.
- Document and PDF reader / summarizer.

### 7. Media & Quick Communication
- Media playback keys (Play/Pause, Next, Previous, Stop).
- YouTube search, Spotify launcher, WhatsApp Desktop chat, and default mail client dispatch.

### 8. Master Cyberpunk Operations HUD
- Integrated glassmorphism dashboard providing real-time system gauges (CPU, GPU, RAM, Disk, Battery, Network Ping).
- Instant **Emergency Stop** protocol.

---

## ⚡ Zero-Lag Performance Engineering

1. **Downsampled 30 FPS Audio Spectrum**: Replaced massive raw audio byte flooding with 32-bin amplitude spectra, reducing Socket.IO packet payload by 98%.
2. **Direct Canvas Animation**: Visualizers in `Visualizer.jsx` and `TopAudioBar.jsx` utilize isolated `requestAnimationFrame` loops, eliminating React re-render thrashing.
3. **Non-Blocking Execution**: All system metrics, disk scans, and tool operations execute in background worker threads via `asyncio.to_thread`.
4. **Throttled Video Streaming**: Camera frames are resized and streamed at 4 FPS, preventing CPU and network bottlenecks.

---

## 🛠️ Quickstart Installation

### Prerequisites
- Node.js (v18+)
- Python (3.10+)
- Google Gemini API Key

### 1. Clone & Setup
```bash
git clone https://github.com/YOUR_USERNAME/SAMRAT-JARVIS.git
cd SAMRAT-JARVIS

# Copy environment variables
cp .env.example .env
# Edit .env and insert your GEMINI_API_KEY
```

### 2. Install Dependencies
```bash
# Python backend
python -m venv .venv
# Windows
.\.venv\Scripts\activate
# Linux/macOS
source .venv/bin/activate

pip install -r requirements.txt

# Node.js frontend
npm install
```

### 3. Launch JARVIS
```bash
# Launch unified desktop application
npm run dev
```

---

## 🌐 Web & Cloud Deployment

See [DEPLOYMENT.md](DEPLOYMENT.md) for full deployment instructions for **Vercel**, **Render**, **Railway**, and **Docker Compose**.

```bash
# Quick Docker launch
docker-compose up -d --build
```

---

## 📄 License
This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

<div align="center">
<b>Designed & Developed with ❤️ by Samrat Prateek Raj</b>
</div>
