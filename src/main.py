import cv2
import mediapipe as mp
import math
import threading
import speech_recognition as sr
import time

from .alert_manager import AlertManager
from .logger import init_db
from .telegram_notifier import send_alert

# ===============================
# INITIALIZATION
# ===============================
init_db()
alert = AlertManager()

last_alert_time = 0
ALERT_COOLDOWN = 20  # seconds

# ===============================
# VOICE LISTENER
# ===============================
recognizer = sr.Recognizer()

def voice_listener():
    while True:
        try:
            with sr.Microphone() as source:
                recognizer.adjust_for_ambient_noise(source, duration=0.3)
                audio = recognizer.listen(source)

            command = recognizer.recognize_google(audio).lower()

            if "i am fine" in command or "i am okay" in command:
                alert.cancel()

        except:
            continue

threading.Thread(target=voice_listener, daemon=True).start()

# ===============================
# MEDIAPIPE SETUP
# ===============================
mp_pose = mp.solutions.pose
pose = mp_pose.Pose(
    min_detection_confidence=0.6,
    min_tracking_confidence=0.6
)

mp_draw = mp.solutions.drawing_utils
cap = cv2.VideoCapture(0)

# ===============================
# VARIABLES
# ===============================
previous_points = None
previous_velocity = 0
abnormal_counter = 0
lying_counter = 0

current_status = "NORMAL"
CONFIRM_FRAMES = 5

# ===============================
# MAIN LOOP
# ===============================
while cap.isOpened():
    ret, frame = cap.read()
    if not ret:
        break

    frame = cv2.flip(frame, 1)
    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    results = pose.process(rgb)

    new_status = "NORMAL"
    full_body_visible = False
    small_message = ""

    if results.pose_landmarks:

        lm = results.pose_landmarks.landmark

        # ===============================
        # FULL BODY VISIBILITY CHECK
        # ===============================
        required_landmarks = [0,11,12,23,24,25,26,27,28]
        full_body_visible = all(lm[i].visibility > 0.6 for i in required_landmarks)

        if not full_body_visible:
            small_message = "Full body not visible"

        # ===============================
        # FALL DETECTION (TORSO HEIGHT)
        # ===============================
        shoulder_y = (lm[11].y + lm[12].y) / 2
        hip_y = (lm[23].y + lm[24].y) / 2
        torso_height = abs(shoulder_y - hip_y)

        if torso_height < 0.13:
            lying_counter += 1
        else:
            lying_counter = 0

        # ===============================
        # BALANCED ABNORMAL DETECTION
        # ===============================
        points = [
            lm[0],          # head
            lm[11], lm[12], # shoulders
            lm[23], lm[24], # hips
            lm[13], lm[14], # elbows
            lm[25], lm[26]  # knees
        ]

        if previous_points is not None:
            total_motion = 0

            for i in range(len(points)):
                dx = points[i].x - previous_points[i].x
                dy = points[i].y - previous_points[i].y
                total_motion += math.sqrt(dx**2 + dy**2)

            acceleration = abs(total_motion - previous_velocity)
            previous_velocity = total_motion

            if total_motion > 0.075 and acceleration > 0.03:
                abnormal_counter += 1
            else:
                abnormal_counter = 0

        previous_points = points

        # ===============================
        # FINAL DECISION LOGIC
        # ===============================
        if lying_counter > CONFIRM_FRAMES:
            new_status = "FALL DETECTED"

        elif abnormal_counter >= 3:
            new_status = "ABNORMAL"

        else:
            new_status = "NORMAL"

        mp_draw.draw_landmarks(
            frame,
            results.pose_landmarks,
            mp_pose.POSE_CONNECTIONS
        )

    # ===============================
    # STATE CHANGE HANDLING
    # ===============================
    if new_status != current_status:

        if new_status == "FALL DETECTED":
            alert.trigger_fall()

            if time.time() - last_alert_time > ALERT_COOLDOWN:
                send_alert(frame, "FALL DETECTED")
                last_alert_time = time.time()

        elif new_status == "ABNORMAL":
            alert.trigger_abnormal()

        else:
            alert.reset_abnormal()

    current_status = new_status

    # ===============================
    # COLOR LOGIC
    # ===============================
    if current_status == "NORMAL":
        color = (0, 255, 0)

    elif current_status == "ABNORMAL":
        color = (0, 255, 255)

    elif current_status == "FALL DETECTED":
        color = (0, 0, 255)

    else:
        color = (0, 255, 0)

    # ===============================
    # DISPLAY
    # ===============================
    cv2.putText(
        frame,
        current_status,
        (40, 80),
        cv2.FONT_HERSHEY_SIMPLEX,
        1.5,
        color,
        3
    )

    if small_message:
        cv2.putText(
            frame,
            small_message,
            (40, frame.shape[0] - 20),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.6,
            (0, 255, 255),
            2
        )

    alert.update()
    cv2.imshow("Elderly AI Monitoring System", frame)

    if cv2.waitKey(10) & 0xFF == ord('q'):
        break

alert.reset_abnormal()
cap.release()
cv2.destroyAllWindows()