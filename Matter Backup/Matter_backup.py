import speech_recognition as sr
import win32com.client
import os
import webbrowser
import datetime
import subprocess
import threading
import pythoncom
import time
import pyautogui
import urllib.parse
import wikipedia
import random
import requests
from PyQt5.QtWidgets import QApplication, QWidget
from PyQt5.QtGui import QPainter, QColor
from PyQt5.QtCore import Qt
import sys
import json
import asyncio
import edge_tts
from playsound import playsound
import uuid
import ollama
import pyttsx3
import serial

AI_CACHE = {}

os.environ["PYTHONIOENCODING"] = "utf-8"

speaker = win32com.client.Dispatch("SAPI.SpVoice")
voices = speaker.GetVoices()
speaker.Voice = voices.Item(1)

#pythoncom.CoInitialize()
#engine = pyttsx3.init()
#engine.setProperty("rate", 190)
#engine.setProperty("volume", 1.0)


#voices = engine.getProperty("voices")

ARDUINO_PORT = "COM8"   # 🔁 change this if needed
BAUD_RATE = 9600

# pick female voice
#engine.setProperty("voice", voices[1].id)


recognizer = sr.Recognizer()
mic = sr.Microphone()


NEWS_API_KEY = "de8c549ac71b43858f6a4522ffb14225"






#for app id's
APP_ALIASES = {
    "whatsapp": "5319275A.WhatsAppDesktop_cv1g1gvanyjgm!App",
    "visual studio code": "code",
    "vscode": "code",
    "calculator": "Microsoft.WindowsCalculator_8wekyb3d8bbwe!App",
    "camera": "Microsoft.WindowsCamera_8wekyb3d8bbwe!App",
    "photos": "Microsoft.Windows.Photos_8wekyb3d8bbwe!App",
    "settings": "windows.immersivecontrolpanel_cw5n1h2txyewy!microsoft.windows.immersivecontrolpanel",
    "clock": "Microsoft.WindowsAlarms_8wekyb3d8bbwe!App",
    "voice recorder": "Microsoft.WindowsSoundRecorder_8wekyb3d8bbwe!App",
    "snipping tool": "Microsoft.ScreenSketch_8wekyb3d8bbwe!App",
    "paint": "Microsoft.Paint_8wekyb3d8bbwe!App",
    "store": "Microsoft.WindowsStore_8wekyb3d8bbwe!App",
    "edge": "Microsoft.MicrosoftEdge_8wekyb3d8bbwe!MicrosoftEdge",
    "mail": "microsoft.windowscommunicationsapps_8wekyb3d8bbwe!microsoft.windowslive.mail",
    "calendar": "microsoft.windowscommunicationsapps_8wekyb3d8bbwe!microsoft.windowslive.calendar",
    "movies": "Microsoft.ZuneVideo_8wekyb3d8bbwe!App",
    "music": "Microsoft.ZuneMusic_8wekyb3d8bbwe!App"

}

LEARNED_APPS_FILE = "learned_apps.json"

def load_learned_apps():
    if os.path.exists(LEARNED_APPS_FILE):
        with open(LEARNED_APPS_FILE, "r") as f:
            return json.load(f)
    return {}

def save_learned_apps(data):
    with open(LEARNED_APPS_FILE, "w") as f:
        json.dump(data, f, indent=4)

LEARNED_APPS = load_learned_apps()




#from pathlib import Path

#path = Path("C:\\Users\\Harshil Swami\\AppData\\Local\\Programs\\Microsoft VS Code\\Code.exe")

def clear_screen():
    if os.name == 'nt':
        _ = os.system('cls') 

#async def say_async(text):
 #   filename = f"voice_{uuid.uuid4().hex}.mp3"

  #  communicate = edge_tts.Communicate(text, VOICE)
   # await communicate.save(filename)

    #playsound(filename)

    #try:
     #   os.remove(filename)  # cleanup after playing
    #except:
     #   pass


# say out loud
tts_lock = threading.Lock()

def say(text):
    print(text)
    speaker.Speak(text)






with mic as source:
    recognizer.adjust_for_ambient_noise(source, duration=1)

# it's own brain
def ask_local_ai(question):
    if question in AI_CACHE:
        return AI_CACHE[question]

    response = ollama.chat(
        model="phi3:mini",
        messages=[
            {"role": "system", "content": "You are Matter. Reply in one short sentence."},
            {"role": "user", "content": question}
        ],
        options={"num_predict": 30}
    )

    answer = response["message"]["content"]
    AI_CACHE[question] = answer
    return answer



