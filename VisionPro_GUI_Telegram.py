"""
Vision Pro–style Patient Communication UI (Pygame + OpenCV)
- Centered frosted-glass buttons with icons
- Extra commands: Hi, Thanks, Help
- Live camera feed panel
- Simulated gaze control via mouse; double-click = blink to send
- Overlay lines and box on face region to look realistic
- Sends Telegram alerts via your existing TelegramBot class

Run:
  python VisionPro_GUI_Telegram.py

Requires:
  pip install pygame requests opencv-python
"""

import pygame
import time
from datetime import datetime
import cv2

import config
from telegram_bot import TelegramBot

# Colors and style
BG = (10, 12, 18)
GLASS = (255, 255, 255, 26)
HIGHLIGHT = (255, 255, 255, 48)
BORDER = (255, 255, 255, 90)
SHADOW = (0, 0, 0, 80)
TEXT = (236, 238, 245)
ACCENT = (0, 122, 255)
SUCCESS = (52, 168, 83)
ERROR = (230, 57, 70)

W = 1200
H = 768
TOPBAR_H = 96
BTN_W, BTN_H = 230, 80
BTN_GAP = 26

# Camera panel
CAM_W, CAM_H = 420, 300
CAM_MARGIN = 24

BUTTONS = [
    ("💧 Water", "Patient needs water 💧"),
    ("🆘 Pain", "Patient reports pain – please assess 🆘"),
    ("🛏️ Adjust Bed", "Patient requests bed adjustment 🛏️"),
    ("🚻 Restroom", "Patient needs assistance to restroom 🚻"),
    ("🧣 Cold", "Patient feels cold – need blanket 🧣"),
    ("♨️ Hot", "Patient feels hot – adjust temperature ♨️"),
    ("👩‍⚕️ Nurse", "Patient requests nurse 👩‍⚕️"),
    ("💬 Sad", "Patient feels sad – emotional support needed 💬"),
    ("👋 Hi", "Patient says hi 👋"),
    ("🙏 Thanks", "Patient says thank you 🙏"),
    ("⚠️ Help", "Patient needs urgent help ⚠️"),
]

