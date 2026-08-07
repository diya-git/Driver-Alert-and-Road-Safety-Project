import numpy as np


class DrowsinessDetector:

    def __init__(self):
        # Thresholds
        self.EAR_THRESHOLD = 0.25
        self.MAR_THRESHOLD = 0.70

        # Frame counters
        self.eye_counter = 0
        self.yawn_counter = 0

        self.EYE_CLOSED_FRAMES = 20
        self.YAWN_FRAMES = 15

        self.fatigue_events = 0
        self.cooldown = 0

    def calculate_EAR(self, eye):
        A = np.linalg.norm(eye[1] - eye[5])
        B = np.linalg.norm(eye[2] - eye[4])
        C = np.linalg.norm(eye[0] - eye[3])
        return (A + B) / (2.0 * C)

    def calculate_MAR(self, mouth):
        vertical = np.linalg.norm(mouth[1] - mouth[2])
        horizontal = np.linalg.norm(mouth[0] - mouth[3])
        return vertical / horizontal

    def update(self, EAR, MAR):

        state = "SAFE"
        fatigue_trigger = False

        if EAR < self.EAR_THRESHOLD:
            self.eye_counter += 1
        else:
            self.eye_counter = 0

        if MAR > self.MAR_THRESHOLD:
            self.yawn_counter += 1
        else:
            self.yawn_counter = 0

        if self.eye_counter >= self.EYE_CLOSED_FRAMES:
            fatigue_trigger = True
            self.eye_counter = 0

        elif self.yawn_counter >= self.YAWN_FRAMES:
            fatigue_trigger = True
            self.yawn_counter = 0

        if self.cooldown > 0:
            self.cooldown -= 1

        if fatigue_trigger and self.cooldown == 0:
            self.fatigue_events += 1
            self.cooldown = 30

        if not fatigue_trigger and self.cooldown == 0:
            if self.fatigue_events > 0:
                self.fatigue_events -= 1

        if self.fatigue_events >= 3:
            state = "HIGH_FATIGUE"
        elif self.fatigue_events >= 1:
            state = "DROWSY"
        else:
            state = "SAFE"

        return state

    def reset(self):
        self.eye_counter = 0
        self.yawn_counter = 0
        self.fatigue_events = 0