# takes commands
def takeCommand():
    with mic as source:
        try:
            audio = recognizer.listen(
                source,
                timeout=2,
                phrase_time_limit=3
            )
            query = recognizer.recognize_google(audio, language="en-in")
            print(query)
            return query.lower().strip()
        except:
            return None



def light_on():
    arduino.write(b"ON\n")
    say("Light turned on")

def light_off():
    arduino.write(b"OFF\n")
    say("Light turned off")


# learn new apps to open
def learn_new_app(app_name):
    say(f"I don't know {app_name}. Please open it manually.")
    say("I will learn it once it opens.")

    time.sleep(5)

    # Ask Windows where the app exe is
    try:
        result = subprocess.check_output(
            f'powershell "(Get-Command {app_name}).Source"',
            shell=True,
            text=True
        ).strip()

        if result:
            LEARNED_APPS[app_name] = result
            save_learned_apps(LEARNED_APPS)
            say(f"I learned how to open {app_name}")
            print(f"Learned {app_name} → {result}")
        else:
            say("I couldn't find the app location.")

    except:
        say("I couldn't learn that app. Please use its exact name.")



# opens apps
def open_any_app(app_name):
    app_name = app_name.lower().strip()

    # 1️⃣ Store apps
    if app_name in APP_ALIASES:
        subprocess.Popen(
            f'explorer.exe shell:AppsFolder\\{APP_ALIASES[app_name]}',
            shell=True
        )
        return True

    # 2️⃣ Learned apps (FULL PATH)
    if app_name in LEARNED_APPS:
        try:
            os.startfile(LEARNED_APPS[app_name])
            return True
        except:
            return False

    # 3️⃣ Normal start
    try:
        subprocess.Popen(f'start "" "{app_name}"', shell=True)
        return True
    except:
        return False


# youtube search
def search_youtube(query):
    query = query.replace(" ", "+")
    url = f"https://www.youtube.com/results?search_query={query}"
    webbrowser.open(url)

# youtube video aotuplay
def play_youtube(query):
    query = query.replace(" ", "+")
    url = f"https://www.youtube.com/results?search_query={query}"
    webbrowser.open(url)

    # wait for browser + page load
    time.sleep(4)

    # click roughly where the first video thumbnail is
    pyautogui.click(600, 350)


# send messages on whatsapp
def send_whatsapp_message(phone_number, message):
    encoded_message = urllib.parse.quote(message)
    url = f"https://wa.me/{phone_number}?text={encoded_message}"

    webbrowser.open(url)

    # wait for WhatsApp Web to load
    time.sleep(6)

    # press Enter to send
    pyautogui.press("enter")


# answers google
def fast_answer(question):
    q = urllib.parse.quote(question)
    webbrowser.open(f"https://www.google.com/search?q={q}")

# answer itself
def answer_question_fast(question):
    try:
        wikipedia.set_lang("en")

        # 🚀 disable slow features
        page = wikipedia.page(question, auto_suggest=False, preload=False)

        # take ONLY first sentence
        answer = page.summary.split(".")[0]

        print(answer)
        return answer

    except wikipedia.DisambiguationError as e:
        print(f"I found multiple meanings for {question}")
        return f"I found multiple meanings for {question}"
    except:
        print("Sorry, I don't know that yet.")
        return "Sorry, I don't know that yet."


# Glowing thingie
class GlowOrb(QWidget):
    def __init__(self):
        super().__init__()
        self.glow = False
        self.init_ui()

    def init_ui(self):
        self.setFixedSize(120, 120)
        self.setWindowFlags(Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.move(10, 1000)  # adjust position if needed
        self.show()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)

        if self.glow:
            color = QColor(0, 255, 255, 220)  # bright glow
        else:
            color = QColor(0, 150, 150, 120)  # idle glow

        painter.setBrush(color)
        painter.setPen(Qt.NoPen)
        painter.drawEllipse(10, 10, 100, 100)

    def activate_glow(self):
        self.glow = True
        self.update()

    def deactivate_glow(self):
        self.glow = False
        self.update()

orb = None

def start_glow_orb():
    global orb
    app = QApplication(sys.argv)
    orb = GlowOrb()
    app.exec_()


