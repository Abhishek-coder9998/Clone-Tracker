import cv2
import mediapipe as mp
import numpy as np
import time
import math
from collections import deque

from src.config import CAM_WIDTH, CAM_HEIGHT, MAX_TRAIL, PULSE_SPEED, BASE_THICKNESS, GLOW_THICKNESS, FPS_SMOOTHING, UPDATE_3D_EVERY, POSE_CONNECTIONS
from src.effects import get_gradient_color, draw_glowing_line, draw_glowing_circle, blend_glow
from src.viz3d import Viz3D


# Initialize MediaPipe
mp_pose = mp.solutions.pose
pose = mp_pose.Pose(static_image_mode=False, model_complexity=0, smooth_landmarks=True,
                    min_detection_confidence=0.5, min_tracking_confidence=0.5)

# Camera
cap = cv2.VideoCapture(0)
cap.set(cv2.CAP_PROP_FRAME_WIDTH, CAM_WIDTH)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, CAM_HEIGHT)

viz = Viz3D()

# trails: list of deques per landmark
trails = [deque(maxlen=MAX_TRAIL) for _ in range(33)]

prev_time = time.time()
fps = 0.0
frame_idx = 0

try:
    while True:
        success, frame = cap.read()
        if not success:
            print("Camera frame not available")
            break

        # flip to act like mirror (user expectation)
        frame = cv2.flip(frame, 1)
        h, w, _ = frame.shape
        frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = pose.process(frame_rgb)

        t = time.time()
        base_color = get_gradient_color(t)
        pulse = (math.sin(t * PULSE_SPEED) + 1) / 2
        color = tuple(int(c * (0.5 + 0.5 * pulse)) for c in base_color)

        glow_layer = np.zeros_like(frame, dtype=np.uint8)

        if results.pose_landmarks:
            lms = results.pose_landmarks.landmark
            # 2D clone (mirrored) and 3D normalized points
            pts2d = [(int((1 - lm.x) * w), int(lm.y * h)) for lm in lms]
            pts3d = [(lm.x*2-1, -(lm.y*2-1), lm.z) for lm in lms]

            # update trails
            for i, p in enumerate(pts2d):
                trails[i].appendleft(p)

            # draw trails
            for i, trail in enumerate(trails):
                for k in range(len(trail)-1):
                    alpha = 1.0 - (k / max(1, len(trail)))
                    c = tuple(int(cc * alpha) for cc in color)
                    p1 = trail[k]
                    p2 = trail[k+1]
                    cv2.line(glow_layer, p1, p2, c, BASE_THICKNESS+1, lineType=cv2.LINE_AA)

            # draw skeleton (clone)
            for a,b in POSE_CONNECTIONS:
                if a >= len(pts2d) or b >= len(pts2d): continue
                draw_glowing_line(glow_layer, pts2d[a], pts2d[b], color, thickness=BASE_THICKNESS+2, glow_thickness=GLOW_THICKNESS)

            # draw joints
            for p in pts2d:
                draw_glowing_circle(glow_layer, p, 6, color)

            # update 3D periodically
            if frame_idx % UPDATE_3D_EVERY == 0:
                viz.update(pts3d, connections=POSE_CONNECTIONS, color=tuple(c/255 for c in color))

        else:
            # show scanning text when no pose found
            h, w, _ = frame.shape
            search_text = "SCANNING..."
            font_scale = 1.0
            thickness = 2
            text_size = cv2.getTextSize(search_text, cv2.FONT_HERSHEY_SIMPLEX, font_scale, thickness)[0]
            text_x = (w - text_size[0]) // 2
            text_y = (h + text_size[1]) // 2
            scan_color = get_gradient_color(time.time())
            cv2.putText(frame, search_text, (text_x, text_y), cv2.FONT_HERSHEY_SIMPLEX, font_scale, scan_color, thickness)

        # blend layers and HUD
        out = blend_glow(frame, glow_layer)

        # FPS smoothing
        now = time.time()
        dt = now - prev_time
        prev_time = now
        inst_fps = 1.0 / dt if dt > 0 else 0.0
        fps = FPS_SMOOTHING * fps + (1.0 - FPS_SMOOTHING) * inst_fps

        cv2.putText(out, f'FPS: {fps:.1f}', (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (200,200,200), 2)
        cv2.putText(out, 'CLONE TRACKER', (10, 60), cv2.FONT_HERSHEY_SIMPLEX, 1.0, (255,255,255), 2)

        cv2.imshow('CLONE TRACKER', out)
        frame_idx += 1

        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

finally:
    cap.release()
    cv2.destroyAllWindows()
    try:
        import matplotlib.pyplot as plt
        plt.ioff(); plt.close('all')
    except Exception:
        pass
import cv2
import mediapipe as mp
import numpy as np
import time
import math
from collections import deque

from config import CAM_WIDTH, CAM_HEIGHT, MAX_TRAIL, PULSE_SPEED, BASE_THICKNESS, GLOW_THICKNESS, FPS_SMOOTHING, UPDATE_3D_EVERY, POSE_CONNECTIONS
from effects import get_gradient_color, draw_glowing_line, draw_glowing_circle, blend_glow
from viz3d import Viz3D

# Initialize MediaPipe
mp_pose = mp.solutions.pose
pose = mp_pose.Pose(static_image_mode=False, model_complexity=0, smooth_landmarks=True,
                    min_detection_confidence=0.5, min_tracking_confidence=0.5)

# Camera
cap = cv2.VideoCapture(0)
cap.set(cv2.CAP_PROP_FRAME_WIDTH, CAM_WIDTH)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, CAM_HEIGHT)

