import pygame
import time
from .logger import log_event

class AlertManager:

    def __init__(self):
        pygame.mixer.init()

        # You can use different files if you want
        self.fall_sound = pygame.mixer.Sound("alarm.wav")
        self.abnormal_sound = pygame.mixer.Sound("alarm.wav")

        self.fall_active = False
        self.abnormal_active = False

        self.abnormal_start_time = None

    # =========================
    # 🔴 FALL ALERT (Continuous)
    # =========================
    def trigger_fall(self):
        if not self.fall_active:
            print("Fall detected! Alarm triggered.")
            self.fall_sound.play(-1)   # Loop forever
            log_event("FALL", "DETECTED")

            self.fall_active = True

    # =========================
    # 🟠 ABNORMAL ALERT (5 sec siren)
    # =========================
    def trigger_abnormal(self):
        if not self.abnormal_active:
            print("Abnormal activity detected!")
            self.abnormal_sound.play(-1)   # Loop temporarily
            log_event("ABNORMAL", "DETECTED")

            self.abnormal_active = True
            self.abnormal_start_time = time.time()

    # =========================
    # RESET ABNORMAL
    # =========================
    def reset_abnormal(self):
        self.abnormal_active = False
        self.abnormal_start_time = None
        pygame.mixer.stop()

    # =========================
    # CANCEL FALL
    # =========================
    def cancel(self):
        if self.fall_active:
            print("Fall alert cancelled.")
            pygame.mixer.stop()
            log_event("FALL", "CANCELLED")

            self.fall_active = False

    # =========================
    # UPDATE LOOP
    # =========================
    def update(self):

        # Stop abnormal after 5 seconds
        if self.abnormal_active:
            if time.time() - self.abnormal_start_time >= 5:
                print("Abnormal siren stopped after 5 seconds.")
                pygame.mixer.stop()
                self.abnormal_active = False
                self.abnormal_start_time = None