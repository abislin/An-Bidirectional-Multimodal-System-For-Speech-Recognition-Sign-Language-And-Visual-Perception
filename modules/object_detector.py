import cv2
import numpy as np
from collections import deque
import os
from keras.models import load_model


class AdvancedObjectDetector:
    def __init__(self):
        print("🔄 Loading Enhanced Object Detection Models...")
        self.yolo_net = None
        self.classes = []
        self.emotion_net = None
        self.emotion_list = ['Angry', 'Disgust', 'Fear', 'Happy', 'Neutral', 'Sad', 'Surprise']
        self.load_yolo_model()
        self.load_emotion_model()

        self.face_cascade = cv2.CascadeClassifier(
            cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
        )

        self.confidence_threshold = 0.6
        self.nms_threshold = 0.4
        self.detection_history = deque(maxlen=5)

        self.common_objects = {
            'person': '👤 Person', 'cell phone': '📱 Phone', 'laptop': '💻 Laptop',
            'book': '📚 Book', 'cup': '☕ Cup', 'bottle': '🍶 Bottle',
            'chair': '🪑 Chair', 'table': '🛋️ Table', 'car': '🚗 Car',
            'dog': '🐕 Dog', 'cat': '🐈 Cat', 'bird': '🐦 Bird',
            'tv': '📺 TV', 'keyboard': '⌨️ Keyboard', 'mouse': '🖱️ Mouse'
        }

        self.face_cache = {}
        self.cache_timeout = 2.0

    def load_yolo_model(self):
        """Load YOLO object detection model"""
        try:
            possible_configs = ['yolov3-tiny.cfg', 'yolov3.cfg']
            possible_weights = ['yolov3-tiny.weights', 'yolov3.weights']
            coco_names = 'coco.names'

            for config in possible_configs:
                for weights in possible_weights:
                    if os.path.exists(weights) and os.path.exists(config):
                        self.yolo_net = cv2.dnn.readNetFromDarknet(config, weights)
                        self.yolo_net.setPreferableBackend(cv2.dnn.DNN_BACKEND_OPENCV)
                        self.yolo_net.setPreferableTarget(cv2.dnn.DNN_TARGET_CPU)

                        with open(coco_names, 'r') as f:
                            self.classes = [line.strip() for line in f.readlines()]
                        print("✅ YOLO Model loaded successfully!")
                        return

            print("⚠️  YOLO weights/config not found. Using basic detection.")

        except Exception as e:
            print(f"❌ YOLO loading error: {e}")

    def load_emotion_model(self):
        """Load your emotion detection model"""
        try:
            emotion_model_path = 'models/emotion_model.h5'

            if os.path.exists(emotion_model_path):
                self.emotion_net = load_model(emotion_model_path)
                print("✅ Your Emotion Model loaded successfully!")
            else:
                print("⚠️  Emotion model not found at:", emotion_model_path)
                print("Using fallback emotion detection")

        except Exception as e:
            print(f"❌ Emotion model loading error: {e}")
            print("Using fallback emotion detection")

    def estimate_distance(self, object_width, real_width=0.5, focal_length=600):
        """Estimate distance to object using triangle similarity"""
        if object_width == 0:
            return 0
        return (real_width * focal_length) / object_width

    def detect_gender_simple(self, face_roi):
        """Simple gender detection based on facial features"""
        try:
            height, width = face_roi.shape[:2]

            # Simple gender detection based on face proportions
            aspect_ratio = width / height
            if aspect_ratio > 0.85:
                return "Male"
            else:
                return "Female"

        except:
            return "Unknown"

    def detect_emotion_with_model(self, face_roi):
        """Use your emotion detection model for accurate emotion recognition"""
        if self.emotion_net is None:
            return self.detect_emotion_fallback(face_roi)

        try:
            # Preprocess face for emotion detection
            face_gray = cv2.cvtColor(face_roi, cv2.COLOR_BGR2GRAY)
            face_resized = cv2.resize(face_gray, (48, 48))
            face_normalized = face_resized / 255.0
            face_reshaped = face_normalized.reshape(1, 48, 48, 1)

            # Predict emotion
            emotion_preds = self.emotion_net.predict(face_reshaped, verbose=0)
            emotion_idx = emotion_preds[0].argmax()

            if emotion_idx < len(self.emotion_list):
                return self.emotion_list[emotion_idx]
            else:
                return "Unknown"

        except Exception as e:
            print(f"Emotion model error: {e}")
            return self.detect_emotion_fallback(face_roi)

    def detect_emotion_fallback(self, face_roi):
        """Fallback emotion detection when model is not available"""
        try:
            gray_face = cv2.cvtColor(face_roi, cv2.COLOR_BGR2GRAY)
            avg_brightness = np.mean(gray_face)

            # Simple rule-based emotion detection
            if avg_brightness > 160:
                return "Happy"
            elif avg_brightness < 80:
                return "Sad"
            else:
                edges = cv2.Canny(gray_face, 50, 150)
                edge_density = np.sum(edges) / (face_roi.shape[0] * face_roi.shape[1])

                if edge_density > 0.1:
                    return "Surprised"
                else:
                    return "Neutral"

        except:
            return "Unknown"

    def detect_objects_advanced(self, frame):
        """Perform advanced object detection with emotion recognition"""
        detections = []
        height, width = frame.shape[:2]

        # Method 1: YOLO Detection
        if self.yolo_net is not None:
            try:
                # Use smaller input for better performance
                blob = cv2.dnn.blobFromImage(frame, 1 / 255.0, (320, 320),
                                             swapRB=True, crop=False)
                self.yolo_net.setInput(blob)

                layer_names = self.yolo_net.getLayerNames()
                output_layers = [layer_names[i - 1] for i in self.yolo_net.getUnconnectedOutLayers()]
                outputs = self.yolo_net.forward(output_layers)

                boxes, confidences, class_ids = [], [], []

                for output in outputs:
                    for detection in output:
                        scores = detection[5:]
                        class_id = np.argmax(scores)
                        confidence = scores[class_id]

                        if confidence > self.confidence_threshold:
                            center_x = int(detection[0] * width)
                            center_y = int(detection[1] * height)
                            w = int(detection[2] * width)
                            h = int(detection[3] * height)

                            if w > 50 and h > 50:
                                x = int(center_x - w / 2)
                                y = int(center_y - h / 2)

                                boxes.append([x, y, w, h])
                                confidences.append(float(confidence))
                                class_ids.append(class_id)

                # Apply Non-Maximum Suppression
                indices = cv2.dnn.NMSBoxes(boxes, confidences, self.confidence_threshold, self.nms_threshold)

                if len(indices) > 0:
                    for i in indices.flatten():
                        x, y, w, h = boxes[i]
                        class_id = class_ids[i]
                        label = self.classes[class_id] if class_id < len(self.classes) else f"Class_{class_id}"
                        confidence = confidences[i]

                        distance = self.estimate_distance(w)
                        object_emoji = self.common_objects.get(label, '📦')
                        display_label = f"{object_emoji} {label}"

                        detection_info = {
                            'label': label,
                            'display_label': display_label,
                            'confidence': confidence,
                            'bbox': (x, y, w, h),
                            'distance': distance,
                            'gender': 'N/A',
                            'emotion': 'N/A',
                            'type': 'object'
                        }

                        # If person detected, perform face analysis
                        if label == 'person':
                            detection_info['type'] = 'person'
                            person_roi = frame[max(0, y):min(height, y + h),
                                         max(0, x):min(width, x + w)]

                            if person_roi.size > 0:
                                gray_person = cv2.cvtColor(person_roi, cv2.COLOR_BGR2GRAY)
                                faces = self.face_cascade.detectMultiScale(
                                    gray_person, scaleFactor=1.1, minNeighbors=3,
                                    minSize=(40, 40), maxSize=(200, 200)
                                )

                                for (fx, fy, fw, fh) in faces:
                                    if fw > 40 and fh > 40:
                                        face_x, face_y = x + fx, y + fy
                                        face_roi = frame[face_y:face_y + fh, face_x:face_x + fw]

                                        if face_roi.size > 0:
                                            # Use your emotion model for accurate detection
                                            emotion = self.detect_emotion_with_model(face_roi)
                                            gender = self.detect_gender_simple(face_roi)

                                            detection_info.update({
                                                'gender': gender,
                                                'emotion': emotion,
                                                'face_bbox': (face_x, face_y, fw, fh)
                                            })
                                            break

                        detections.append(detection_info)

            except Exception as e:
                print(f"YOLO detection error: {e}")

        # Method 2: Fast face detection only
        if not detections:
            try:
                small_frame = cv2.resize(frame, (320, 240))
                gray = cv2.cvtColor(small_frame, cv2.COLOR_BGR2GRAY)

                faces = self.face_cascade.detectMultiScale(
                    gray, scaleFactor=1.1, minNeighbors=3,
                    minSize=(40, 40), maxSize=(150, 150)
                )

                scale_x = width / 320
                scale_y = height / 240

                for (x, y, w, h) in faces:
                    x, y, w, h = int(x * scale_x), int(y * scale_y), int(w * scale_x), int(h * scale_y)

                    face_roi = frame[y:y + h, x:x + w]

                    if face_roi.size > 0:
                        emotion = self.detect_emotion_with_model(face_roi)
                        gender = self.detect_gender_simple(face_roi)
                        distance = self.estimate_distance(w)

                        detection_info = {
                            'label': 'person',
                            'display_label': '👤 Person',
                            'confidence': 0.8,
                            'bbox': (x, y, w, h),
                            'distance': distance,
                            'gender': gender,
                            'emotion': emotion,
                            'face_bbox': (x, y, w, h),
                            'type': 'person'
                        }
                        detections.append(detection_info)

            except Exception as e:
                print(f"Face detection error: {e}")

        return detections

    def draw_detections(self, frame, detections):
        """Draw detection results on frame"""
        for detection in detections:
            x, y, w, h = detection['bbox']
            label = detection['display_label']
            confidence = detection['confidence']
            distance = detection['distance']
            gender = detection['gender']
            emotion = detection['emotion']
            obj_type = detection['type']

            # Choose color based on type
            if obj_type == 'person':
                color = (0, 255, 0)  # Green for person
            else:
                color = (255, 0, 0)  # Blue for objects

            # Draw bounding box
            cv2.rectangle(frame, (x, y), (x + w, y + h), color, 2)

            # Prepare label text
            label_text = f"{label}"
            info_text = f"Dist: {distance:.1f}m | Conf: {confidence:.2f}"

            if obj_type == 'person':
                if gender != 'N/A':
                    label_text += f" | {gender}"
                if emotion != 'N/A':
                    label_text += f" | {emotion}"

            # Draw label background
            label_size = cv2.getTextSize(label_text, cv2.FONT_HERSHEY_SIMPLEX, 0.5, 2)[0]
            cv2.rectangle(frame, (x, y - label_size[1] - 10),
                          (x + label_size[0], y), color, -1)

            # Draw label text
            cv2.putText(frame, label_text, (x, y - 5),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)

            # Draw distance info
            cv2.putText(frame, info_text, (x, y + h + 15),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.4, color, 1)

            # Draw face bounding box if available
            if 'face_bbox' in detection and detection['face_bbox'] != detection['bbox']:
                fx, fy, fw, fh = detection['face_bbox']
                cv2.rectangle(frame, (fx, fy), (fx + fw, fy + fh), (0, 255, 255), 1)

        return frame