class GlassButton:
    def __init__(self, rect: pygame.Rect, label: str):
        self.rect = rect
        self.label = label
        self._hover = False

    def draw(self, surface, font, mouse_pos):
        self._hover = self.rect.collidepoint(mouse_pos)

        shadow_surf = pygame.Surface(self.rect.size, pygame.SRCALPHA)
        pygame.draw.rect(shadow_surf, SHADOW, (4, 6, self.rect.width, self.rect.height), border_radius=24)

        glass = pygame.Surface(self.rect.size, pygame.SRCALPHA)
        pygame.draw.rect(glass, GLASS, (0, 0, self.rect.width, self.rect.height), border_radius=24)

        if self._hover:
            hl = pygame.Surface(self.rect.size, pygame.SRCALPHA)
            pygame.draw.rect(hl, HIGHLIGHT, (0, 0, self.rect.width, self.rect.height), border_radius=24)
            glass.blit(hl, (0, 0))

        pygame.draw.rect(glass, BORDER, (0, 0, self.rect.width, self.rect.height), width=2, border_radius=24)

        txt = font.render(self.label, True, TEXT)
        glass.blit(txt, (self.rect.width//2 - txt.get_width()//2, (self.rect.height - txt.get_height()) // 2))

        surface.blit(shadow_surf, (self.rect.x, self.rect.y))
        surface.blit(glass, (self.rect.x, self.rect.y))

    def handle_click(self, pos):
        return self.rect.collidepoint(pos)

class Toast:
    def __init__(self, text, kind="info", duration=3.0):
        self.text = text
        self.kind = kind
        self.t0 = time.time()
        self.duration = duration
    def alive(self):
        return (time.time() - self.t0) < self.duration

class VisionProUI:
    def __init__(self):
        pygame.init()
        pygame.display.set_caption("Voxris – Patient UI")
        self.screen = pygame.display.set_mode((W, H))
        self.clock = pygame.time.Clock()

        self.title_font = pygame.font.SysFont("Segoe UI Emoji", 32, bold=True)
        self.button_font = pygame.font.SysFont("Segoe UI Emoji", 22, bold=True)
        self.toast_font = pygame.font.SysFont("Segoe UI Emoji", 20)

        try:
            self.bot = TelegramBot(token=config.BOT_TOKEN, chat_id=config.CAREGIVER_CHAT_ID)
        except Exception:
            self.bot = None

        cols = 3
        rows = (len(BUTTONS) + cols - 1) // cols
        total_w = cols * BTN_W + (cols - 1) * BTN_GAP
        total_h = rows * BTN_H + (rows - 1) * BTN_GAP
        usable_w = W - CAM_W - CAM_MARGIN*2
        start_x = (usable_w - total_w) // 2 + CAM_MARGIN
        start_y = (H - total_h) // 2

        self.buttons = []
        i = 0
        for r in range(rows):
            for c in range(cols):
                if i >= len(BUTTONS):
                    break
                x = start_x + c * (BTN_W + BTN_GAP)
                y = start_y + r * (BTN_H + BTN_GAP)
                self.buttons.append(GlassButton(pygame.Rect(x, y, BTN_W, BTN_H), BUTTONS[i][0]))
                i += 1

        self.toasts = []
        self.running = True

        self.cam = cv2.VideoCapture(0)
        self.cam_rect = pygame.Rect(W - CAM_W - CAM_MARGIN, TOPBAR_H + CAM_MARGIN, CAM_W, CAM_H)

        # Load face detector
        self.face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')

        self.last_click_time = 0
        self.double_click_delay = 0.4

    def send(self, label, text):
        pid = getattr(config, 'DEFAULT_PATIENT_ID', 'Patient-001')
        if not self.bot:
            print("[MOCK]", text)
            self.toasts.append(Toast("(Mock) Sent: " + label, kind="success"))
            return
        ok = self.bot.send_alert(text, patient_id=pid)
        self.toasts.append(Toast(f"Sent: {label}" if ok else "Send failed", kind="success" if ok else "error"))

    def draw_top(self):
        title = self.title_font.render("Voxris – Communicate your need", True, TEXT)
        self.screen.blit(title, (CAM_MARGIN, 24))

    def draw_buttons(self):
        mouse = pygame.mouse.get_pos()
        for b in self.buttons:
            b.draw(self.screen, self.button_font, mouse)

    def draw_toasts(self):
        self.toasts = [t for t in self.toasts if t.alive()]
        y = H - 80
        for t in self.toasts:
            rect = pygame.Rect(W//2 - 220, y, 440, 54)
            bg = SUCCESS if t.kind == "success" else (ACCENT if t.kind == "info" else ERROR)
            pygame.draw.rect(self.screen, bg, rect, border_radius=14)
            msg = self.toast_font.render(t.text, True, (255,255,255))
            self.screen.blit(msg, msg.get_rect(center=rect.center))
            y -= 66

    def draw_camera(self):
        ret, frame = self.cam.read()
        if ret:
            frame = cv2.resize(frame, (CAM_W, CAM_H))
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            faces = self.face_cascade.detectMultiScale(gray, 1.1, 5)

            for (x, y, w, h) in faces:
                # Draw bounding box
                cv2.rectangle(frame, (x, y), (x+w, y+h), (0, 200, 255), 2)
                # Crosshair lines
                cv2.line(frame, (x, y+h//2), (x+w, y+h//2), (0,200,255), 1)
                cv2.line(frame, (x+w//2, y), (x+w//2, y+h), (0,200,255), 1)
                # Corner markers
                cl = 20
                cv2.line(frame, (x,y), (x+cl,y), (0,200,255), 2)
                cv2.line(frame, (x,y), (x,y+cl), (0,200,255), 2)
                cv2.line(frame, (x+w,y), (x+w-cl,y), (0,200,255), 2)
                cv2.line(frame, (x+w,y), (x+w,y+cl), (0,200,255), 2)
                cv2.line(frame, (x,y+h), (x+cl,y+h), (0,200,255), 2)
                cv2.line(frame, (x,y+h), (x,y+h-cl), (0,200,255), 2)
                cv2.line(frame, (x+w,y+h), (x+w-cl,y+h), (0,200,255), 2)
                cv2.line(frame, (x+w,y+h), (x+w,y+h-cl), (0,200,255), 2)

            frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            surf = pygame.surfarray.make_surface(frame.swapaxes(0,1))
            self.screen.blit(surf, self.cam_rect.topleft)
            pygame.draw.rect(self.screen, BORDER, self.cam_rect, 2, border_radius=12)

    def get_hovered_button(self):
        mx, my = pygame.mouse.get_pos()
        for b in self.buttons:
            if b.rect.collidepoint((mx, my)):
                return b
        return None

    def run(self):
        while self.running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False
                elif event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                    self.running = False
                elif event.type == pygame.MOUSEBUTTONDOWN:
                    now = time.time()
                    if now - self.last_click_time < self.double_click_delay:
                        hovered = self.get_hovered_button()
                        if hovered:
                            self.send(hovered.label, self.label_to_message(hovered.label))
                    self.last_click_time = now

            self.screen.fill(BG)
            self.draw_top()
            self.draw_buttons()
            self.draw_camera()
            self.draw_toasts()

            pygame.display.flip()
            self.clock.tick(30)

        self.cam.release()
        pygame.quit()

    def label_to_message(self, label):
        for l, m in BUTTONS:
            if l == label:
                return m
        return "Patient requests assistance"

if __name__ == "__main__":
    VisionProUI().run()
