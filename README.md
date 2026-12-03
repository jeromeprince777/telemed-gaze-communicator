<div align="center">

<img src="./assets/banner.svg" alt="Telemed Gaze Communicator Animated Banner" width="100%" />

# Telemed Gaze Communicator

**Assistive patient communication system combining webcam eye-gaze / blink detection (MediaPipe, OpenCV, dlib) with a Pygame patient board and real-time Telegram caregiver alerts.**

![Python](https://img.shields.io/badge/Python-3.10+-3776AB?style=for-the-badge&logo=python&logoColor=white)
![OpenCV](https://img.shields.io/badge/OpenCV-Computer_Vision-5C3EE8?style=for-the-badge&logo=opencv&logoColor=white)
![MediaPipe](https://img.shields.io/badge/MediaPipe-Face_Mesh-0097A7?style=for-the-badge)
![Pygame](https://img.shields.io/badge/Pygame-Patient_UI-22C55E?style=for-the-badge)
![Telegram](https://img.shields.io/badge/Telegram-Bot_Alerts-26A5E4?style=for-the-badge&logo=telegram&logoColor=white)

</div>

---

## Features

- **Eye-Blink & Gaze Control (`eyecontrol.py`):** Tracks Eye Aspect Ratio (EAR) via MediaPipe Face Mesh (`EYE_AR_THRESH = 0.20`) and triggers dwell/blink selections.
- **Accessible Patient UI (`patient_ui.py`):** Fullscreen Pygame communication board for requesting assistance without speech or keyboard input.
- **Caregiver Telegram Notifications (`telegram_bot.py`):** Sends immediate alerts to a configured caregiver chat ID when the patient selects an urgent action.
- **Standalone Vision Prototype (`VisionPro_GUI_Telegram.py`, `EyeClickDemo.java`):** Experimental gaze-click and GUI variants.

## Architecture

```mermaid
flowchart LR
    A[Webcam Input] --> B[MediaPipe / OpenCV Blink Detector]
    B --> C[Pygame Patient UI]
    C --> D[Request Logger]
    C --> E[Telegram Bot Dispatcher]
    E --> F[Caregiver Phone]
```

## Security & Configuration

> **Important:** Never commit real Telegram Bot tokens (`BOT_TOKEN`) or personal chat IDs (`CAREGIVER_CHAT_ID`) to `config.py`. Set them via environment variables or an untracked `.env` file.

```bash
export TELEGRAM_BOT_TOKEN="your-bot-token"
export CAREGIVER_CHAT_ID="your-chat-id"
```

## Quick Start

```bash
# 1. Clone the repository
git clone https://github.com/jeromeprince777/telemed-gaze-communicator.git
cd telemed-gaze-communicator

# 2. Install Python dependencies (rename requirments.txt -> requirements.txt)
pip install pygame requests opencv-python mediapipe numpy scipy pyautogui

# 3. (Optional if using dlib landmarks) Download shape_predictor_68_face_landmarks.dat
# http://dlib.net/files/shape_predictor_68_face_landmarks.dat.bz2

# 4. Launch the Patient Assistance System
python main.py
```
