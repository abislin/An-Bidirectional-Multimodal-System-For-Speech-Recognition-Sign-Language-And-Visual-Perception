import tkinter as tk
from tkinter import scrolledtext
import cv2
import numpy as np
from PIL import Image, ImageTk

from .object_detector import AdvancedObjectDetector

class ObjectDetectionWindow:
    def __init__(self, parent):
        self.window = tk.Toplevel(parent)
        self.window.title("Advanced Object Detection")
        self.window.geometry("1000x900")
        self.window.configure(bg='#1e1e1e')
        self.window.protocol("WM_DELETE_WINDOW", self.on_close)

        self.object_detector = AdvancedObjectDetector()
        self.detection_enabled = False
        self.current_detections = []

        # Initialize camera
        self.cap = cv2.VideoCapture(0)
        if not self.cap.isOpened():
            self.cap = cv2.VideoCapture(1)

        self.setup_ui()
        self.video_loop()

    def setup_ui(self):
        # Main container
        main_frame = tk.Frame(self.window, bg='#1e1e1e')
        main_frame.pack(fill='both', expand=True, padx=20, pady=20)

        # Header
        header_frame = tk.Frame(main_frame, bg='#1e1e1e')
        header_frame.pack(fill='x', pady=(0, 20))

        tk.Label(header_frame, text="🔍 ADVANCED OBJECT DETECTION",
                 font=('Arial', 16, 'bold'), fg='#00b4d8', bg='#1e1e1e').pack()

        # Control panel
        control_frame = tk.Frame(main_frame, bg='#2d2d2d', relief='raised', bd=2)
        control_frame.pack(fill='x', pady=(0, 20))

        self.toggle_btn = tk.Button(control_frame, text="🟢 START DETECTION",
                                    font=('Arial', 12, 'bold'), bg='#28a745', fg='white',
                                    command=self.toggle_detection, width=20, height=2)
        self.toggle_btn.pack(pady=15)

        # Camera feed - Made larger for full visibility
        camera_frame = tk.Frame(main_frame, bg='#2d2d2d', relief='raised', bd=2)
        camera_frame.pack(fill='both', expand=True, pady=(0, 20))

        self.camera_label = tk.Label(camera_frame, bg='black')
        self.camera_label.pack(pady=10, padx=10, fill='both', expand=True)

        # Results display
        results_frame = tk.Frame(main_frame, bg='#1e1e1e')
        results_frame.pack(fill='both', expand=True)

        tk.Label(results_frame, text="Detection Results:", font=('Arial', 12, 'bold'),
                 fg='white', bg='#1e1e1e').pack(anchor='w')

        self.results_text = scrolledtext.ScrolledText(results_frame, height=12, font=('Arial', 10),
                                                      bg='#2d2d2d', fg='white', relief='sunken', bd=2)
        self.results_text.pack(fill='both', expand=True, pady=5)

        # Status bar
        self.status_label = tk.Label(main_frame, text="🔴 Detection Stopped",
                                     font=('Arial', 10), fg='#ff6b6b', bg='#1e1e1e')
        self.status_label.pack(fill='x', pady=(10, 0))

    def toggle_detection(self):
        self.detection_enabled = not self.detection_enabled

        if self.detection_enabled:
            self.toggle_btn.config(text="🔴 STOP DETECTION", bg='#dc3545')
            self.status_label.config(text="🟢 Detection Running - Analyzing objects...", fg='#00ff88')
            self.add_to_results("🟢 Object Detection Started\n")
        else:
            self.toggle_btn.config(text="🟢 START DETECTION", bg='#28a745')
            self.status_label.config(text="🔴 Detection Stopped", fg='#ff6b6b')
            self.add_to_results("🔴 Object Detection Stopped\n")

    def video_loop(self):
        try:
            ret, frame = self.cap.read()
            if ret:
                frame = cv2.flip(frame, 1)

                # Get original frame dimensions
                height, width = frame.shape[:2]

                # Smaller display size for better performance
                display_height = 300
                aspect_ratio = width / height
                display_width = int(display_height * aspect_ratio)

                if self.detection_enabled:
                    detections = self.object_detector.detect_objects_advanced(frame)
                    self.current_detections = detections
                    frame_with_detections = self.object_detector.draw_detections(frame.copy(), detections)

                    # Resize for display
                    display_frame = cv2.resize(frame_with_detections, (display_width, display_height))

                    # Update results display
                    if detections:
                        self.results_text.delete('1.0', tk.END)

                        # Count objects by type
                        person_count = sum(1 for d in detections if d['type'] == 'person')
                        object_count = sum(1 for d in detections if d['type'] == 'object')

                        self.add_to_results(f"📊 SUMMARY:\n")
                        self.add_to_results(f"   👥 Persons: {person_count}\n")
                        self.add_to_results(f"   📦 Objects: {object_count}\n")
                        self.add_to_results("─" * 40 + "\n\n")

                        self.add_to_results("🔍 DETAILED:\n")
                        for detection in detections:
                            if detection['type'] == 'person':
                                result_text = f"👤 PERSON\n"
                                result_text += f"   📏 {detection['distance']:.1f}m\n"
                                result_text += f"   🎯 {detection['confidence']:.1%}\n"
                                result_text += f"   👤 {detection['gender']}\n"
                                result_text += f"   😊 {detection['emotion']}\n"
                            else:
                                result_text = f"{detection['display_label']}\n"
                                result_text += f"   📏 {detection['distance']:.1f}m\n"
                                result_text += f"   🎯 {detection['confidence']:.1%}\n"

                            result_text += "─" * 35 + "\n"
                            self.add_to_results(result_text)
                else:
                    # Resize original frame
                    display_frame = cv2.resize(frame, (display_width, display_height))

                # Display camera feed
                rgb_frame = cv2.cvtColor(display_frame, cv2.COLOR_BGR2RGB)
                img = Image.fromarray(rgb_frame)
                imgtk = ImageTk.PhotoImage(image=img)
                self.camera_label.imgtk = imgtk
                self.camera_label.configure(image=imgtk)

        except Exception as e:
            print(f"Object detection error: {e}")
            self.status_label.config(text=f"❌ Error: {str(e)}", fg='#dc3545')

        finally:
            if self.window.winfo_exists():
                self.window.after(50, self.video_loop)

    def add_to_results(self, text):
        self.results_text.insert(tk.END, text)
        self.results_text.see(tk.END)

    def on_close(self):
        if hasattr(self, 'cap'):
            self.cap.release()
        self.window.destroy()