import speech_recognition as sr
import pyttsx3
import threading

class VoiceEngine:

    def __init__(self):
        self.recognizer = sr.Recognizer()
        self.engine = pyttsx3.init()
        self.engine.setProperty('rate', 170)
        self.running = False

    # -------------------------
    # Text-to-Speech
    # -------------------------
    def speak(self, text):
        print("Assistant:", text)
        self.engine.say(text)
        self.engine.runAndWait()

    # -------------------------
    # Start Listening Thread
    # -------------------------
    def start_listening(self, callback):
        self.running = True

        def listen_loop():
            while self.running:
                with sr.Microphone() as source:
                    self.recognizer.adjust_for_ambient_noise(source)
                    audio = self.recognizer.listen(source)

                try:
                    command = self.recognizer.recognize_google(audio).lower()
                    print("You said:", command)
                    callback(command)
                except:
                    continue

        threading.Thread(target=listen_loop, daemon=True).start()

    # -------------------------
    # Stop Listening
    # -------------------------
    def stop(self):
        self.running = False