# small talks
def handle_small_talk(query):
    responses = {
        "how are you": [
            "I'm doing great. Thanks for asking.",
            "Running smoothly and ready to help.",
            "All systems are up."
        ],
        "what do you say":[
            "I've indeed been uploaded sir.",
            "At your service sir"
        ],
        "how r u": [
            "I'm doing great. Thanks for asking.",
            "Running smoothly and ready to help.",
            "All systems are up."
        ],
        "who made you": [
            "I was created by you. I'm your assistant.",
            "You built me. I'm Matter.",
        ],
        "hu made u": [
            "I was created by you. I'm your assistant.",
            "You built me. I'm Matter.",
        ],
        "who made u": [
            "I was created by you. I'm your assistant.",
            "You built me. I'm Matter.",
        ],
        "hu made you": [
            "I was created by you. I'm your assistant.",
            "You built me. I'm Matter.",
        ],
        "what can you do": [
            "I can open apps, answer questions, and help you daily.",
            "I can assist you with apps, searches, and tasks.",
        ],
        "are you real": [
            "As real as software can be.",
            "I exist to help you.",
        ],
        "hello": [
            "Hello.",
            "Hi there.",
            "Hey."
        ],
        "thank you": [
            "You're welcome.",
            "Happy to help.",
        ]
    }

    for key in responses:
        if key in query:
            say(random.choice(responses[key]))
            return True

    return False

#daily brief
def daily_briefing():
    now = datetime.datetime.now()

    hour = now.hour
    minute = now.strftime("%M")
    day = now.strftime("%A")
    date = now.strftime("%d %B")

    # Greeting based on time
    
    if hour < 4:
        greeting = "It's midnight sir, you should take some rest"
    elif hour < 12:
        greeting = "Good morning sir"
    elif hour < 17:
        greeting = "Good afternoon sir"
    else:
        greeting = "Good evening sir"
    
    say("At your service sir!")
    say(f"{greeting}. Today is {day}, {date}. The time is {hour} {minute}.")
    tell_weather("Ahmedabad")

# news
def tell_news():
    try:
        url = (
            "https://newsapi.org/v2/everything?"
            "q=india&"
            "sortBy=publishedAt&"
            "pageSize=5&"
            f"apiKey={NEWS_API_KEY}"
        )

        response = requests.get(url)
        data = response.json()

        #print(data)  # DEBUG (important)

        if data.get("status") != "ok":
            say("I couldn't fetch the news.")
            return

        articles = data.get("articles", [])

        if len(articles) == 0:
            say("No news found right now.")
            return

        say("Here are the latest news headlines.")

        for i, article in enumerate(articles[:5], start=1):
            title = article.get("title")
            if title:
                say(f"Headline {i}. {title}")

    except Exception as e:
        print(e)
        say("Something went wrong while getting the news.")

# weather
def tell_weather(city="Ahmedabad"):
    API_KEY = "1016bd0e167d182ecb13637e22a897db"
    url = (
        f"https://api.openweathermap.org/data/2.5/weather"
        f"?q={city}&appid={API_KEY}&units=metric"
    )

    try:
        response = requests.get(url, timeout=3)
        data = response.json()

        if str(data["cod"]) != "200":
            say("I couldn't get the weather right now.")
            return

        temp = int(data["main"]["temp"])
        feels_like = int(data["main"]["feels_like"])
        description = data["weather"][0]["description"]

        say(f"The weather in {city} is {description}. The temperature is {temp} degrees Celsius. It feels like {feels_like} degrees.")
        print(f"The weather in {city} is {description}. The temperature is {temp} degrees Celsius. It feels like {feels_like} degrees.")
        
    except:
        say("Sorry, I couldn't fetch the weather.")

# warm-up
def warmup_ollama():
    try:
        ollama.chat(
            model="phi3:mini",
            messages=[{"role": "user", "content": "hi"}],
            options={"num_predict": 5}
        )
        print("Ollama warmed up")
    except:
        print("Ollama warmup failed")

