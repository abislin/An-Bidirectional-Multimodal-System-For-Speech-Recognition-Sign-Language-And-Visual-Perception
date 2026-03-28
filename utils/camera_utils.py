import cv2
import numpy as np


class CameraUtils:
    @staticmethod
    def initialize_camera(camera_index=0):
        """Initialize camera with error handling"""
        cap = cv2.VideoCapture(camera_index)
        if not cap.isOpened():
            # Try alternative camera index
            cap = cv2.VideoCapture(1)
        return cap

    @staticmethod
    def resize_frame(frame, target_height=400):
        """Resize frame while maintaining aspect ratio"""
        if frame is None:
            return None

        height, width = frame.shape[:2]
        aspect_ratio = width / height
        target_width = int(target_height * aspect_ratio)
        return cv2.resize(frame, (target_width, target_height))

    @staticmethod
    def draw_landmarks(frame, landmarks, connections=None):
        """Draw hand landmarks on frame"""
        if landmarks is None:
            return frame

        for landmark in landmarks:
            x, y = int(landmark[0]), int(landmark[1])
            cv2.circle(frame, (x, y), 5, (0, 255, 0), -1)

        return frame