import tkinter as tk
import traceback
import numpy as np
from keras.models import load_model

# Suppress wikipedia warnings
from utils.wikipedia_fix import suppress_wikipedia_warnings
suppress_wikipedia_warnings()

from modules.sign_language_window import SignLanguageWindow
from modules.object_detection_window  import ObjectDetectionWindow
from modules.ai_assistant_window import AIAssistantWindow


class EnhancedASLTranslator:
    def __init__(self, model):
        print("🚀 INITIALIZING ENHANCED ASL TRANSLATOR WITH ALL FEATURES...")
        self.model = model
        self.root = tk.Tk()
        self.root.title("AI-Powered Sign Language Assistant")
        self.root.geometry("1000x700")
        self.root.configure(bg='#1e1e1e')

        self.sign_language_window = None
        self.object_detection_window = None
        self.assistant_window = None

        self.setup_main_ui()

    def setup_main_ui(self):
        main_container = tk.Frame(self.root, bg='#1e1e1e')
        main_container.pack(fill='both', expand=True, padx=30, pady=30)

        header_frame = tk.Frame(main_container, bg='#1e1e1e')
        header_frame.pack(fill='x', pady=(0, 40))

        title_label = tk.Label(header_frame,
                               text="AI SIGN LANGUAGE ASSISTANT",
                               font=('Arial', 28, 'bold'),
                               fg='#00ff88',
                               bg='#1e1e1e')
        title_label.pack(pady=(20, 10))

        subtitle_label = tk.Label(header_frame,
                                  text="Advanced Communication & Object Detection Platform",
                                  font=('Arial', 14),
                                  fg='#cccccc',
                                  bg='#1e1e1e')
        subtitle_label.pack(pady=(0, 20))

        cards_frame = tk.Frame(main_container, bg='#1e1e1e')
        cards_frame.pack(fill='both', expand=True)

        left_card = self.create_feature_card(
            cards_frame,
            "✋ SIGN LANGUAGE",
            "Real-time ASL recognition with 1000+ word dictionary and 8 word suggestions",
            "#00ff88",
            self.open_sign_language
        )
        left_card.pack(side='left', fill='both', expand=True, padx=(0, 10))

        middle_card = self.create_feature_card(
            cards_frame,
            "🔍 OBJECT DETECTION",
            "Advanced object detection with gender recognition, emotion analysis, and distance estimation",
            "#00b4d8",
            self.open_object_detection
        )
        middle_card.pack(side='left', fill='both', expand=True, padx=10)

        right_card = self.create_feature_card(
            cards_frame,
            "🤖 AI ASSISTANT",
            "Intelligent assistant with voice commands, animated responses, and stop speaking functionality",
            "#ff6b6b",
            self.open_assistant
        )
        right_card.pack(side='right', fill='both', expand=True, padx=(10, 0))

        footer_frame = tk.Frame(main_container, bg='#1e1e1e')
        footer_frame.pack(fill='x', pady=(40, 0))

        tk.Label(footer_frame, text="🚀 Powered by AI & Computer Vision - Enhanced Version",
                 font=('Arial', 10), fg='#666666', bg='#1e1e1e').pack()

    def create_feature_card(self, parent, title, description, color, command):
        card = tk.Frame(parent, bg='#2d2d2d', relief='raised', bd=2)
        content_frame = tk.Frame(card, bg='#2d2d2d')
        content_frame.pack(fill='both', expand=True, padx=25, pady=30)

        title_frame = tk.Frame(content_frame, bg='#2d2d2d')
        title_frame.pack(fill='x', pady=(0, 15))

        tk.Label(title_frame, text=title, font=('Arial', 18, 'bold'),
                 fg=color, bg='#2d2d2d').pack()

        desc_label = tk.Label(content_frame, text=description, font=('Arial', 10),
                              fg='#cccccc', bg='#2d2d2d', wraplength=250, justify='center')
        desc_label.pack(fill='x', pady=(0, 25))

        action_btn = tk.Button(content_frame,
                               text="LAUNCH →",
                               font=('Arial', 12, 'bold'),
                               bg=color,
                               fg='white',
                               width=18,
                               height=2,
                               command=command,
                               relief='flat',
                               cursor='hand2')
        action_btn.pack()

        return card

    def open_sign_language(self):
        if self.sign_language_window is None or not self.sign_language_window.window.winfo_exists():
            self.sign_language_window = SignLanguageWindow(self.root, self.model)
            self.sign_language_window.window.focus_set()
        else:
            self.sign_language_window.window.focus_set()

    def open_object_detection(self):
        if self.object_detection_window is None or not self.object_detection_window.window.winfo_exists():
            self.object_detection_window = ObjectDetectionWindow(self.root)
            self.object_detection_window.window.focus_set()
        else:
            self.object_detection_window.window.focus_set()

    def open_assistant(self):
        if self.assistant_window is None or not self.assistant_window.window.winfo_exists():
            self.assistant_window = AIAssistantWindow(self.root)
            self.assistant_window.window.focus_set()
        else:
            self.assistant_window.window.focus_set()

    def run(self):
        try:
            self.root.mainloop()
        finally:
            self.cleanup()

    def cleanup(self):
        if self.sign_language_window:
            self.sign_language_window.on_close()
        if self.object_detection_window:
            self.object_detection_window.on_close()
        if self.assistant_window:
            self.assistant_window.on_close()
        import cv2
        cv2.destroyAllWindows()

if __name__ == "__main__":
    try:
        print("📦 Loading models...")
        try:
            model = load_model('models/cnn8grps_rad1_model.h5')
            print("✅ Models loaded successfully!")
        except:
            print("⚠️  Using dummy model for demonstration")
            class DummyModel:
                def predict(self, x):
                    return np.random.rand(1, 8)
            model = DummyModel()

        print("🎯 STARTING ENHANCED ASL TRANSLATOR...")
        app = EnhancedASLTranslator(model)
        app.run()

    except Exception as e:
        print(f"❌ Error: {e}")
        traceback.print_exc()