#voice loop
def main():
    
    threading.Thread(target=start_glow_orb, daemon=True).start()

    
    try:

        warmup_ollama()
        

        #threading.Thread(target=start_glow_ui, daemon=True).start()
        clear_screen()
        print("Hello, I'm Matter. Just take my name and give commands")
        say("Hello, I'm Matter.")
        while True:
            handled = False # for unhandeled commands

            clear_screen()

            print("Hello, I'm Matter. Just take my name and give commands")
            print("Listening....")
            query = takeCommand()
            print("Pending....")
            

            if not query:
                continue

            #small talks
            if handle_small_talk(query):
                continue
                

            #daily briefing
            if any(phrase in query for phrase in ["good morning", "daily briefing", "good evening", "the time",  "brief me", "daddy's home", "come on"]):
                daily_briefing()
                continue
            
            #daily news
            if any(word in query for word in ["news", "headlines", "today's news"]):
                tell_news()
                continue

            #exit
            if any(word in query for word in ["good night", "goodbye", "exit", "see you later"]):
                say("Alright sir, see you later. Take care!")
                exit(0)
            
            if any(w in query for w in ["matter", "hey matter", "ok matter"]):
                if orb:
                    orb.activate_glow()

                
                say("Yes, I'm listening")
                
                print("Listening.......")
                
                query = takeCommand()
                if not query:
                    continue
                

                if "light on" in query or "turn on the light" in query or "switch on" in query:
                    light_on()
                    handled = True
                    

                elif "light off" in query or "turn off the light" in query or "switch off" in query:
                    light_off()
                    handled = True

                if "weather" in query:
                    say("Checking the weather")
                    tell_weather("Ahmedabad")
                    handled = True
                    continue

                if "website" in query.lower():
                    try:
                        site = query.lower()
                        site = site.replace("open", "").replace("website", "")
                        site = site.strip().replace(" ", "")
                        url = f"https://{site}.com"
                        say(f"Opening {site}")
                        webbrowser.open(url)
                        handled = True
                    except:
                        say("Sorry, I couldn't open that website")
                        handled = True

                # youtube video logic
                if "play" in query and "youtube" in query:
                    search_query = query
                    search_query = search_query.replace("play", "")
                    search_query = search_query.replace("on youtube", "")
                    search_query = search_query.replace("youtube", "")
                    search_query = search_query.strip()

                    say(f"Playing {search_query} on YouTube")
                    play_youtube(search_query)
                    handled = True

                # bot search
                if any(word in query for word in["search", "someting", "google"]):
                    handled = True
                    print("What do you wanna search?")
                    say("What do you wanna search?")
                    print("Listening.....")
                    query = takeCommand()

                    while query.lower() == "unrecognizable":
                        print("Please repeat.")
                        say("Please repeat.")
                        print("Listening.....")
                        query = takeCommand()

                    question = query.strip()
                    say("Here's what I found.")
                    fast_answer(question)

                
                # say from wiki
                if any(word in query for word in ["what is", "who is", "how does", "tell me about"]):
                    handled = True
                    question = query.strip()
                    answer_from_wiki = answer_question_fast(question)
                    say(answer_from_wiki)

                    

                if "folder" in query.lower():
                    handled = True
                    folder = query.lower()
                    folder = folder.replace("open", "").replace("folder", "")
                    folder = folder.strip().replace(" ", "")
                    file_path = f"C:\\Users\\Harshil Swami\\{folder}"
                    os.startfile(file_path) # this handles spaces automatically
                    say(f"Opening {folder}")

                if "the time" in query.lower():
                    handled = True
                    hour = datetime.datetime.now().strftime("%H")
                    minutes = datetime.datetime.now().strftime("%M")
                    say(f"Sir, the time is {hour}{minutes} minutes")

                apps = [["notepad", "C:\\Windows\\notepad.exe"],
                            ["visual studio code", "C:\\Users\\Harshil Swami\\AppData\\Local\\Programs\\Microsoft VS Code\\Code.exe"]
                        # ["whatsapp", ""]
                            ]
                if "application" in query.lower():
                    handled = True
                    app_name = query.lower()
                    app_name = app_name.replace("open", "").replace("application", "")
                    app_name = app_name.strip()


                    say(f"Opening {app_name}")
                    success = open_any_app(app_name)
                    if not success:
                        learn_new_app(app_name)


                # whatsapp message
                if "message" in query and "whatsapp" in query:
                    # TEMP: map names to numbers
                    handled = True
                    CONTACTS = {
                        "mom": "918160245190",
                        "dad": "919898065907",
                        "harshil": "919265568001",
                        "krupa": "919913418898"
                    }

                    flag = 0
                    while flag == 0:
                        say("Whom should I message?")
                        print("Listening......")
                        name_or_number = takeCommand()
                        print(name_or_number)
                        if name_or_number in CONTACTS:
                            flag = 1
                        else: 
                            say("Please repeat")
                            print("Please repeat")
                

                    say("What should I say?")
                    print("Listening......")
                    message = takeCommand()
                    print(message)

                    
                    

                    if name_or_number in CONTACTS:
                        phone = CONTACTS[name_or_number]
                        say(f"Sending message to {name_or_number}")
                        send_whatsapp_message(phone, message)
                    else:
                        say("Sorry, I don't have that contact saved")

                if not handled:
                    say("Thinking")
                    answer = ask_local_ai(query)

                    # keep it fast
                    answer = answer.split(".")[0]

                    say(answer)
                    
                if orb:
                    orb.deactivate_glow()   


    finally:
        pythoncom.CoUninitialize()   


if __name__ == "__main__":
    clear_screen()
    try:
        arduino = serial.Serial(ARDUINO_PORT, BAUD_RATE, timeout=1)
        time.sleep(2)
        print("Light controller connected")
    except:
        print("Arduino not detected")
        #exit()
    clear_screen()
    
    main()