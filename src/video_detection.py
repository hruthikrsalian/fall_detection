import cv2
import mediapipe as mp
import math
import sys

# ===============================
# CHECK VIDEO ARGUMENT
# ===============================
if len(sys.argv) < 2:
    print("Usage: python -m src.video_detection <video_path>")
    sys.exit()

video_path = sys.argv[1]

# ===============================
# MEDIAPIPE SETUP
# ===============================
mp_pose = mp.solutions.pose
pose = mp_pose.Pose(
    min_detection_confidence=0.6,
    min_tracking_confidence=0.6
)

mp_draw = mp.solutions.drawing_utils
cap = cv2.VideoCapture(video_path)

if not cap.isOpened():
    print("Error opening video file")
    sys.exit()

previous_points = None
previous_velocity = 0
abnormal_counter = 0
lying_counter = 0
CONFIRM_FRAMES = 5

print("Processing video...")

while cap.isOpened():
    ret, frame = cap.read()
    if not ret:
        break

    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    results = pose.process(rgb)

    status = "NORMAL"

    if results.pose_landmarks:
        lm = results.pose_landmarks.landmark

        # ===============================
        # FALL DETECTION
        # ===============================
        shoulder_y = (lm[11].y + lm[12].y) / 2
        hip_y = (lm[23].y + lm[24].y) / 2
        torso_height = abs(shoulder_y - hip_y)

        if torso_height < 0.13:
            lying_counter += 1
        else:
            lying_counter = 0

        # ===============================
        # ABNORMAL DETECTION
        # ===============================
        points = [
            lm[0],
            lm[11], lm[12],
            lm[23], lm[24],
            lm[13], lm[14],
            lm[25], lm[26]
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
        # DECISION
        # ===============================
        if lying_counter > CONFIRM_FRAMES:
            status = "FALL DETECTED"

        elif abnormal_counter >= 3:
            status = "ABNORMAL"

        else:
            status = "NORMAL"

        mp_draw.draw_landmarks(frame, results.pose_landmarks,
                               mp_pose.POSE_CONNECTIONS)

    # ===============================
    # DISPLAY
    # ===============================
    if status == "NORMAL":
        color = (0, 255, 0)
    elif status == "ABNORMAL":
        color = (0, 255, 255)
    else:
        color = (0, 0, 255)

    cv2.putText(frame, status,
                (40, 80),
                cv2.FONT_HERSHEY_SIMPLEX,
                1.5,
                color,
                3)

    cv2.imshow("Video Detection", frame)

    if cv2.waitKey(25) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()

print("Video processing completed.")