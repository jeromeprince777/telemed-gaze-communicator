# patient_ui.py
import pygame
import sys
import time
import threading
import signal
from datetime import datetime
import config
import math

class PatientUI:
    def __init__(self, db, telegram_bot, eye_tracker=None, camera_enabled=False, camera_eye_tracker_enabled=False):
        self.db = db
        self.telegram_bot = telegram_bot

        pygame.init()
        self.screen = pygame.display.set_mode((config.UI_WIDTH, config.UI_HEIGHT))
        pygame.display.set_caption("Patient Assistance System")
        
        # --- Vision Pro Inspired UI Elements ---
        self.background_color = (10, 12, 18) # Dark space gray
        self.base_color = (255, 255, 255, 20) # Translucent base
        self.highlight_color = (255, 255, 255, 40)
        self.shadow_color = (0, 0, 0, 50)
        self.text_color = (240, 240, 245)
        self.accent_color = (0, 122, 255) # Vision Pro blue
        
        self.title_font = pygame.font.SysFont("Segoe UI", 32, bold=True)
        self.button_font = pygame.font.SysFont("Segoe UI", 20, bold=True)
        self.notifications_font = pygame.font.SysFont("Segoe UI", 18)
        
        self.topbar_height = 160 # Taller top bar for a more spacious feel
        button_width, button_height, button_spacing, start_x = 210, 60, 25, 40
        btn_y = (self.topbar_height - button_height) // 2
        
        self.buttons = [
            {"rect": pygame.Rect(start_x + i * (button_width + button_spacing), btn_y, button_width, button_height), "text": t, "type": ty, "icon": self.get_icon_drawer(ty)}
            for i, (t, ty) in enumerate([
                ("Water", "water"), ("Caretaker", "caretaker"),
                ("Restroom", "restroom"), ("Medical", "medical"),
                ("Hi", "greeting")
            ])
        ]

        # --- State variables ---
        self.running = False
        self._stop_event = threading.Event()
        self.notifications = []
        self.active_button = None # To track which button is being clicked
        signal.signal(signal.SIGINT, self._handle_sigint)

    def _handle_sigint(self, *_): self.stop()

    def run(self):
        self.running = True
        self._stop_event.clear()

        clock = pygame.time.Clock()
        try:
            while self.running and not self._stop_event.is_set():
                for event in pygame.event.get():
                    if event.type == pygame.QUIT: self.stop()
                    elif event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE: self.stop()
                    # --- NEW: Handle Mouse Clicks ---
                    elif event.type == pygame.MOUSEBUTTONDOWN:
                        self.handle_click(event.pos)
                    elif event.type == pygame.MOUSEBUTTONUP:
                        self.active_button = None # Reset active button on mouse up

                self.draw()
                pygame.display.flip()
                clock.tick(60)
        finally:
            pygame.quit()

    def stop(self):
        if not self.running: return
        self.running = False; self._stop_event.set()

    def handle_click(self, pos):
        """Triggers a button action if the click is within its bounds."""
        for button in self.buttons:
            if button["rect"].collidepoint(pos):
                self.active_button = button["type"]
                self.trigger_request(button["type"])
                break

    def trigger_request(self, request_type):
        names = {"water":"Water", "caretaker":"Caretaker", "restroom":"Restroom", "medical":"Medical Help", "greeting":"Greeting"}
        name = names.get(request_type, "Assistance")
        if self.db: self.db.log_request(config.DEFAULT_PATIENT_ID, request_type, {"trigger": "mouse_click"})
        if self.telegram_bot:
            msg = f"Patient needs {name.lower()}" if request_type != "greeting" else "Patient says: Hi! 👋"
            success = self.telegram_bot.send_alert(msg)
            self.add_notification(f"{name} sent!", "success" if success else "error")

    def draw(self):
        self.screen.fill(self.background_color)
        self.draw_topbar()
        self.draw_notifications()

    def draw_topbar(self):
        mouse_pos = pygame.mouse.get_pos()
        for button in self.buttons:
            br = button["rect"]
            is_hovered = br.collidepoint(mouse_pos)
            is_active = self.active_button == button["type"]

            button_surf = pygame.Surface(br.size, pygame.SRCALPHA)
            
            # Draw shadow
            shadow_offset = 2 if is_active else 4
            pygame.draw.rect(button_surf, self.shadow_color, (0, shadow_offset, br.width, br.height - shadow_offset), border_radius=25)
            
            # Draw base
            pygame.draw.rect(button_surf, self.base_color, (0, 0, br.width, br.height), border_radius=25)
            
            # Draw highlight if hovered
            if is_hovered:
                highlight_surf = pygame.Surface(br.size, pygame.SRCALPHA)
                pygame.draw.rect(highlight_surf, self.highlight_color, highlight_surf.get_rect(), border_radius=25)
                button_surf.blit(highlight_surf, (0,0))
            
            # Draw border
            pygame.draw.rect(button_surf, (255, 255, 255, 80), (0, 0, br.width, br.height), 2, border_radius=25)
            
            # Draw icon and text
            icon_rect = pygame.Rect(20, (br.height - 24) / 2, 24, 24)
            button["icon"](button_surf, self.text_color, icon_rect)
            txt_surf = self.button_font.render(button["text"], True, self.text_color)
            button_surf.blit(txt_surf, (icon_rect.right + 10, (br.height - txt_surf.get_height()) / 2))

            # Apply pressed effect
            draw_pos = br.topleft
            if is_active:
                draw_pos = (br.left, br.top + 2)

            self.screen.blit(button_surf, draw_pos)

    def get_icon_drawer(self, icon_type):
        return {
            "water": self.draw_water_icon, "caretaker": self.draw_caretaker_icon,
            "restroom": self.draw_restroom_icon, "medical": self.draw_medical_icon,
            "greeting": self.draw_greeting_icon
        }.get(icon_type)

    def draw_water_icon(self, s, c, r): pygame.draw.circle(s, c, r.center, r.width/2, 2)
    def draw_caretaker_icon(self, s, c, r): pygame.draw.circle(s, c, (r.centerx, r.top + 7), 7, 2); pygame.draw.arc(s, c, (r.left, r.top + 8, r.width, r.height), math.pi, 2*math.pi, 2)
    def draw_restroom_icon(self, s, c, r): pygame.draw.circle(s, c, (r.centerx, r.top + 8), 8, 2); pygame.draw.line(s, c, (r.centerx, r.top + 16), (r.centerx, r.bottom), 2)
    def draw_medical_icon(self, s, c, r): pygame.draw.rect(s, c, (r.centerx - 2, r.top, 4, r.height), 0); pygame.draw.rect(s, c, (r.left, r.centery - 2, r.width, 4), 0)
    def draw_greeting_icon(self, s, c, r): pygame.draw.line(s, c, (r.left + 5, r.centery), (r.right - 5, r.centery), 2)

    def add_notification(self, m, t="info"): self.notifications.append({"message": m, "type": t, "timestamp": time.time(), "duration": 4})
    def draw_notifications(self):
        y_pos = self.topbar_height + 20
        self.notifications = [n for n in self.notifications if time.time() - n["timestamp"] < n["duration"]]
        for n in self.notifications:
            color = (52, 168, 83) if n["type"] == "success" else self.accent
            notif_rect = pygame.Rect(config.UI_WIDTH - 420, y_pos, 400, 50)
            pygame.draw.rect(self.screen, color, notif_rect, border_radius=10)
            txt = self.notifications_font.render(n["message"], True, self.text_light)
            self.screen.blit(txt, txt.get_rect(center=notif_rect.center))
            y_pos += 60