viz = Viz3D()

# trails: list of deques per landmark
trails = [deque(maxlen=MAX_TRAIL) for _ in range(33)]

prev_time = time.time()
fps = 0.0
frame_idx = 0

try:
    while True:
        success, frame = cap.read()
        if not success:
            print("Camera frame not available")
            break

        # flip to act like mirror (user expectation)
        frame = cv2.flip(frame, 1)
        h, w, _ = frame.shape
        frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = pose.process(frame_rgb)

        t = time.time()
        base_color = get_gradient_color(t)
        pulse = (math.sin(t * PULSE_SPEED) + 1) / 2
        color = tuple(int(c * (0.5 + 0.5 * pulse)) for c in base_color)

        glow_layer = np.zeros_like(frame, dtype=np.uint8)

        if results.pose_landmarks:
            lms = results.pose_landmarks.landmark
            # 2D clone (mirrored) and 3D normalized points
            pts2d = [(int((1 - lm.x) * w), int(lm.y * h)) for lm in lms]
            pts3d = [(lm.x*2-1, -(lm.y*2-1), lm.z) for lm in lms]

            # update trails
            for i, p in enumerate(pts2d):
                trails[i].appendleft(p)

            # draw trails
            for i, trail in enumerate(trails):
                for k in range(len(trail)-1):
                    alpha = 1.0 - (k / max(1, len(trail)))
                    c = tuple(int(cc * alpha) for cc in color)
                    p1 = trail[k]
                    p2 = trail[k+1]
                    cv2.line(glow_layer, p1, p2, c, BASE_THICKNESS+1, lineType=cv2.LINE_AA)

            # draw skeleton (clone)
            for a,b in POSE_CONNECTIONS:
                if a >= len(pts2d) or b >= len(pts2d): continue
                draw_glowing_line(glow_layer, pts2d[a], pts2d[b], color, thickness=BASE_THICKNESS+2, glow_thickness=GLOW_THICKNESS)

            # draw joints
            for p in pts2d:
                draw_glowing_circle(glow_layer, p, 6, color)

            # update 3D periodically
            if frame_idx % UPDATE_3D_EVERY == 0:
                viz.update(pts3d, connections=POSE_CONNECTIONS, color=tuple(c/255 for c in color))

        else:
            # show scanning text when no pose found
            h, w, _ = frame.shape
            search_text = "SCANNING..."
            font_scale = 1.0
            thickness = 2
            text_size = cv2.getTextSize(search_text, cv2.FONT_HERSHEY_SIMPLEX, font_scale, thickness)[0]
            text_x = (w - text_size[0]) // 2
            text_y = (h + text_size[1]) // 2
            scan_color = get_gradient_color(time.time())
            cv2.putText(frame, search_text, (text_x, text_y), cv2.FONT_HERSHEY_SIMPLEX, font_scale, scan_color, thickness)

        # blend layers and HUD
        out = blend_glow(frame, glow_layer)

        # FPS smoothing
        now = time.time()
        dt = now - prev_time
        prev_time = now
        inst_fps = 1.0 / dt if dt > 0 else 0.0
        fps = FPS_SMOOTHING * fps + (1.0 - FPS_SMOOTHING) * inst_fps

        cv2.putText(out, f'FPS: {fps:.1f}', (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (200,200,200), 2)
        cv2.putText(out, 'CLONE TRACKER', (10, 60), cv2.FONT_HERSHEY_SIMPLEX, 1.0, (255,255,255), 2)

        cv2.imshow('CLONE TRACKER', out)
        frame_idx += 1

        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

finally:
    cap.release()
    cv2.destroyAllWindows()
    try:
        import matplotlib.pyplot as plt
        plt.ioff(); plt.close('all')
    except Exception:
        pass
