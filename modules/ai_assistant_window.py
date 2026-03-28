import tkinter as tk
from tkinter import scrolledtext, ttk
import threading
import re
import datetime

from .ai_assistant import AIAssistant

class AIAssistantWindow:
    def __init__(self, parent):
        self.window = tk.Toplevel(parent)
        self.window.title("Enhanced AI Digital Assistant")
        self.window.geometry("1000x800")
        self.window.configure(bg='#1e1e1e')
        self.window.protocol("WM_DELETE_WINDOW", self.on_close)

        self.assistant = AIAssistant()
        self.setup_ui()
        self.animation_index = 0
        self.animate_responses = True

    def setup_ui(self):
        # Main container
        main_frame = tk.Frame(self.window, bg='#1e1e1e')
        main_frame.pack(fill='both', expand=True, padx=20, pady=20)

        # Header
        header_frame = tk.Frame(main_frame, bg='#1e1e1e')
        header_frame.pack(fill='x', pady=(0, 20))

        tk.Label(header_frame, text="🤖 ENHANCED AI DIGITAL ASSISTANT",
                 font=('Arial', 16, 'bold'), fg='#ff6b6b', bg='#1e1e1e').pack()

        # Quick actions with enhanced commands
        quick_frame = tk.Frame(main_frame, bg='#1e1e1e')
        quick_frame.pack(fill='x', pady=(0, 20))

        quick_actions = [
            ("🌤️ WEATHER", self.ask_weather),
            ("⏰ TIME", self.ask_time),
            ("📚 WIKIPEDIA", self.ask_wikipedia),
            ("🎭 JOKE", self.tell_joke),
            ("🧮 CALCULATE", self.open_calculator),
            ("🔒 LOCK SCREEN", self.lock_screen),
            ("📸 SCREENSHOT", self.capture_screenshot),
            ("🎵 YOUTUBE", self.open_youtube),
            ("🔇 STOP", self.stop_speaking),
            ("📜 HISTORY", self.show_history)
        ]

        quick_btn_frame = tk.Frame(quick_frame, bg='#1e1e1e')
        quick_btn_frame.pack(pady=10)

        for i, (text, command) in enumerate(quick_actions):
            btn = tk.Button(quick_btn_frame, text=text, font=('Arial', 9, 'bold'),
                            bg='#495057', fg='white', width=12, height=1,
                            command=command)
            btn.grid(row=i // 5, column=i % 5, padx=2, pady=2)

        # Query input with enhanced options
        input_frame = tk.Frame(main_frame, bg='#1e1e1e')
        input_frame.pack(fill='x', pady=(0, 20))

        # Input label
        tk.Label(input_frame, text="Enter your command:", font=('Arial', 11, 'bold'),
                 fg='white', bg='#1e1e1e').pack(anchor='w', pady=(0, 5))

        input_subframe = tk.Frame(input_frame, bg='#1e1e1e')
        input_subframe.pack(fill='x')

        self.query_entry = tk.Entry(input_subframe, font=('Arial', 12), width=50)
        self.query_entry.pack(side='left', fill='x', expand=True, padx=(0, 10))
        self.query_entry.bind('<Return>', lambda e: self.process_assistant_query())

        # Button frame
        btn_subframe = tk.Frame(input_subframe, bg='#1e1e1e')
        btn_subframe.pack(side='right')

        tk.Button(btn_subframe, text="ASK", font=('Arial', 10, 'bold'),
                  bg='#007bff', fg='white', width=8,
                  command=self.process_assistant_query).pack(side='left', padx=(0, 5))

        tk.Button(btn_subframe, text="🎤 VOICE", font=('Arial', 10, 'bold'),
                  bg='#6f42c1', fg='white', width=8,
                  command=self.voice_input).pack(side='left', padx=(0, 5))

        tk.Button(btn_subframe, text="📝 TEXT", font=('Arial', 10, 'bold'),
                  bg='#28a745', fg='white', width=8,
                  command=self.text_input).pack(side='left')

        # Response area with animation support
        response_frame = tk.Frame(main_frame, bg='#1e1e1e')
        response_frame.pack(fill='both', expand=True)

        # Response header
        resp_header_frame = tk.Frame(response_frame, bg='#1e1e1e')
        resp_header_frame.pack(fill='x', pady=(0, 5))

        tk.Label(resp_header_frame, text="Conversation:", font=('Arial', 12, 'bold'),
                 fg='white', bg='#1e1e1e').pack(side='left')

        # Clear button
        tk.Button(resp_header_frame, text="🗑️ Clear", font=('Arial', 9),
                  bg='#dc3545', fg='white', width=8,
                  command=self.clear_conversation).pack(side='right')

        self.response_text = scrolledtext.ScrolledText(response_frame, height=15, font=('Arial', 10),
                                                       bg='#2d2d2d', fg='white', relief='sunken', bd=2)
        self.response_text.pack(fill='both', expand=True, pady=5)

        # Configure tags for animations
        self.response_text.tag_configure("user", foreground="#00ff88", font=('Arial', 10, 'bold'))
        self.response_text.tag_configure("assistant", foreground="#00b4d8", font=('Arial', 10))
        self.response_text.tag_configure("thinking", foreground="#ff6b6b", font=('Arial', 9, 'italic'))
        self.response_text.tag_configure("error", foreground="#dc3545", font=('Arial', 9))
        self.response_text.tag_configure("system", foreground="#6c757d", font=('Arial', 8))

        # Animation control and status
        bottom_frame = tk.Frame(main_frame, bg='#1e1e1e')
        bottom_frame.pack(fill='x', pady=(10, 0))

        # Animation toggle
        self.anim_var = tk.BooleanVar(value=True)
        tk.Checkbutton(bottom_frame, text="Enable Animations",
                       variable=self.anim_var, font=('Arial', 9),
                       fg='white', bg='#1e1e1e', selectcolor='#2d2d2d',
                       command=self.toggle_animations).pack(side='left')

        # Status bar
        self.status_label = tk.Label(bottom_frame, text="🟢 Assistant Ready - Enhanced Mode",
                                     font=('Arial', 10), fg='#00ff88', bg='#1e1e1e')
        self.status_label.pack(side='right')

        # Add welcome message
        self.add_to_response("🤖 Enhanced AI Assistant Started", "system")
        self.add_to_response("💡 New Features: Jokes, Calculations, Screen Lock, YouTube, Screenshots, System Control", "system")

    def toggle_animations(self):
        self.animate_responses = self.anim_var.get()
        status = "enabled" if self.animate_responses else "disabled"
        self.add_to_response(f"⚙️ Animations {status}", "system")

    def stop_speaking(self):
        self.assistant.stop_speaking()
        self.add_to_response("🔇 Speech stopped", "system")

    def clear_conversation(self):
        self.response_text.delete('1.0', tk.END)
        self.add_to_response("🗑️ Conversation cleared", "system")

    def process_assistant_query(self):
        query = self.query_entry.get().strip()
        if not query:
            return

        self.query_entry.delete(0, tk.END)
        self.add_to_response(f"👤 You: {query}", "user")

        # Show thinking animation
        if self.animate_responses:
            self.animate_thinking()

        # Process query in thread
        def process_thread():
            response = self.assistant.process_query(query)
            self.window.after(0, lambda: self.show_response(response))

        thread = threading.Thread(target=process_thread)
        thread.daemon = True
        thread.start()

    def animate_thinking(self):
        """Show thinking animation"""
        dots = ["🤔 Thinking", "🤔 Thinking.", "🤔 Thinking..", "🤔 Thinking..."]
        self.status_label.config(text=dots[self.animation_index % 4], fg='#ff6b6b')
        self.animation_index += 1
        if hasattr(self, 'thinking_animation'):
            self.window.after(500, self.animate_thinking)

    def show_response(self, response):
        """Show response with animation"""
        if hasattr(self, 'thinking_animation'):
            self.window.after_cancel(self.thinking_animation)

        self.status_label.config(text="🟢 Assistant Ready", fg='#00ff88')

        if self.animate_responses:
            self.animate_text_response(response)
        else:
            self.add_to_response(f"🤖 Assistant: {response}", "assistant")

        # Speak the response
        self.assistant.speak(response)

    def animate_text_response(self, text):
        """Animate text typing effect"""
        self.response_text.insert(tk.END, "🤖 Assistant: ", "assistant")

        def type_text(index=0):
            if index < len(text):
                char = text[index]
                self.response_text.insert(tk.END, char, "assistant")
                self.response_text.see(tk.END)
                self.window.after(30, type_text, index + 1)
            else:
                self.response_text.insert(tk.END, "\n\n", "assistant")
                self.response_text.see(tk.END)

        type_text()

    def voice_input(self):
        def listen_thread():
            self.add_to_response("🎤 Listening...", "thinking")
            query = self.assistant.listen()
            if query:
                self.window.after(0, lambda: self.query_entry.insert(0, query))
                self.window.after(0, lambda: self.add_to_response(f"👤 Voice: {query}", "user"))

        thread = threading.Thread(target=listen_thread)
        thread.daemon = True
        thread.start()

    def text_input(self):
        def input_thread():
            query = self.assistant.text_input()
            if query:
                self.window.after(0, lambda: self.query_entry.insert(0, query))
                self.window.after(0, lambda: self.add_to_response(f"👤 Text: {query}", "user"))

        thread = threading.Thread(target=input_thread)
        thread.daemon = True
        thread.start()

    # === ENHANCED QUICK COMMANDS ===

    def ask_weather(self):
        self.query_entry.delete(0, tk.END)
        self.query_entry.insert(0, "weather in Mumbai")
        self.process_assistant_query()

    def ask_time(self):
        self.query_entry.delete(0, tk.END)
        self.query_entry.insert(0, "current time")
        self.process_assistant_query()

    def ask_wikipedia(self):
        self.query_entry.delete(0, tk.END)
        self.query_entry.insert(0, "Wikipedia artificial intelligence")
        self.process_assistant_query()

    def tell_joke(self):
        self.query_entry.delete(0, tk.END)
        self.query_entry.insert(0, "tell me a joke")
        self.process_assistant_query()

    def open_calculator(self):
        self.query_entry.delete(0, tk.END)
        self.query_entry.insert(0, "calculate 15 * 20")
        self.process_assistant_query()

    def lock_screen(self):
        self.query_entry.delete(0, tk.END)
        self.query_entry.insert(0, "lock screen")
        self.process_assistant_query()

    def capture_screenshot(self):
        self.query_entry.delete(0, tk.END)
        self.query_entry.insert(0, "take screenshot")
        self.process_assistant_query()

    def open_youtube(self):
        self.query_entry.delete(0, tk.END)
        self.query_entry.insert(0, "play music on youtube")
        self.process_assistant_query()

    def show_history(self):
        history = self.assistant.get_command_history()
        if history:
            self.add_to_response("📜 Command History:", "system")
            for i, cmd in enumerate(history[-10:], 1):
                self.add_to_response(f"  {i}. {cmd}", "system")
        else:
            self.add_to_response("📜 No command history yet", "system")

    def ask_about(self):
        about_text = """
🤖 ENHANCED AI ASSISTANT FEATURES:

• Real-time Sign Language Recognition
• Advanced Object Detection with emotion analysis
• Voice Commands with stop functionality
• Text-based input support
• Weather Information & Time/Date
• Wikipedia Integration
• YouTube Playback
• Mathematical Calculations
• Joke Telling
• System Control (Lock screen, sleep)
• Application Launcher
• Screenshot Capture
• Command History
• Animated Responses
• Desktop Control
        """
        if self.animate_responses:
            self.animate_text_response(about_text.strip())
        else:
            self.add_to_response(f"🤖 Assistant: {about_text.strip()}", "assistant")

    def add_to_response(self, text, tag="normal"):
        self.response_text.insert(tk.END, text + "\n", tag)
        self.response_text.see(tk.END)

    def on_close(self):
        self.assistant.stop_speaking()
        self.window.destroy()