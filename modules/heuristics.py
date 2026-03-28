import numpy as np
import cv2
import math
import traceback
from collections import deque
from .enhanced_dictionary import EnhancedDictionary
from .asl_phrases import ASLPhrases

class Heuristics:
    def __init__(self, model, pts=None):
        self.model = model
        self.pts = pts
        self.prev_char = ""
        self.current_symbol = ""
        self.count = 0
        self.ten_prev_char = [""] * 10
        self.text_buffer = ""
        self.current_word = ""
        self.dictionary = EnhancedDictionary()
        self.suggestions = [" ", " ", " ", " ", " ", " ", " ", " "]
        self.last_hand_landmarks = None
        self.asl_phrases = ASLPhrases()  # Add this line
        self.current_phrase = ""
        self.phrase_mode = False  # Toggle for phrase mode


    def distance(self, p1, p2):
        return math.sqrt((p1[0] - p2[0]) ** 2 + (p1[1] - p2[1]) ** 2)

    def preprocess_image(self, test_image):
        """Preprocess image for model prediction"""
        if isinstance(test_image, list):
            test_image = np.array(test_image)

        if test_image is None or test_image.size == 0:
            test_image = np.ones((400, 400, 3), dtype=np.uint8) * 255

        if len(test_image.shape) == 2:
            test_image = (test_image * 255).astype(np.uint8)
            test_image = cv2.cvtColor(test_image, cv2.COLOR_GRAY2BGR)

        test_image = cv2.resize(test_image, (400, 400))
        return test_image.reshape(1, 400, 400, 3)

    def apply_heuristic_rules(self, ch1, ch2):
        """Apply all heuristic rules to refine prediction"""
        if self.pts is None:
            return ch1

        pl = [ch1, ch2]

        # [Aemnst]
        l = [[5, 2], [5, 3], [3, 5], [3, 6], [3, 0], [3, 2], [6, 4], [6, 1], [6, 2], [6, 6],
             [6, 7], [6, 0], [6, 5], [4, 1], [1, 0], [1, 1], [6, 3], [1, 6], [5, 6], [5, 1],
             [4, 5], [1, 4], [1, 5], [2, 0], [2, 6], [4, 6], [1, 0], [5, 7], [1, 6], [6, 1],
             [7, 6], [2, 5], [7, 1], [5, 4], [7, 0], [7, 5], [7, 2]]
        if pl in l:
            if (self.pts[6][1] < self.pts[8][1] and self.pts[10][1] < self.pts[12][1] and
                    self.pts[14][1] < self.pts[16][1] and self.pts[18][1] < self.pts[20][1]):
                ch1 = 0

        # [o][s]
        l = [[2, 2], [2, 1]]
        if pl in l:
            if self.pts[5][0] < self.pts[4][0]:
                ch1 = 0

        # [c0][aemnst]
        l = [[0, 0], [0, 6], [0, 2], [0, 5], [0, 1], [0, 7], [5, 2], [7, 6], [7, 1]]
        pl = [ch1, ch2]
        if pl in l:
            if (self.pts[0][0] > self.pts[8][0] and self.pts[0][0] > self.pts[4][0] and
                    self.pts[0][0] > self.pts[12][0] and self.pts[0][0] > self.pts[16][0] and
                    self.pts[0][0] > self.pts[20][0] and self.pts[5][0] > self.pts[4][0]):
                ch1 = 2

        # [c0][aemnst] with distance condition
        l = [[6, 0], [6, 6], [6, 2]]
        pl = [ch1, ch2]
        if pl in l:
            if self.distance(self.pts[8], self.pts[16]) < 52:
                ch1 = 2

        # [gh][bdfikruvw]
        l = [[1, 4], [1, 5], [1, 6], [1, 3], [1, 0]]
        pl = [ch1, ch2]
        if pl in l:
            if (self.pts[6][1] > self.pts[8][1] and self.pts[14][1] < self.pts[16][1] and
                    self.pts[18][1] < self.pts[20][1] and self.pts[0][0] < self.pts[8][0] and
                    self.pts[0][0] < self.pts[12][0] and self.pts[0][0] < self.pts[16][0] and
                    self.pts[0][0] < self.pts[20][0]):
                ch1 = 3

        # con for [gh][l]
        l = [[4, 6], [4, 1], [4, 5], [4, 3], [4, 7]]
        pl = [ch1, ch2]
        if pl in l:
            if self.pts[4][0] > self.pts[0][0]:
                ch1 = 3

        # con for [gh][pqz]
        l = [[5, 3], [5, 0], [5, 7], [5, 4], [5, 2], [5, 1], [5, 5]]
        pl = [ch1, ch2]
        if pl in l:
            if self.pts[2][1] + 15 < self.pts[16][1]:
                ch1 = 3

        # con for [l][x]
        l = [[6, 4], [6, 1], [6, 2]]
        pl = [ch1, ch2]
        if pl in l:
            if self.distance(self.pts[4], self.pts[11]) > 55:
                ch1 = 4

        # con for [l][d]
        l = [[1, 4], [1, 6], [1, 1]]
        pl = [ch1, ch2]
        if pl in l:
            if (self.distance(self.pts[4], self.pts[11]) > 50) and (
                    self.pts[6][1] > self.pts[8][1] and self.pts[10][1] < self.pts[12][1] and
                    self.pts[14][1] < self.pts[16][1] and self.pts[18][1] < self.pts[20][1]):
                ch1 = 4

        # con for [l][gh]
        l = [[3, 6], [3, 4]]
        pl = [ch1, ch2]
        if pl in l:
            if (self.pts[4][0] < self.pts[0][0]):
                ch1 = 4

        # con for [l][c0]
        l = [[2, 2], [2, 5], [2, 4]]
        pl = [ch1, ch2]
        if pl in l:
            if (self.pts[1][0] < self.pts[12][0]):
                ch1 = 4

        # con for [gh][z]
        l = [[3, 6], [3, 5], [3, 4]]
        pl = [ch1, ch2]
        if pl in l:
            if (self.pts[6][1] > self.pts[8][1] and self.pts[10][1] < self.pts[12][1] and
                self.pts[14][1] < self.pts[16][1] and self.pts[18][1] < self.pts[20][1]) and \
                    self.pts[4][1] > self.pts[10][1]:
                ch1 = 5

        # con for [gh][pq]
        l = [[3, 2], [3, 1], [3, 6]]
        pl = [ch1, ch2]
        if pl in l:
            if self.pts[4][1] + 17 > self.pts[8][1] and self.pts[4][1] + 17 > self.pts[12][1] and \
                    self.pts[4][1] + 17 > self.pts[16][1] and self.pts[4][1] + 17 > self.pts[20][1]:
                ch1 = 5

        # con for [l][pqz]
        l = [[4, 4], [4, 5], [4, 2], [7, 5], [7, 6], [7, 0]]
        pl = [ch1, ch2]
        if pl in l:
            if self.pts[4][0] > self.pts[0][0]:
                ch1 = 5

        # con for [pqz][aemnst]
        l = [[0, 2], [0, 6], [0, 1], [0, 5], [0, 0], [0, 7], [0, 4], [0, 3], [2, 7]]
        pl = [ch1, ch2]
        if pl in l:
            if self.pts[0][0] < self.pts[8][0] and self.pts[0][0] < self.pts[12][0] and \
                    self.pts[0][0] < self.pts[16][0] and self.pts[0][0] < self.pts[20][0]:
                ch1 = 5

        # con for [pqz][yj]
        l = [[5, 7], [5, 2], [5, 6]]
        pl = [ch1, ch2]
        if pl in l:
            if self.pts[3][0] < self.pts[0][0]:
                ch1 = 7

        # con for [l][yj]
        l = [[4, 6], [4, 2], [4, 4], [4, 1], [4, 5], [4, 7]]
        pl = [ch1, ch2]
        if pl in l:
            if self.pts[6][1] < self.pts[8][1]:
                ch1 = 7

        # con for [x][yj]
        l = [[6, 7], [0, 7], [0, 1], [0, 0], [6, 4], [6, 6], [6, 5], [6, 1]]
        pl = [ch1, ch2]
        if pl in l:
            if self.pts[18][1] > self.pts[20][1]:
                ch1 = 7

        # condition for [x][aemnst]
        l = [[0, 4], [0, 2], [0, 3], [0, 1], [0, 6]]
        pl = [ch1, ch2]
        if pl in l:
            if self.pts[5][0] > self.pts[16][0]:
                ch1 = 6

        # condition for [yj][x]
        l = [[7, 2]]
        pl = [ch1, ch2]
        if pl in l:
            if self.pts[18][1] < self.pts[20][1] and self.pts[8][1] < self.pts[10][1]:
                ch1 = 6

        # condition for [c0][x]
        l = [[2, 1], [2, 2], [2, 6], [2, 7], [2, 0]]
        pl = [ch1, ch2]
        if pl in l:
            if self.distance(self.pts[8], self.pts[16]) > 50:
                ch1 = 6

        # con for [l][x]
        l = [[4, 6], [4, 2], [4, 1], [4, 4]]
        pl = [ch1, ch2]
        if pl in l:
            if self.distance(self.pts[4], self.pts[11]) < 60:
                ch1 = 6

        # con for [x][d]
        l = [[1, 4], [1, 6], [1, 0], [1, 2]]
        pl = [ch1, ch2]
        if pl in l:
            if self.pts[5][0] - self.pts[4][0] - 15 > 0:
                ch1 = 6

        # con for [b][pqz]
        l = [[5, 0], [5, 1], [5, 4], [5, 5], [5, 6], [6, 1], [7, 6], [0, 2], [7, 1], [7, 4],
             [6, 6], [7, 2], [5, 0], [6, 3], [6, 4], [7, 5], [7, 2]]
        pl = [ch1, ch2]
        if pl in l:
            if (self.pts[6][1] > self.pts[8][1] and self.pts[10][1] > self.pts[12][1] and
                    self.pts[14][1] > self.pts[16][1] and self.pts[18][1] > self.pts[20][1]):
                ch1 = 1

        # con for [f][pqz]
        l = [[6, 1], [6, 0], [0, 3], [6, 4], [2, 2], [0, 6], [6, 2], [7, 6], [4, 6], [4, 1],
             [4, 2], [0, 2], [7, 1], [7, 4], [6, 6], [7, 2], [7, 5], [7, 2]]
        pl = [ch1, ch2]
        if pl in l:
            if (self.pts[6][1] < self.pts[8][1] and self.pts[10][1] > self.pts[12][1] and
                    self.pts[14][1] > self.pts[16][1] and self.pts[18][1] > self.pts[20][1]):
                ch1 = 1

        l = [[6, 1], [6, 0], [4, 2], [4, 1], [4, 6], [4, 4]]
        pl = [ch1, ch2]
        if pl in l:
            if (self.pts[10][1] > self.pts[12][1] and self.pts[14][1] > self.pts[16][1] and
                    self.pts[18][1] > self.pts[20][1]):
                ch1 = 1

        # con for [d][pqz]
        l = [[5, 0], [3, 4], [3, 0], [3, 1], [3, 5], [5, 5], [5, 4], [5, 1], [7, 6]]
        pl = [ch1, ch2]
        if pl in l:
            if ((self.pts[6][1] > self.pts[8][1] and self.pts[10][1] < self.pts[12][1] and
                 self.pts[14][1] < self.pts[16][1] and self.pts[18][1] < self.pts[20][1]) and
                    (self.pts[2][0] < self.pts[0][0]) and self.pts[4][1] > self.pts[14][1]):
                ch1 = 1

        l = [[4, 1], [4, 2], [4, 4]]
        pl = [ch1, ch2]
        if pl in l:
            if (self.distance(self.pts[4], self.pts[11]) < 50) and (
                    self.pts[6][1] > self.pts[8][1] and self.pts[10][1] < self.pts[12][1] and
                    self.pts[14][1] < self.pts[16][1] and self.pts[18][1] < self.pts[20][1]):
                ch1 = 1

        l = [[3, 4], [3, 0], [3, 1], [3, 5], [3, 6]]
        pl = [ch1, ch2]
        if pl in l:
            if ((self.pts[6][1] > self.pts[8][1] and self.pts[10][1] < self.pts[12][1] and
                 self.pts[14][1] < self.pts[16][1] and self.pts[18][1] < self.pts[20][1]) and
                    (self.pts[2][0] < self.pts[0][0]) and self.pts[14][1] < self.pts[4][1]):
                ch1 = 1

        l = [[6, 6], [6, 4], [6, 1], [6, 2]]
        pl = [ch1, ch2]
        if pl in l:
            if self.pts[5][0] - self.pts[4][0] - 15 < 0:
                ch1 = 1

        # con for [i][pqz]
        l = [[5, 4], [5, 5], [5, 1], [0, 3], [0, 7], [5, 0], [0, 2], [6, 2], [7, 5], [7, 1],
             [7, 6], [7, 7]]
        pl = [ch1, ch2]
        if pl in l:
            if ((self.pts[6][1] < self.pts[8][1] and self.pts[10][1] < self.pts[12][1] and
                 self.pts[14][1] < self.pts[16][1] and self.pts[18][1] > self.pts[20][1])):
                ch1 = 1

        # con for [yj][bfdi]
        l = [[1, 5], [1, 7], [1, 1], [1, 6], [1, 3], [1, 0]]
        pl = [ch1, ch2]
        if pl in l:
            if (self.pts[4][0] < self.pts[5][0] + 15) and (
                    (self.pts[6][1] < self.pts[8][1] and self.pts[10][1] < self.pts[12][1] and
                     self.pts[14][1] < self.pts[16][1] and self.pts[18][1] > self.pts[20][1])):
                ch1 = 7

        # con for [uvr]
        l = [[5, 5], [5, 0], [5, 4], [5, 1], [4, 6], [4, 1], [7, 6], [3, 0], [3, 5]]
        pl = [ch1, ch2]
        if pl in l:
            if ((self.pts[6][1] > self.pts[8][1] and self.pts[10][1] > self.pts[12][1] and
                 self.pts[14][1] < self.pts[16][1] and self.pts[18][1] < self.pts[20][1])) and \
                    self.pts[4][1] > self.pts[14][1]:
                ch1 = 1

        # con for [w]
        fg = 13
        l = [[3, 5], [3, 0], [3, 6], [5, 1], [4, 1], [2, 0], [5, 0], [5, 5]]
        pl = [ch1, ch2]
        if pl in l:
            if not (self.pts[0][0] + fg < self.pts[8][0] and self.pts[0][0] + fg < self.pts[12][0] and
                    self.pts[0][0] + fg < self.pts[16][0] and self.pts[0][0] + fg < self.pts[20][0]) and not (
                    self.pts[0][0] > self.pts[8][0] and self.pts[0][0] > self.pts[12][0] and
                    self.pts[0][0] > self.pts[16][0] and self.pts[0][0] > self.pts[20][0]) and \
                    self.distance(self.pts[4], self.pts[11]) < 50:
                ch1 = 1

        # con for [w]
        l = [[5, 0], [5, 5], [0, 1]]
        pl = [ch1, ch2]
        if pl in l:
            if self.pts[6][1] > self.pts[8][1] and self.pts[10][1] > self.pts[12][1] and \
                    self.pts[14][1] > self.pts[16][1]:
                ch1 = 1

        return ch1

    def refine_prediction(self, ch1):
        """Refine the final character prediction"""
        if self.pts is None:
            return ch1

        if ch1 == 0:
            ch1 = 'S'
            if self.pts[4][0] < self.pts[6][0] and self.pts[4][0] < self.pts[10][0] and \
                    self.pts[4][0] < self.pts[14][0] and self.pts[4][0] < self.pts[18][0]:
                ch1 = 'A'
            if self.pts[4][0] > self.pts[6][0] and self.pts[4][0] < self.pts[10][0] and \
                    self.pts[4][0] < self.pts[14][0] and self.pts[4][0] < self.pts[18][0] and \
                    self.pts[4][1] < self.pts[14][1] and self.pts[4][1] < self.pts[18][1]:
                ch1 = 'T'
            if self.pts[4][1] > self.pts[8][1] and self.pts[4][1] > self.pts[12][1] and \
                    self.pts[4][1] > self.pts[16][1] and self.pts[4][1] > self.pts[20][1]:
                ch1 = 'E'
            if self.pts[4][0] > self.pts[6][0] and self.pts[4][0] > self.pts[10][0] and \
                    self.pts[4][0] > self.pts[14][0] and self.pts[4][1] < self.pts[18][1]:
                ch1 = 'M'
            if self.pts[4][0] > self.pts[6][0] and self.pts[4][0] > self.pts[10][0] and \
                    self.pts[4][1] < self.pts[18][1] and self.pts[4][1] < self.pts[14][1]:
                ch1 = 'N'

        elif ch1 == 2:
            if self.distance(self.pts[12], self.pts[4]) > 42:
                ch1 = 'C'
            else:
                ch1 = 'O'

        elif ch1 == 3:
            if (self.distance(self.pts[8], self.pts[12])) > 72:
                ch1 = 'G'
            else:
                ch1 = 'H'

        elif ch1 == 7:
            if self.distance(self.pts[8], self.pts[4]) > 42:
                ch1 = 'Y'
            else:
                ch1 = 'J'

        elif ch1 == 4:
            ch1 = 'L'

        elif ch1 == 6:
            ch1 = 'X'

        elif ch1 == 5:
            if self.pts[4][0] > self.pts[12][0] and self.pts[4][0] > self.pts[16][0] and \
                    self.pts[4][0] > self.pts[20][0]:
                if self.pts[8][1] < self.pts[5][1]:
                    ch1 = 'Z'
                else:
                    ch1 = 'Q'
            else:
                ch1 = 'P'

        elif ch1 == 1:
            ch1 = self.refine_bdfikruvw_group()

        return ch1

    def refine_bdfikruvw_group(self):
        """Refine B/D/F/I/K/R/U/V/W prediction"""
        if self.pts is None:
            return 'B'

        thumb_up = self.pts[6][1] < self.pts[8][1]
        index_up = self.pts[10][1] < self.pts[12][1]
        middle_up = self.pts[14][1] < self.pts[16][1]
        ring_up = self.pts[18][1] < self.pts[20][1]

        if not thumb_up and not index_up and not middle_up and not ring_up:
            return 'B'
        elif not thumb_up and index_up and middle_up and ring_up:
            return 'D'
        elif thumb_up and not index_up and not middle_up and not ring_up:
            return 'F'
        elif thumb_up and index_up and middle_up and not ring_up:
            return 'I'
        elif not thumb_up and not index_up and middle_up and ring_up:
            return 'W'
        elif not thumb_up and not index_up and middle_up and ring_up:
            if self.distance(self.pts[8], self.pts[12]) - self.distance(self.pts[6], self.pts[10]) < 8:
                return 'U'
            elif self.pts[8][0] > self.pts[12][0]:
                return 'R'
            else:
                return 'V' if self.pts[4][1] > self.pts[9][1] else 'K'
        return 'B'

    def handle_special_commands(self, char):
        """Handle special commands like space, next, backspace"""
        if char == "next" and self.prev_char != "next":
            if self.ten_prev_char[(self.count - 2) % 10] != "next":
                if self.ten_prev_char[(self.count - 2) % 10] == "Backspace":
                    self.text_buffer = self.text_buffer[:-1] if self.text_buffer else ""
                else:
                    if self.ten_prev_char[(self.count - 2) % 10] != "Backspace":
                        self.text_buffer += self.ten_prev_char[(self.count - 2) % 10]
            else:
                if self.ten_prev_char[(self.count - 0) % 10] != "Backspace":
                    self.text_buffer += self.ten_prev_char[(self.count - 0) % 10]

        elif char == "Backspace" and self.text_buffer:
            self.text_buffer = self.text_buffer[:-1]

        elif char == "  ":
            self.text_buffer += " "

        return char

    def update_word_suggestions(self):
        """Update word suggestions based on current text buffer"""
        if not self.text_buffer.strip():
            self.suggestions = [" ", " ", " ", " ", " ", " ", " ", " "]
            return

        # Extract the current word (after last space)
        words = self.text_buffer.strip().split()
        if words:
            current_word = words[-1].lower()

            if current_word and len(current_word) > 0:
                try:
                    # Get dictionary suggestions
                    dictionary_suggestions = self.dictionary.suggest(current_word)

                    # Filter out the original word and take top 8 relevant suggestions
                    filtered_suggestions = []
                    for suggestion in dictionary_suggestions:
                        if suggestion.lower() != current_word and suggestion.lower().startswith(current_word.lower()):
                            filtered_suggestions.append(suggestion)

                    # If not enough prefix matches, take any suggestions
                    if len(filtered_suggestions) < 8:
                        for suggestion in dictionary_suggestions:
                            if suggestion.lower() != current_word and suggestion not in filtered_suggestions:
                                filtered_suggestions.append(suggestion)

                    # Take top 8 and capitalize first letter
                    self.suggestions = [s.capitalize() for s in filtered_suggestions[:8]]

                    # Pad with empty spaces if needed
                    while len(self.suggestions) < 8:
                        self.suggestions.append(" ")

                except Exception as e:
                    print(f"Suggestion error: {e}")
                    self.suggestions = [" ", " ", " ", " ", " ", " ", " ", " "]
            else:
                self.suggestions = [" ", " ", " ", " ", " ", " ", " ", " "]
        else:
            self.suggestions = [" ", " ", " ", " ", " ", " ", " ", " "]

    def detect_phrase(self, current_text):
        """Detect if current text matches any common phrases"""
        if not current_text.strip():
            return None

        text_lower = current_text.lower().strip()

        # Check for exact sentence matches
        sentence_match = self.asl_phrases.get_sentence(text_lower)
        if sentence_match:
            return {
                'type': 'sentence',
                'original': text_lower,
                'asl': sentence_match,
                'confidence': 1.0
            }

        # Check for word matches
        words = text_lower.split()
        if len(words) <= 3:  # Only check short phrases
            word_match = self.asl_phrases.get_word(text_lower)
            if word_match:
                return {
                    'type': 'word',
                    'original': text_lower,
                    'asl': word_match,
                    'confidence': 0.9
                }

        # Check for special needs phrases
        special_match = self.asl_phrases.get_special_needs(text_lower)
        if special_match:
            return {
                'type': 'special',
                'original': text_lower,
                'asl': special_match,
                'confidence': 1.0
            }

        return None

    # Add method for phrase suggestions
    def suggest_phrases(self, partial_text):
        """Suggest phrases based on partial input"""
        if not partial_text or len(partial_text) < 2:
            return []

        suggestions = self.asl_phrases.search_phrases(partial_text)
        return suggestions
    def predict(self, test_image, landmarks=None):
        try:
            # Update landmarks if provided
            if landmarks is not None:
                self.pts = landmarks
                self.last_hand_landmarks = landmarks

            # Preprocess image
            processed_image = self.preprocess_image(test_image)

            # Model prediction
            prob = np.array(self.model.predict(processed_image, verbose=0)[0], dtype='float32')
            ch1 = np.argmax(prob)
            prob[ch1] = 0
            ch2 = np.argmax(prob)

            # Apply heuristics
            ch1 = self.apply_heuristic_rules(ch1, ch2)

            # Refine to final character
            final_char = self.refine_prediction(ch1)

            # Handle special commands
            final_char = self.handle_special_commands(final_char)

            if final_char not in [" ", "next", "Backspace"]:
                self.current_phrase += final_char
            elif final_char == " ":
                # Check if we have a complete phrase
                phrase_match = self.detect_phrase(self.current_phrase)
                if phrase_match:
                    # We found a phrase! Let's handle it
                    print(f"🎯 Detected phrase: {phrase_match['original']}")
                    # You can add special handling here
                self.current_phrase = ""  # Reset for next phrase
            elif final_char == "Backspace":
                self.current_phrase = self.current_phrase[:-1]
            # Special conditions for space and backspace
            if self.pts is not None:
                if final_char == 1 or final_char == 'E' or final_char == 'S' or final_char == 'X' or final_char == 'Y' or final_char == 'B':
                    if (self.pts[6][1] > self.pts[8][1] and self.pts[10][1] < self.pts[12][1] and
                            self.pts[14][1] < self.pts[16][1] and self.pts[18][1] > self.pts[20][1]):
                        final_char = " "

                if final_char == 'E' or final_char == 'Y' or final_char == 'B':
                    if (self.pts[4][0] < self.pts[5][0]) and (
                            self.pts[6][1] > self.pts[8][1] and self.pts[10][1] > self.pts[12][1] and
                            self.pts[14][1] > self.pts[16][1] and self.pts[18][1] > self.pts[20][1]):
                        final_char = "next"

                if final_char == 'Next' or final_char == 'B' or final_char == 'C' or final_char == 'H' or final_char == 'F' or final_char == 'X':
                    if (self.pts[0][0] > self.pts[8][0] and self.pts[0][0] > self.pts[12][0] and
                        self.pts[0][0] > self.pts[16][0] and self.pts[0][0] > self.pts[20][0]) and (
                            self.pts[4][1] < self.pts[8][1] and self.pts[4][1] < self.pts[12][1] and
                            self.pts[4][1] < self.pts[16][1] and self.pts[4][1] < self.pts[20][1]) and (
                            self.pts[4][1] < self.pts[6][1] and self.pts[4][1] < self.pts[10][1] and
                            self.pts[4][1] < self.pts[14][1] and self.pts[4][1] < self.pts[18][1]):
                        final_char = 'Backspace'

            # Update state
            self.prev_char = final_char
            self.current_symbol = final_char
            self.count += 1
            self.ten_prev_char[self.count % 10] = final_char

            # Update word suggestions
            self.update_word_suggestions()

            return final_char

        except Exception as e:
            print(f"Prediction error: {e}")
            traceback.print_exc()
            return "?"

    def get_phrase_suggestions(self, text):
        """Get phrase suggestions for current text"""
        return self.suggest_phrases(text)

    def get_suggestions(self):
        """Get current word suggestions"""
        return self.suggestions

    def get_text_buffer(self):
        """Get current text buffer"""
        return self.text_buffer

    def set_text_buffer(self, text):
        """Set text buffer"""
        self.text_buffer = text
        self.update_word_suggestions()

    def add_to_buffer(self, text):
        """Add text to buffer"""
        self.text_buffer += text
        self.update_word_suggestions()

    def clear_buffer(self):
        """Clear text buffer"""
        self.text_buffer = ""
        self.suggestions = [" ", " ", " ", " ", " ", " ", " ", " "]