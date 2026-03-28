import tkinter as tk
from tkinter import scrolledtext, messagebox
from tkinter import ttk
import cv2
import numpy as np
from PIL import Image, ImageTk
import pyttsx3
import speech_recognition as sr
import threading
import datetime
import random
import time
from cvzone.HandTrackingModule import HandDetector
from .asl_phrases import ASLPhrases
from .heuristics import Heuristics


class SignLanguageWindow:
    def __init__(self, parent, model):
        self.window = tk.Toplevel(parent)
        self.window.title("Sign Language Chat - Real-time Communication")
        self.window.geometry("1200x900")
        self.window.configure(bg='#1e1e1e')
        self.window.protocol("WM_DELETE_WINDOW", self.on_close)
        self.asl_phrases = ASLPhrases()
        self.current_category = "greetings"
        self.model = model
        self.heuristics = Heuristics(model)
        self.current_text = ""
        self.last_hand_detected = False
        self.chat_history = []
        self.tts_engine = pyttsx3.init()
        self.recognizer = sr.Recognizer()
        self.microphone = sr.Microphone()
        self.auto_response_enabled = False

        # Auto-detection variables
        self.current_symbol = ""
        self.last_symbol = ""
        self.symbol_start_time = 0
        self.symbol_detection_threshold = 1  # seconds
        self.auto_add_enabled = True  # Enable auto-add feature

        self.cap = cv2.VideoCapture(0)
        if not self.cap.isOpened():
            self.cap = cv2.VideoCapture(1)

        self.detector = HandDetector(maxHands=1, detectionCon=0.8, minTrackCon=0.8)

        self.setup_ui()
        self.video_loop()

    def setup_ui(self):
        # Main container
        main_frame = tk.Frame(self.window, bg='#1e1e1e')
        main_frame.pack(fill='both', expand=True, padx=15, pady=15)

        # Header
        header_frame = tk.Frame(main_frame, bg='#1e1e1e')
        header_frame.pack(fill='x', pady=(0, 15))

        tk.Label(header_frame, text="💬 SIGN LANGUAGE CHAT - REAL-TIME COMMUNICATION",
                 font=('Arial', 14, 'bold'), fg='#00ff88', bg='#1e1e1e').pack()

        # Main content area - split into left and right
        content_frame = tk.Frame(main_frame, bg='#1e1e1e')
        content_frame.pack(fill='both', expand=True)

        # Left panel - Sign Language Input (60% width)
        left_panel = tk.Frame(content_frame, bg='#1e1e1e')
        left_panel.pack(side='left', fill='both', expand=True, padx=(0, 10))

        # Right panel - Chat Interface (40% width)
        right_panel = tk.Frame(content_frame, bg='#1e1e1e')
        right_panel.pack(side='right', fill='both', expand=True, padx=(10, 0))

        # ===== LEFT PANEL - Sign Language Input =====
        tk.Label(left_panel, text="✋ SIGN LANGUAGE INPUT",
                 font=('Arial', 11, 'bold'), fg='#00ff88', bg='#1e1e1e').pack(anchor='w', pady=(0, 8))

        # Camera feed - Optimized size
        camera_frame = tk.Frame(left_panel, bg='#2d2d2d', relief='raised', bd=1)
        camera_frame.pack(fill='both', expand=True, pady=(0, 10))

        # Smaller camera display (300px height)
        self.camera_label = tk.Label(camera_frame, bg='black', height=12)
        self.camera_label.pack(pady=8, padx=8, fill='both', expand=True)

        # Compact detection result with auto-add indicator
        result_frame = tk.Frame(left_panel, bg='#1e1e1e')
        result_frame.pack(fill='x', pady=(0, 8))

        tk.Label(result_frame, text="Detected:", font=('Arial', 10, 'bold'),
                 fg='white', bg='#1e1e1e').pack(side='left')

        self.pred_label = tk.Label(result_frame, text="SHOW HAND", font=('Arial', 12, 'bold'),
                                   fg='#ff6b6b', bg='#1e1e1e')
        self.pred_label.pack(side='left', padx=(5, 0))

        # Auto-add status indicator
        self.auto_add_indicator = tk.Label(result_frame, text="⏱️", font=('Arial', 10),
                                           fg='#ffa500', bg='#1e1e1e')
        self.auto_add_indicator.pack(side='left', padx=(10, 0))
        self.auto_add_indicator.config(text="")  # Hide initially

        # Compact text input area
        text_frame = tk.Frame(left_panel, bg='#1e1e1e')
        text_frame.pack(fill='x', pady=(0, 8))

        self.text_display = scrolledtext.ScrolledText(text_frame, height=2, font=('Arial', 10),
                                                      bg='#2d2d2d', fg='white', relief='sunken', bd=1)
        self.text_display.pack(fill='x', pady=3)

        # Compact suggestions (smaller buttons)
        sugg_frame = tk.Frame(left_panel, bg='#1e1e1e')
        sugg_frame.pack(fill='x', pady=(0, 8))

        tk.Label(sugg_frame, text="💡 Suggestions:", font=('Arial', 9, 'bold'),
                 fg='white', bg='#1e1e1e').pack(anchor='w')

        # Create 2 rows for 8 suggestions with smaller buttons
        sugg_row1 = tk.Frame(sugg_frame, bg='#1e1e1e')
        sugg_row1.pack(pady=3)
        sugg_row2 = tk.Frame(sugg_frame, bg='#1e1e1e')
        sugg_row2.pack(pady=3)

        self.sugg_buttons = []
        for i in range(8):
            if i < 4:
                parent_frame = sugg_row1
            else:
                parent_frame = sugg_row2

            btn = tk.Button(parent_frame, text=" ", font=('Arial', 8),
                            width=10, height=1, command=lambda idx=i: self.use_suggestion(idx),
                            bg='#495057', fg='white')
            btn.pack(side='left', padx=1)
            self.sugg_buttons.append(btn)

        # Compact control buttons (2 rows)
        control_frame = tk.Frame(left_panel, bg='#1e1e1e')
        control_frame.pack(fill='x', pady=(0, 5))

        controls_row1 = [
            ("🅰️ ADD", '#28a745', self.add_letter),
            ("␣ SPACE", '#17a2b8', self.add_space),
            ("🗑️ CLEAR", '#dc3545', self.clear_text)
        ]

        controls_row2 = [
            ("📤 SEND", '#6f42c1', self.send_message),
            ("🔊 SPEAK", '#fd7e14', self.speak_text),
            ("🎤 VOICE", '#20c997', self.voice_input)
        ]

        # Row 0 - Auto-add toggle
        row0_frame = tk.Frame(control_frame, bg='#1e1e1e')
        row0_frame.pack(pady=2)
        self.auto_add_var = tk.BooleanVar(value=True)
        auto_add_toggle = tk.Checkbutton(row0_frame, text="Auto-Add Letters (3s)",
                                         variable=self.auto_add_var, font=('Arial', 8),
                                         fg='white', bg='#1e1e1e', selectcolor='#2d2d2d',
                                         command=self.toggle_auto_add)
        auto_add_toggle.pack(side='left', padx=2)

        # Row 1
        row1_frame = tk.Frame(control_frame, bg='#1e1e1e')
        row1_frame.pack(pady=2)
        for text, color, command in controls_row1:
            btn = tk.Button(row1_frame, text=text, font=('Arial', 8),
                            bg=color, fg='white', width=8, height=1,
                            command=command)
            btn.pack(side='left', padx=1)

        # Row 2
        row2_frame = tk.Frame(control_frame, bg='#1e1e1e')
        row2_frame.pack(pady=2)
        for text, color, command in controls_row2:
            btn = tk.Button(row2_frame, text=text, font=('Arial', 8),
                            bg=color, fg='white', width=8, height=1,
                            command=command)
            btn.pack(side='left', padx=1)

        # Status bar
        self.status_label = tk.Label(left_panel, text="🔴 Show hand to camera",
                                     font=('Arial', 8), fg='#ff6b6b', bg='#1e1e1e')
        self.status_label.pack(fill='x', pady=(5, 0))

        # ===== RIGHT PANEL - Chat Interface =====
        tk.Label(right_panel, text="💬 REAL-TIME CHAT",
                 font=('Arial', 11, 'bold'), fg='#00b4d8', bg='#1e1e1e').pack(anchor='w', pady=(0, 8))

        # Auto-response toggle
        auto_response_frame = tk.Frame(right_panel, bg='#1e1e1e')
        auto_response_frame.pack(fill='x', pady=(0, 8))

        self.auto_response_var = tk.BooleanVar(value=False)
        auto_toggle = tk.Checkbutton(auto_response_frame, text="Enable Auto-Responses",
                                     variable=self.auto_response_var, font=('Arial', 8),
                                     fg='white', bg='#1e1e1e', selectcolor='#2d2d2d',
                                     command=self.toggle_auto_responses)
        auto_toggle.pack(anchor='w')

        # Chat display area (larger now)
        chat_frame = tk.Frame(right_panel, bg='#1e1e1e')
        chat_frame.pack(fill='both', expand=True, pady=(0, 10))

        self.chat_display = scrolledtext.ScrolledText(chat_frame, height=18, font=('Arial', 9),
                                                      bg='#2d2d2d', fg='white', relief='sunken', bd=1)
        self.chat_display.pack(fill='both', expand=True)

        # Configure chat tags
        self.chat_display.tag_configure("user", foreground="#00ff88", font=('Arial', 9, 'bold'))
        self.chat_display.tag_configure("partner", foreground="#00b4d8", font=('Arial', 9, 'bold'))
        self.chat_display.tag_configure("system", foreground="#ff6b6b", font=('Arial', 8, 'italic'))
        self.chat_display.tag_configure("timestamp", foreground="#666666", font=('Arial', 7))

        # Quick response buttons
        quick_response_frame = tk.Frame(right_panel, bg='#1e1e1e')
        quick_response_frame.pack(fill='x', pady=(0, 15))

        tk.Label(quick_response_frame, text="💬 Quick Responses:",
                 font=('Arial', 10, 'bold'), fg='white', bg='#1e1e1e').pack(anchor='w')

        quick_responses = [
            "Hello! 👋", "How are you?", "I understand 👍",
            "Can you repeat?", "Thank you! 😊", "Goodbye! 👋"
        ]

        quick_btn_frame = tk.Frame(quick_response_frame, bg='#1e1e1e')
        quick_btn_frame.pack(fill='x', pady=5)

        for i, response in enumerate(quick_responses):
            btn = tk.Button(quick_btn_frame, text=response, font=('Arial', 8),
                            bg='#495057', fg='white', width=15, height=1,
                            command=lambda r=response: self.send_quick_response(r))
            btn.grid(row=i // 3, column=i % 3, padx=2, pady=2)

        # Text input for partner
        partner_input_frame = tk.Frame(right_panel, bg='#1e1e1e')
        partner_input_frame.pack(fill='x', pady=(0, 10))

        tk.Label(partner_input_frame, text="Type your response:",
                 font=('Arial', 10, 'bold'), fg='white', bg='#1e1e1e').pack(anchor='w')

        input_subframe = tk.Frame(partner_input_frame, bg='#1e1e1e')
        input_subframe.pack(fill='x', pady=5)

        self.partner_input = tk.Entry(input_subframe, font=('Arial', 11), width=30)
        self.partner_input.pack(side='left', fill='x', expand=True, padx=(0, 5))
        self.partner_input.bind('<Return>', lambda e: self.send_partner_message())

        tk.Button(input_subframe, text="📤 Send", font=('Arial', 9, 'bold'),
                  bg='#007bff', fg='white', width=8,
                  command=self.send_partner_message).pack(side='left', padx=(0, 5))

        tk.Button(input_subframe, text="🔊 Speak", font=('Arial', 9, 'bold'),
                  bg='#6f42c1', fg='white', width=8,
                  command=self.speak_partner_message).pack(side='left')

        # Add welcome message to chat
        self.add_chat_message("system", "🤖 Welcome to Sign Language Chat!",
                              "Start communicating using sign language or text!")
        self.add_chat_message("system", "💡 Tips:",
                              "• Use sign language to type messages\n• Hold a sign for 3 seconds to auto-add\n• Click suggestions for quick words\n• Partner can respond via text or voice\n• Disable auto-responses when real partner is present")

        # Add a new section for Common Phrases
        phrase_frame = tk.Frame(right_panel, bg='#1e1e1e')
        phrase_frame.pack(fill='x', pady=(10, 15))

        tk.Label(phrase_frame, text="🗣️ COMMON PHRASES - Quick Communication",
                 font=('Arial', 11, 'bold'), fg='#ffd700', bg='#1e1e1e').pack(anchor='w')

        # Category selector
        cat_frame = tk.Frame(phrase_frame, bg='#1e1e1e')
        cat_frame.pack(fill='x', pady=5)

        categories = {
            "👋 Greetings": "greetings",
            "💧 Basic Needs": "basic_needs",
            "😊 Feelings": "feelings",
            "❓ Questions": "questions",
            "👪 Family": "family",
            "🚨 Emergency": "emergency",
            "📅 Daily": "daily",
            "👍 Responses": "responses",
            "♿ Special": "special_needs"
        }

        for cat_text, cat_key in categories.items():
            btn = tk.Button(cat_frame, text=cat_text, font=('Arial', 8),
                            bg='#495057', fg='white', width=12,
                            command=lambda c=cat_key: self.show_category(c))
            btn.pack(side='left', padx=1, pady=1)

        # Phrases display area
        self.phrases_display = scrolledtext.ScrolledText(phrase_frame, height=8,
                                                         font=('Arial', 10),
                                                         bg='#2d2d2d', fg='#ffd700',
                                                         relief='sunken', bd=2)
        self.phrases_display.pack(fill='x', pady=5)

        # Quick phrase buttons (top 6 phrases for current category)
        self.quick_phrase_frame = tk.Frame(phrase_frame, bg='#1e1e1e')
        self.quick_phrase_frame.pack(fill='x', pady=5)

        self.phrase_buttons = []
        for i in range(6):
            btn = tk.Button(self.quick_phrase_frame, text=f"Phrase {i + 1}",
                            font=('Arial', 9), bg='#6c757d', fg='white',
                            width=15, command=lambda idx=i: self.send_quick_phrase(idx))
            btn.grid(row=i // 3, column=i % 3, padx=2, pady=2)
            self.phrase_buttons.append(btn)

        # Show default category
        self.show_category("greetings")

    def show_category(self, category):
        """Show phrases for selected category"""
        self.current_category = category
        categories = self.asl_phrases.get_categories()

        if category in categories:
            phrases = categories[category]
            display_text = f"📋 {category.upper()} PHRASES:\n"
            display_text += "─" * 40 + "\n"

            for i, phrase in enumerate(phrases[:10], 1):
                sign = self.asl_phrases.get_word(phrase) or self.asl_phrases.get_sentence(phrase)
                if sign:
                    display_text += f"{i}. {phrase}: {sign}\n"
                else:
                    display_text += f"{i}. {phrase}\n"

            self.phrases_display.delete('1.0', tk.END)
            self.phrases_display.insert('1.0', display_text)

            # Update quick phrase buttons
            for i, btn in enumerate(self.phrase_buttons):
                if i < len(phrases):
                    btn.config(text=phrases[i][:15], state='normal')
                else:
                    btn.config(text="---", state='disabled')

    def send_quick_phrase(self, index):
        """Send a quick phrase to chat"""
        categories = self.asl_phrases.get_categories()
        if self.current_category in categories:
            phrases = categories[self.current_category]
            if index < len(phrases):
                phrase = phrases[index]
                sign = self.asl_phrases.get_word(phrase) or self.asl_phrases.get_sentence(phrase)

                # Add to chat with ASL description
                self.add_chat_message("user", "You (ASL Phrase)",
                                      f"{phrase}\n   🖐️ {sign}")

                # Speak the phrase
                self.tts_engine.say(phrase)
                self.tts_engine.runAndWait()

    # Add search functionality
    def search_phrases(self, keyword):
        """Search for phrases containing keyword"""
        results = self.asl_phrases.search_phrases(keyword)

        if results:
            display_text = f"🔍 Search results for '{keyword}':\n"
            display_text += "─" * 40 + "\n"

            for phrase, sign, ptype in results:
                emoji = "📝" if ptype == "word" else "💬" if ptype == "sentence" else "♿"
                display_text += f"{emoji} {phrase}: {sign}\n"

            self.phrases_display.delete('1.0', tk.END)
            self.phrases_display.insert('1.0', display_text)
        else:
            self.phrases_display.delete('1.0', tk.END)
            self.phrases_display.insert('1.0', f"❌ No phrases found for '{keyword}'")
    def toggle_auto_add(self):
        self.auto_add_enabled = self.auto_add_var.get()
        if self.auto_add_enabled:
            self.add_chat_message("system", "⚙️ Auto-Add", "Letters will be automatically added after 3 seconds")
        else:
            self.add_chat_message("system", "⚙️ Auto-Add", "Manual mode - click ADD button to add letters")
            self.auto_add_indicator.config(text="")  # Hide timer

    def toggle_auto_responses(self):
        self.auto_response_enabled = self.auto_response_var.get()
        status = "enabled" if self.auto_response_enabled else "disabled"
        self.add_chat_message("system", "⚙️ Auto-Responses", f"Auto-responses {status}")

    def setup_phrase_ui(self):
        """Add phrase detection UI elements"""

        # Phrase detection status
        phrase_status_frame = tk.Frame(self.left_panel, bg='#1e1e1e')
        phrase_status_frame.pack(fill='x', pady=(5, 0))

        self.phrase_status_label = tk.Label(phrase_status_frame,
                                            text="🔍 Detecting phrases...",
                                            font=('Arial', 9), fg='#ffd700',
                                            bg='#1e1e1e')
        self.phrase_status_label.pack(side='left')

        # Current phrase being typed
        self.current_phrase_label = tk.Label(phrase_status_frame,
                                             text="",
                                             font=('Arial', 9, 'bold'),
                                             fg='#00ff88', bg='#1e1e1e')
        self.current_phrase_label.pack(side='right')

        # Phrase suggestions frame
        phrase_sugg_frame = tk.Frame(self.left_panel, bg='#1e1e1e')
        phrase_sugg_frame.pack(fill='x', pady=(5, 0))

        tk.Label(phrase_sugg_frame, text="💡 Phrase Suggestions:",
                 font=('Arial', 9, 'bold'), fg='#ffd700',
                 bg='#1e1e1e').pack(anchor='w')

        # Create phrase suggestion buttons (4 buttons)
        phrase_btn_frame = tk.Frame(phrase_sugg_frame, bg='#1e1e1e')
        phrase_btn_frame.pack(fill='x', pady=2)

        self.phrase_sugg_buttons = []
        for i in range(4):
            btn = tk.Button(phrase_btn_frame, text="", font=('Arial', 8),
                            bg='#6f42c1', fg='white', width=15,
                            command=lambda idx=i: self.use_phrase_suggestion(idx))
            btn.grid(row=0, column=i, padx=1)
            self.phrase_sugg_buttons.append(btn)

    def update_phrase_display(self):
        """Update phrase detection display"""
        # Get current phrase buffer from heuristics
        current_phrase = self.heuristics.current_phrase_buffer

        if current_phrase:
            self.current_phrase_label.config(text=f"Typing: {current_phrase}")

            # Get phrase suggestions
            suggestions = self.heuristics.get_phrase_suggestions()

            # Update suggestion buttons
            for i, btn in enumerate(self.phrase_sugg_buttons):
                if i < len(suggestions):
                    btn.config(text=suggestions[i]['text'][:12],
                               state='normal',
                               bg='#6f42c1')
                else:
                    btn.config(text="---", state='disabled', bg='#495057')
        else:
            self.current_phrase_label.config(text="")
            for btn in self.phrase_sugg_buttons:
                btn.config(text="---", state='disabled', bg='#495057')

        # Check for detected phrase
        if self.heuristics.last_detected_phrase:
            phrase = self.heuristics.last_detected_phrase
            self.phrase_status_label.config(
                text=f"🎯 Phrase: {phrase['text']} ({int(phrase['confidence'] * 100)}%)",
                fg='#00ff88'
            )
            self.window.after(3000, self.reset_phrase_status)  # Reset after 3 seconds

    def reset_phrase_status(self):
        """Reset phrase status label"""
        self.phrase_status_label.config(text="🔍 Detecting phrases...", fg='#ffd700')
        self.heuristics.last_detected_phrase = None

    def use_phrase_suggestion(self, index):
        """Use a phrase suggestion"""
        suggestions = self.heuristics.get_phrase_suggestions()
        if index < len(suggestions):
            phrase = suggestions[index]['text']

            # Add to text buffer
            self.current_text += phrase + " "
            self.update_text_display()
            self.heuristics.add_to_buffer(phrase + " ")

            # Show ASL description
            self.add_chat_message("system", "📖 ASL Guide",
                                  f"Phrase: {phrase}\n   🖐️ {suggestions[index]['asl']}")

    # Call update_phrase_display in video_loop

    def video_loop(self):
        try:
            ret, frame = self.cap.read()
            if ret:
                frame = cv2.flip(frame, 1)

                # Smaller display size for better performance
                display_height = 240
                height, width = frame.shape[:2]
                aspect_ratio = width / height
                display_width = int(display_height * aspect_ratio)

                # Resize frame for display - smaller for better performance
                display_frame = cv2.resize(frame, (display_width, display_height))

                # Detect hands on the display frame
                hands, frame_with_hands = self.detector.findHands(display_frame, draw=True, flipType=False)

                # Convert to RGB for display
                rgb_frame = cv2.cvtColor(frame_with_hands, cv2.COLOR_BGR2RGB)
                img = Image.fromarray(rgb_frame)
                imgtk = ImageTk.PhotoImage(image=img)
                self.camera_label.imgtk = imgtk
                self.camera_label.configure(image=imgtk)

                hand_detected = bool(hands)
                if hand_detected:
                    hand = hands[0]
                    landmarks = hand["lmList"]
                    white_bg = np.ones((400, 400, 3), dtype=np.uint8) * 255
                    prediction = self.heuristics.predict(white_bg, landmarks)

                    self.pred_label.config(text=prediction, fg='#00ff88')

                    # Handle auto-add functionality
                    self.handle_auto_add_detection(prediction)

                    suggestions = self.heuristics.get_suggestions()
                    self.update_suggestions_display(suggestions)
                    self.last_hand_detected = True
                else:
                    self.handle_no_hand_detected()
                    if self.last_hand_detected:
                        suggestions = self.heuristics.get_suggestions()
                        self.update_suggestions_display(suggestions)
                    self.last_hand_detected = False
                self.update_phrase_display()
        except Exception as e:
            print(f"Video loop error: {e}")
            self.status_label.config(text=f"❌ Camera Error", fg='#dc3545')

        finally:
            if self.window.winfo_exists():
                self.window.after(40, self.video_loop)

    def handle_auto_add_detection(self, current_symbol):
        """Handle automatic letter addition after 3 seconds of continuous detection"""
        current_time = time.time()

        # Check if this is a valid letter symbol (not special commands)
        valid_letter = (current_symbol and
                        current_symbol not in ["SHOW HAND", "?", " ", "next", "Backspace", ""])

        if valid_letter:
            if current_symbol == self.last_symbol:
                # Same symbol continues to be detected
                elapsed_time = current_time - self.symbol_start_time

                if self.auto_add_enabled:
                    # Update countdown indicator
                    time_remaining = max(0, self.symbol_detection_threshold - elapsed_time)
                    if time_remaining > 0:
                        self.auto_add_indicator.config(text=f"⏱️{time_remaining:.1f}s")
                        self.status_label.config(
                            text=f"🟢 Detected: {current_symbol} - Auto-add in {time_remaining:.1f}s", fg='#00ff88')
                    else:
                        self.auto_add_indicator.config(text="✅")
                        self.status_label.config(text=f"🟢 Added: {current_symbol}", fg='#00ff88')

                    # Auto-add after threshold
                    if elapsed_time >= self.symbol_detection_threshold:
                        self.auto_add_letter(current_symbol)
                        self.symbol_start_time = current_time  # Reset timer
            else:
                # New symbol detected
                self.last_symbol = current_symbol
                self.symbol_start_time = current_time
                self.auto_add_indicator.config(text="⏱️3.0s")
                self.status_label.config(text=f"🟢 Detected: {current_symbol} - Auto-add in 3.0s", fg='#00ff88')
        else:
            # Invalid symbol or no hand
            self.last_symbol = ""
            self.auto_add_indicator.config(text="")
            self.status_label.config(text=f"🟢 Detected: {current_symbol}", fg='#00ff88')

    def auto_add_letter(self, symbol):
        """Automatically add the detected letter to the text"""
        if (symbol and symbol not in ["SHOW HAND", "?", " ", "next", "Backspace"]):
            self.current_text += symbol
            self.update_text_display()
            self.heuristics.add_to_buffer(symbol)
            suggestions = self.heuristics.get_suggestions()
            self.update_suggestions_display(suggestions)

            # Provide visual feedback
            self.add_chat_message("system", "🤖 Auto-Added", f"Letter '{symbol}' added automatically")

    def handle_no_hand_detected(self):
        self.pred_label.config(text="SHOW HAND", fg='#ff6b6b')
        self.status_label.config(text="🔴 Show hand to camera", fg='#ff6b6b')
        self.last_symbol = ""
        self.auto_add_indicator.config(text="")  # Hide timer

    def add_letter(self):
        current_symbol = self.pred_label.cget("text")
        if (current_symbol and
                current_symbol not in ["SHOW HAND", "?", " ", "next", "Backspace"]):
            self.current_text += current_symbol
            self.update_text_display()
            self.heuristics.add_to_buffer(current_symbol)
            suggestions = self.heuristics.get_suggestions()
            self.update_suggestions_display(suggestions)

    def add_space(self):
        self.current_text += " "
        self.update_text_display()
        self.heuristics.add_to_buffer(" ")
        suggestions = self.heuristics.get_suggestions()
        self.update_suggestions_display(suggestions)

    def clear_text(self):
        self.current_text = ""
        self.update_text_display()
        self.heuristics.clear_buffer()
        self.update_suggestions_display([" ", " ", " ", " ", " ", " ", " ", " "])

    def speak_text(self):
        if self.current_text.strip():
            self.tts_engine.say(self.current_text)
            self.tts_engine.runAndWait()

    def send_message(self):
        if not self.current_text.strip():
            messagebox.showwarning("Empty Message", "Please type a message using sign language first!")
            return

        # Add message to chat
        self.add_chat_message("user", "You (Sign Language)", self.current_text)

        # Speak the message
        self.speak_text()

        # Clear input for next message
        self.clear_text()

        # Only simulate partner response if auto-responses are enabled
        if self.auto_response_enabled:
            self.window.after(2000, self.simulate_partner_response)

    def simulate_partner_response(self):
        """Simulate a partner response only if auto-responses are enabled"""
        if not self.auto_response_enabled:
            return

        responses = [
            "That's great! I understood your sign language.",
            "Interesting! Can you tell me more?",
            "I see what you're saying through sign language.",
            "Thank you for communicating with me!",
            "This is amazing technology!",
            "I'm learning sign language too!"
        ]

        response = random.choice(responses)
        self.add_chat_message("partner", "Partner (Auto)", response)

        # Speak the partner's response
        self.tts_engine.say(response)
        self.tts_engine.runAndWait()

    def voice_input(self):
        def listen_thread():
            self.add_chat_message("system", "🎤 Listening...", "Speak now...")
            try:
                with self.microphone as source:
                    self.recognizer.adjust_for_ambient_noise(source, duration=1)
                    audio = self.recognizer.listen(source, timeout=5)

                command = self.recognizer.recognize_google(audio)
                self.window.after(0, lambda: self.process_voice_input(command))
            except sr.WaitTimeoutError:
                self.window.after(0, lambda: self.add_chat_message("system", "❌ Timeout", "No speech detected"))
            except sr.UnknownValueError:
                self.window.after(0,
                                  lambda: self.add_chat_message("system", "❌ Unknown", "Could not understand speech"))
            except Exception as e:
                self.window.after(0,
                                  lambda: self.add_chat_message("system", "❌ Error", f"Voice input failed: {str(e)}"))

        thread = threading.Thread(target=listen_thread)
        thread.daemon = True
        thread.start()

    def process_voice_input(self, command):
        self.current_text = command
        self.update_text_display()
        self.heuristics.set_text_buffer(command)
        suggestions = self.heuristics.get_suggestions()
        self.update_suggestions_display(suggestions)
        self.add_chat_message("user", "You (Voice)", command)

    def send_partner_message(self):
        message = self.partner_input.get().strip()
        if not message:
            return

        self.partner_input.delete(0, tk.END)
        self.add_chat_message("partner", "Partner", message)

        # Speak the partner's message
        self.tts_engine.say(message)
        self.tts_engine.runAndWait()

    def speak_partner_message(self):
        def listen_thread():
            self.add_chat_message("system", "🎤 Partner Listening...", "Partner speak now...")
            try:
                with self.microphone as source:
                    self.recognizer.adjust_for_ambient_noise(source, duration=1)
                    audio = self.recognizer.listen(source, timeout=5)

                command = self.recognizer.recognize_google(audio)
                self.window.after(0, lambda: self.process_partner_voice(command))
            except sr.WaitTimeoutError:
                self.window.after(0, lambda: self.add_chat_message("system", "❌ Timeout", "No speech detected"))
            except sr.UnknownValueError:
                self.window.after(0,
                                  lambda: self.add_chat_message("system", "❌ Unknown", "Could not understand speech"))
            except Exception as e:
                self.window.after(0,
                                  lambda: self.add_chat_message("system", "❌ Error", f"Voice input failed: {str(e)}"))

        thread = threading.Thread(target=listen_thread)
        thread.daemon = True
        thread.start()

    def process_partner_voice(self, command):
        self.add_chat_message("partner", "Partner (Voice)", command)

        # Speak the partner's message
        self.tts_engine.say(command)
        self.tts_engine.runAndWait()

    def send_quick_response(self, response):
        self.add_chat_message("partner", "Partner", response)

        # Speak the quick response
        self.tts_engine.say(response)
        self.tts_engine.runAndWait()

    def use_suggestion(self, index):
        suggestions = self.heuristics.get_suggestions()
        if index < len(suggestions) and suggestions[index].strip():
            selected_word = suggestions[index]
            words = self.current_text.strip().split()
            if words:
                words[-1] = selected_word
                self.current_text = " ".join(words) + " "
            else:
                self.current_text = selected_word + " "
            self.update_text_display()
            self.heuristics.set_text_buffer(self.current_text)
            new_suggestions = self.heuristics.get_suggestions()
            self.update_suggestions_display(new_suggestions)

    def update_suggestions_display(self, suggestions):
        for i, btn in enumerate(self.sugg_buttons):
            btn.config(text=suggestions[i] if i < len(suggestions) else " ")

    def update_text_display(self):
        self.text_display.delete('1.0', tk.END)
        self.text_display.insert('1.0', self.current_text)

    def add_chat_message(self, sender_type, sender, message):
        timestamp = datetime.datetime.now().strftime("%H:%M:%S")

        # Add timestamp
        self.chat_display.insert(tk.END, f"[{timestamp}] ", "timestamp")

        # Add sender and message
        self.chat_display.insert(tk.END, f"{sender}: ", sender_type)
        self.chat_display.insert(tk.END, f"{message}\n\n")

        # Auto-scroll to bottom
        self.chat_display.see(tk.END)

        # Store in chat history
        self.chat_history.append({
            'timestamp': timestamp,
            'sender': sender,
            'message': message,
            'type': sender_type
        })

    def on_close(self):
        if hasattr(self, 'cap'):
            self.cap.release()
        self.window.destroy()