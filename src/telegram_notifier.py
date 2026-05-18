import requests
import datetime
import cv2
import os

BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")

def send_alert(frame, alert_type):

    if not BOT_TOKEN or not CHAT_ID:
        print("Telegram credentials missing.")
        return

    timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    # Add timestamp text on image
    cv2.putText(
        frame,
        f"{alert_type} | {timestamp}",
        (20, 40),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.8,
        (0, 0, 255),
        2
    )

    image_path = "alert.jpg"
    cv2.imwrite(image_path, frame)

    message = f"""
🚨 ELDERLY SAFETY ALERT 🚨

Type: {alert_type}
Time: {timestamp}

Immediate attention required.
"""

    try:
        # Send message
        requests.post(
            f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage",
            data={
                "chat_id": CHAT_ID,
                "text": message
            }
        )

        # Send photo with caption
        with open(image_path, "rb") as photo:
            requests.post(
                f"https://api.telegram.org/bot{BOT_TOKEN}/sendPhoto",
                data={
                    "chat_id": CHAT_ID,
                    "caption": f"{alert_type}\nTime: {timestamp}"
                },
                files={"photo": photo}
            )

        print("Telegram alert sent successfully.")

    except Exception as e:
        print("Telegram error:", e)