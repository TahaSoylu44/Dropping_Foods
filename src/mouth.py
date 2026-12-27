"""Decides whether the mouth is open."""
import math

OPEN_THRESHOLD = 0.35
CLOSE_THRESHOLD = 0.20


def mouth_ratio(landmarks, w, h):
    def point(i):
        return landmarks[i].x * w, landmarks[i].y * h

    vertical = math.dist(point(13), point(14))      # upper - lower inner lip
    horizontal = math.dist(point(61), point(291))   # mouth corners
    return vertical / horizontal


def update_state(is_open, ratio):
    if ratio > OPEN_THRESHOLD:
        return True
    if ratio < CLOSE_THRESHOLD:
        return False
    return is_open      # in between: keep the previous state
