import speech_recognition as sr
import serial
import time
import pyttsx3

# ---------- SETTINGS ----------
ARDUINO_PORT = "COM8"   # 🔁 change this if needed
BAUD_RATE = 9600
# ------------------------------

# text to speech
engine = pyttsx3.init()
engine.setProperty("rate", 180)

def say(text):
    print(text)
    engine.say(text)
    engine.runAndWait()

# speech recognition
recognizer = sr.Recognizer()
mic = sr.Microphone()

# connect to Arduino
try:
    arduino = serial.Serial(ARDUINO_PORT, BAUD_RATE, timeout=1)
    time.sleep(2)
    say("Light controller connected")
except:
    say("Arduino not detected")
    exit()

def listen():
    with mic as source:
        recognizer.adjust_for_ambient_noise(source, duration=0.5)
        audio = recognizer.listen(source)
        try:
            return recognizer.recognize_google(audio).lower()
        except:
            return ""

def light_on():
    arduino.write(b"ON\n")
    say("Light turned on")

def light_off():
    arduino.write(b"OFF\n")
    say("Light turned off")

# -------- MAIN LOOP --------
say("Voice light control started")

while True:
    print("Listening...")
    command = listen()

    if "light on" in command or "turn on the light" in command:
        light_on()

    elif "light off" in command or "turn off the light" in command:
        light_off()

    elif "exit" in command or "stop" in command:
        say("Exiting light control")
        break
