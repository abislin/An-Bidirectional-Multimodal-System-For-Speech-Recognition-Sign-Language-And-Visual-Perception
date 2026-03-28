import pyttsx3
import speech_recognition as sr
import requests
import wikipedia
import datetime
import subprocess
import threading
import re
import pyjokes
import pyautogui
import ctypes
import os
import webbrowser
from collections import deque


class AIAssistant:
    def __init__(self):
        self.tts_engine = pyttsx3.init()
        self.recognizer = sr.Recognizer()
        self.microphone = sr.Microphone()
        self.is_speaking = False
        self.stop_speaking_flag = False
        self.intro_played = False
        self.command_history = deque(maxlen=10)

        # Set up voice properties
        voices = self.tts_engine.getProperty('voices')
        if len(voices) > 1:
            self.tts_engine.setProperty('voice', voices[1].id)
        self.tts_engine.setProperty('rate', 150)
        self.tts_engine.setProperty('volume', 1.0)

        # Weather API
        self.weather_api_key = "dee8a78285d9eb88871d090653098838"

        # Application paths
        self.app_paths = {
            "notepad": "notepad.exe",
            "calculator": "calc.exe",
            "chrome": "chrome.exe",
            "file explorer": "explorer.exe",
            "command prompt": "cmd.exe",
            "paint": "mspaint.exe",
            "task manager": "taskmgr.exe",
            "control panel": "control.exe"
        }

    def speak(self, text):
        """Convert text to speech with stop functionality"""
        if self.is_speaking:
            self.stop_speaking()

        self.is_speaking = True
        self.stop_speaking_flag = False

        def speak_thread():
            try:
                # Play intro only once
                if not self.intro_played and "hello" in text.lower():
                    intro_text = (
                        "Hello, I am your AI Assistant. "
                        "I can help you with sign language translation, object detection, "
                        "weather information, calculations, and much more. How can I assist you today?"
                    )
                    sentences = re.split(r'[.!?]+', intro_text)
                    self.intro_played = True
                else:
                    sentences = re.split(r'[.!?]+', text)

                for sentence in sentences:
                    if self.stop_speaking_flag:
                        break
                    if sentence.strip():
                        self.tts_engine.say(sentence.strip())
                        self.tts_engine.runAndWait()
                self.is_speaking = False
            except Exception as e:
                print(f"TTS Error: {e}")
                self.is_speaking = False

        thread = threading.Thread(target=speak_thread)
        thread.daemon = True
        thread.start()

    def stop_speaking(self):
        """Stop the current speech"""
        self.stop_speaking_flag = True
        self.tts_engine.stop()
        self.is_speaking = False

    def listen(self):
        """Listen for voice commands"""
        try:
            with self.microphone as source:
                self.recognizer.adjust_for_ambient_noise(source, duration=1)
                print("🎤 Listening...")
                audio = self.recognizer.listen(source, timeout=8)

            command = self.recognizer.recognize_google(audio).lower()
            print(f"Recognized: {command}")
            self.command_history.append(command)
            return command
        except sr.WaitTimeoutError:
            return ""
        except sr.UnknownValueError:
            return ""
        except Exception as e:
            print(f"Listening error: {e}")
            return ""

    def text_input(self):
        """Text-based input method"""
        print("📝 Please enter your command:")
        command = input().lower()
        self.command_history.append(command)
        return command

    # === ENHANCED COMMANDS FROM FRIDAY ASSISTANT ===

    def play_on_youtube(self, query):
        """Play video on YouTube"""
        try:
            import pywhatkit
            self.speak(f"Playing {query} on YouTube")
            pywhatkit.playonyt(query)
            return f"Playing {query} on YouTube"
        except ImportError:
            # Fallback: open YouTube search in browser
            search_url = f"https://www.youtube.com/results?search_query={query.replace(' ', '+')}"
            webbrowser.open(search_url)
            return f"Searching YouTube for {query}"
        except Exception as e:
            return f"Error playing on YouTube: {str(e)}"

    def tell_joke(self):
        """Tell a random joke"""
        try:
            joke = pyjokes.get_joke()
            self.speak(joke)
            return joke
        except Exception as e:
            return f"Error telling joke: {str(e)}"

    def calculate_expression(self, expression):
        """Calculate mathematical expression"""
        try:
            # Safety: only allow basic math operations
            allowed_chars = set('0123456789+-*/.() ')
            if all(c in allowed_chars for c in expression):
                result = eval(expression)
                return f"The result of {expression} is {result}"
            else:
                return "Sorry, I can only calculate basic mathematical expressions."
        except Exception as e:
            return f"Error in calculation: {str(e)}"

    def lock_screen(self):
        """Lock the computer screen"""
        try:
            if os.name == 'nt':  # Windows
                ctypes.windll.user32.LockWorkStation()
                return "Locking your screen now"
            else:  # Linux/Mac
                return "Screen lock not supported on this operating system"
        except Exception as e:
            return f"Error locking screen: {str(e)}"

    def system_sleep(self):
        """Put system to sleep"""
        try:
            if os.name == 'nt':  # Windows
                os.system("rundll32.exe powrprof.dll,SetSuspendState 0,1,0")
                return "Putting system to sleep"
            else:  # Linux/Mac
                return "Sleep command not supported on this operating system"
        except Exception as e:
            return f"Error putting system to sleep: {str(e)}"

    def open_application(self, app_name):
        """Open system applications"""
        try:
            app_name_lower = app_name.lower()

            # Try to find the application in predefined paths
            for key, path in self.app_paths.items():
                if key in app_name_lower:
                    subprocess.Popen(path)
                    return f"Opening {key}"

            # Try to open with Windows search
            pyautogui.press('win')
            pyautogui.typewrite(app_name)
            time.sleep(1)
            pyautogui.press('enter')
            return f"Searching for {app_name}"

        except Exception as e:
            return f"Error opening application: {str(e)}"

    def capture_screenshot(self):
        """Capture screenshot"""
        try:
            import pyautogui
            screenshot = pyautogui.screenshot()
            timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"screenshot_{timestamp}.png"
            screenshot.save(filename)
            return f"Screenshot saved as {filename}"
        except Exception as e:
            return f"Error capturing screenshot: {str(e)}"

    def get_system_info(self):
        """Get basic system information"""
        try:
            import platform
            system = platform.system()
            version = platform.version()
            processor = platform.processor()

            info = f"System: {system}, Version: {version}, Processor: {processor}"
            return info
        except Exception as e:
            return f"Error getting system info: {str(e)}"

    # === EXISTING WEATHER AND OTHER FUNCTIONS ===

    def get_weather(self, city="Mumbai"):
        """Get weather information for a city"""
        try:
            if self.weather_api_key == "dee8a78285d9eb88871d0906530988381":
                return "Weather API key not configured. Please set up your OpenWeather API key."

            url = f"http://api.openweathermap.org/data/2.5/weather?q={city}&appid={self.weather_api_key}&units=metric"
            response = requests.get(url)

            if response.status_code == 401:
                return "Invalid API key. Please check your OpenWeather API configuration."
            elif response.status_code != 200:
                return f"Could not fetch weather for {city}."

            data = response.json()
            temp = data['main']['temp']
            humidity = data['main']['humidity']
            description = data['weather'][0]['description']
            wind_speed = data['wind']['speed']

            weather_info = (
                f"Weather in {city}: {description.capitalize()}, "
                f"Temperature: {temp}°C, Humidity: {humidity}%, "
                f"Wind Speed: {wind_speed} m/s"
            )
            return weather_info

        except Exception as e:
            return f"Error fetching weather: {str(e)}"

    def get_time(self):
        """Get current time"""
        now = datetime.datetime.now()
        return f"Current time is {now.strftime('%I:%M %p')} on {now.strftime('%A, %B %d, %Y')}"

    def get_date(self):
        """Get current date"""
        now = datetime.datetime.now()
        return f"Today is {now.strftime('%A, %B %d, %Y')}"

    def search_wikipedia(self, query):
        """Search Wikipedia for information"""
        try:
            summary = wikipedia.summary(query, sentences=2)
            return f"According to Wikipedia: {summary}"
        except wikipedia.exceptions.DisambiguationError as e:
            return f"Multiple results found. Please be more specific."
        except wikipedia.exceptions.PageError:
            return f"No Wikipedia page found for '{query}'"
        except Exception as e:
            return f"Error searching Wikipedia: {str(e)}"

    def execute_command(self, command):
        """Execute desktop commands"""
        command = command.lower().strip()

        try:
            if "open notepad" in command:
                subprocess.Popen('notepad.exe')
                return "Opening Notepad"
            elif "open calculator" in command:
                subprocess.Popen('calc.exe')
                return "Opening Calculator"
            elif "open chrome" in command or "open browser" in command:
                subprocess.Popen('chrome.exe')
                return "Opening Chrome"
            elif "open explorer" in command or "open file explorer" in command:
                subprocess.Popen('explorer.exe')
                return "Opening File Explorer"
            elif "open command prompt" in command or "open cmd" in command:
                subprocess.Popen('cmd.exe')
                return "Opening Command Prompt"
            else:
                return f"Command '{command}' not recognized"
        except Exception as e:
            return f"Error executing command: {str(e)}"

    def process_query(self, query):
        """Process natural language queries with enhanced capabilities"""
        query = query.lower().strip()
        response = ""

        # Enhanced command processing
        if any(word in query for word in ['play', 'youtube']):
            if 'play' in query:
                song = query.replace('play', '').replace('on youtube', '').strip()
                response = self.play_on_youtube(song)

        # Joke commands
        elif any(word in query for word in ['joke', 'tell me a joke']):
            response = self.tell_joke()

        # Calculation commands
        elif any(word in query for word in ['calculate', 'what is']):
            if 'calculate' in query:
                expression = query.replace('calculate', '').strip()
            elif 'what is' in query:
                expression = query.replace('what is', '').strip()
            else:
                expression = query
            response = self.calculate_expression(expression)

        # System commands
        elif any(word in query for word in ['lock screen', 'lock computer']):
            response = self.lock_screen()

        elif any(word in query for word in ['sleep', 'hibernate', 'shutdown']):
            response = self.system_sleep()

        elif any(word in query for word in ['open', 'launch', 'start']):
            app_name = query.replace('open', '').replace('launch', '').replace('start', '').strip()
            response = self.open_application(app_name)

        elif any(word in query for word in ['screenshot', 'capture screen']):
            response = self.capture_screenshot()

        elif any(word in query for word in ['system info', 'system information']):
            response = self.get_system_info()

        # Existing commands
        elif any(word in query for word in ['weather', 'temperature', 'humidity', 'forecast']):
            if 'in' in query:
                city = query.split('in')[-1].strip()
            else:
                city = "Mumbai"
            response = self.get_weather(city)

        elif any(word in query for word in ['time', 'clock']):
            response = self.get_time()

        elif any(word in query for word in ['date', 'today', 'day']):
            response = self.get_date()

        elif any(word in query for word in ['wikipedia', 'search', 'what is', 'who is']):
            search_term = query.replace('wikipedia', '').replace('search', '').replace('what is', '').replace('who is',
                                                                                                              '').strip()
            if search_term:
                response = self.search_wikipedia(search_term)
            else:
                response = "Please specify what you want to search for."

        # Desktop commands
        elif any(word in query for word in ['open', 'run', 'start', 'execute']):
            response = self.execute_command(query)

        # Greetings
        elif any(word in query for word in ['hello', 'hi', 'hey']):
            response = "Hello! I'm your enhanced AI Assistant. I can help you with sign language, object detection, calculations, jokes, and much more!"

        # How are you
        elif any(word in query for word in ['how are you', 'how do you do']):
            response = "I'm functioning perfectly! Ready to help you with sign language translation, object detection, or any other tasks you have."

        # Name
        elif any(word in query for word in ['your name', 'who are you']):
            response = "I'm your Enhanced AI Assistant with sign language recognition, object detection, and many other capabilities!"

        # Stop speaking
        elif any(word in query for word in ['stop', 'shut up', 'be quiet']):
            self.stop_speaking()
            response = "Okay, I've stopped speaking."

        # Command history
        elif any(word in query for word in ['history', 'previous commands']):
            if self.command_history:
                response = "Recent commands: " + ", ".join(list(self.command_history)[-5:])
            else:
                response = "No command history yet."

        # Default response
        else:
            response = f"I received: '{query}'. I can help with weather, time, calculations, jokes, Wikipedia searches, system control, and much more!"

        return response

    def get_command_history(self):
        """Get recent command history"""
        return list(self.command_history)