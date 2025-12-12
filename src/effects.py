import cv2
import numpy as np

# Color helpers
def hsv_to_rgb(h, s, v):
    h = float(h)
    s = float(s)
    v = float(v)
    c = v * s
    x = c * (1 - abs(((h / 60.0) % 2) - 1))
    m = v - c
    if 0 <= h < 60:
        rp, gp, bp = c, x, 0
    elif 60 <= h < 120:
        rp, gp, bp = x, c, 0
    elif 120 <= h < 180:
        rp, gp, bp = 0, c, x
    elif 180 <= h < 240:
        rp, gp, bp = 0, x, c
    elif 240 <= h < 300:
        rp, gp, bp = x, 0, c
    else:
        rp, gp, bp = c, 0, x
    r = int((rp + m) * 255)
    g = int((gp + m) * 255)
    b = int((bp + m) * 255)
    return (r, g, b)

def get_gradient_color(t, speed=30.0):
    hue = (t * speed) % 360
    return hsv_to_rgb(hue, 0.9, 0.9)

# Drawing primitives for neon/glow effects
def draw_glowing_line(canvas, p1, p2, color, thickness=4, glow_thickness=12):
    overlay = canvas.copy()
    cv2.line(overlay, p1, p2, color, glow_thickness, lineType=cv2.LINE_AA)
    cv2.addWeighted(overlay, 0.25, canvas, 0.75, 0, canvas)
    cv2.line(canvas, p1, p2, color, thickness, lineType=cv2.LINE_AA)

def draw_glowing_circle(canvas, center, radius, color, core_color=(255,255,255)):
    cv2.circle(canvas, center, int(radius*0.6), core_color, -1, lineType=cv2.LINE_AA)
    overlay = canvas.copy()
    cv2.circle(overlay, center, radius, color, -1, lineType=cv2.LINE_AA)
    cv2.addWeighted(overlay, 0.35, canvas, 0.65, 0, canvas)
    cv2.circle(canvas, center, radius, color, 2, lineType=cv2.LINE_AA)

def blend_glow(frame, glow_layer, alpha_frame=0.7, alpha_glow=0.6):
    return cv2.addWeighted(frame, alpha_frame, glow_layer, alpha_glow, 0)
