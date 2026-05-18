import os
import subprocess
from flask import Flask, render_template, request, redirect, url_for

app = Flask(__name__)

UPLOAD_FOLDER = "uploads"
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER

if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

process = None

# ===============================
# HOME PAGE
# ===============================
@app.route("/")
def home():
    return render_template("index.html")

# ===============================
# LIVE DETECTION
# ===============================
@app.route("/live")
def live_detection():
    global process

    if process is None:
        process = subprocess.Popen(["python", "-m", "src.main"])

    return render_template("live.html")

# ===============================
# STOP LIVE
# ===============================
@app.route("/stop")
def stop_detection():
    global process

    if process is not None:
        process.terminate()
        process = None

    return redirect(url_for("home"))

# ===============================
# SHOW UPLOAD PAGE
# ===============================
@app.route("/upload", methods=["GET"])
def upload_page():
    return render_template("upload.html")

# ===============================
# HANDLE VIDEO UPLOAD
# ===============================
@app.route("/upload", methods=["POST"])
def upload_video():

    if "video" not in request.files:
        return "No file selected"

    video = request.files["video"]

    if video.filename == "":
        return "No file selected"

    filepath = os.path.join(app.config["UPLOAD_FOLDER"], video.filename)
    video.save(filepath)

    subprocess.Popen(["python", "-m", "src.video_detection", filepath])

    return render_template("processing.html", filename=video.filename)

# ===============================
# RUN APP
# ===============================
if __name__ == "__main__":
    app.run(debug=True)