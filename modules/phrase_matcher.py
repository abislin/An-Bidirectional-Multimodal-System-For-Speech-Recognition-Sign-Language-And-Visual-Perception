"""
Smart Phrase Matcher for ASL Communication
Uses multiple matching strategies for accurate phrase detection
"""

import re
from difflib import SequenceMatcher
from collections import defaultdict


class PhraseMatcher:
    def __init__(self):
        self.initialize_phrase_database()
        self.build_indexes()

    def initialize_phrase_database(self):
        """Initialize comprehensive phrase database"""

        # Emergency phrases (highest priority)
        self.emergency_phrases = {
            "help me": {
                "asl": "🆘 HELP ME - Both hands open, one supporting the other, moving up",
                "priority": 10,
                "keywords": ["help", "assist", "aid", "save"]
            },
            "call doctor": {
                "asl": "👨‍⚕️ CALL DOCTOR - Phone gesture near ear then doctor sign",
                "priority": 10,
                "keywords": ["doctor", "medical", "hospital", "sick"]
            },
            "emergency": {
                "asl": "🚨 EMERGENCY - Fast repeated fist pumps, urgent expression",
                "priority": 10,
                "keywords": ["emergency", "urgent", "critical", "danger"]
            },
            "fire": {
                "asl": "🔥 FIRE - Fluttering fingers upward like flames",
                "priority": 10,
                "keywords": ["fire", "burning", "smoke"]
            },
            "police": {
                "asl": "👮 POLICE - P hand on chest (badge), authoritative stance",
                "priority": 10,
                "keywords": ["police", "officer", "law"]
            },
            "accident": {
                "asl": "💥 ACCIDENT - Both fists crashing together, shocked expression",
                "priority": 10,
                "keywords": ["accident", "crash", "collision", "injured"]
            },
            "pain": {
                "asl": "🤕 PAIN - Poking motion at painful area, pained expression",
                "priority": 9,
                "keywords": ["pain", "hurt", "ache", "sore"]
            }
        }

        # Greeting phrases
        self.greeting_phrases = {
            "hello": {
                "asl": "👋 HELLO - Wave hand with palm facing forward, friendly smile",
                "priority": 8,
                "keywords": ["hello", "hi", "hey"]
            },
            "good morning": {
                "asl": "☀️ GOOD MORNING - One hand on chin, other arm rising like sunrise",
                "priority": 8,
                "keywords": ["morning", "good morning"]
            },
            "good afternoon": {
                "asl": "🌤️ GOOD AFTERNOON - Hand at 45-degree angle from forehead",
                "priority": 8,
                "keywords": ["afternoon"]
            },
            "good evening": {
                "asl": "🌆 GOOD EVENING - Hand lowering from forehead to chest",
                "priority": 8,
                "keywords": ["evening"]
            },
            "good night": {
                "asl": "😴 GOOD NIGHT - Hands together near cheek like sleeping",
                "priority": 8,
                "keywords": ["night", "good night"]
            },
            "how are you": {
                "asl": "❓ HOW ARE YOU - Point to person with questioning look",
                "priority": 8,
                "keywords": ["how", "are", "you"]
            },
            "nice to meet you": {
                "asl": "🤝 NICE MEET YOU - Shake hands then point to person, smile",
                "priority": 8,
                "keywords": ["nice", "meet", "pleased"]
            }
        }

        # Basic needs phrases
        self.basic_needs_phrases = {
            "i need water": {
                "asl": "💧 I NEED WATER - Point to self, need gesture, drink motion",
                "priority": 9,
                "keywords": ["water", "drink", "thirsty"]
            },
            "i need food": {
                "asl": "🍔 I NEED FOOD - Point to self, need gesture, eat motion",
                "priority": 9,
                "keywords": ["food", "eat", "hungry"]
            },
            "where is bathroom": {
                "asl": "🚻 WHERE BATHROOM - Questioning gesture then bathroom sign",
                "priority": 9,
                "keywords": ["bathroom", "toilet", "restroom", "washroom"]
            },
            "i need help": {
                "asl": "🆘 I NEED HELP - Point to self, need gesture, help sign",
                "priority": 9,
                "keywords": ["help", "assist", "aid"]
            },
            "i am tired": {
                "asl": "😫 I AM TIRED - Point to self, slouched, tired gesture",
                "priority": 7,
                "keywords": ["tired", "exhausted", "sleepy"]
            },
            "i am sick": {
                "asl": "🤒 I AM SICK - Point to self, sick sign, weak posture",
                "priority": 8,
                "keywords": ["sick", "ill", "unwell", "fever"]
            }
        }

        # Question phrases
        self.question_phrases = {
            "what is your name": {
                "asl": "❓ YOUR NAME - Question gesture, point to person, name sign",
                "priority": 7,
                "keywords": ["name", "what", "called"]
            },
            "where are you from": {
                "asl": "📍 YOU FROM - Question, point to person, from sign",
                "priority": 7,
                "keywords": ["from", "where", "come"]
            },
            "how old are you": {
                "asl": "🎂 HOW OLD YOU - Question, age gesture, point to person",
                "priority": 7,
                "keywords": ["old", "age", "years"]
            },
            "do you understand": {
                "asl": "🧠 UNDERSTAND YOU - Understand sign then point to person",
                "priority": 7,
                "keywords": ["understand", "comprehend", "get it"]
            },
            "can you help me": {
                "asl": "🆘 CAN YOU HELP ME - Question, help sign, point to self",
                "priority": 8,
                "keywords": ["help", "assist", "aid"]
            }
        }

        # Response phrases
        self.response_phrases = {
            "yes": {
                "asl": "👍 YES - S hand nodding like a head, affirmative nod",
                "priority": 7,
                "keywords": ["yes", "yeah", "yep", "sure"]
            },
            "no": {
                "asl": "❌ NO - Two fingers tapping thumb, negative head shake",
                "priority": 7,
                "keywords": ["no", "nope", "not"]
            },
            "maybe": {
                "asl": "🤔 MAYBE - M hands rocking side to side, uncertain",
                "priority": 6,
                "keywords": ["maybe", "perhaps", "possibly"]
            },
            "okay": {
                "asl": "👌 OKAY - OK hand sign, nod",
                "priority": 7,
                "keywords": ["okay", "ok", "fine", "good"]
            },
            "thank you": {
                "asl": "🙏 THANK YOU - Hand from chin moving forward and down",
                "priority": 8,
                "keywords": ["thank", "thanks", "grateful"]
            },
            "sorry": {
                "asl": "😔 SORRY - Fist rubbing chest in circles, apologetic",
                "priority": 7,
                "keywords": ["sorry", "apologize", "forgive"]
            }
        }

        # Direction phrases
        self.direction_phrases = {
            "turn left": {
                "asl": "⬅️ TURN LEFT - Left hand pointing left, body turn",
                "priority": 6,
                "keywords": ["left", "turn left"]
            },
            "turn right": {
                "asl": "➡️ TURN RIGHT - Right hand pointing right, body turn",
                "priority": 6,
                "keywords": ["right", "turn right"]
            },
            "go straight": {
                "asl": "⬆️ GO STRAIGHT - Both hands pointing forward",
                "priority": 6,
                "keywords": ["straight", "forward", "ahead"]
            },
            "stop here": {
                "asl": "✋ STOP HERE - Stop sign then point down firmly",
                "priority": 7,
                "keywords": ["stop", "halt", "cease"]
            }
        }

        # Combine all phrases
        self.all_phrases = {}
        self.all_phrases.update(self.emergency_phrases)
        self.all_phrases.update(self.greeting_phrases)
        self.all_phrases.update(self.basic_needs_phrases)
        self.all_phrases.update(self.question_phrases)
        self.all_phrases.update(self.response_phrases)
        self.all_phrases.update(self.direction_phrases)

    def build_indexes(self):
        """Build search indexes for fast matching"""
        self.keyword_index = defaultdict(list)
        self.word_index = defaultdict(list)

        for phrase, data in self.all_phrases.items():
            # Index by keywords
            for keyword in data['keywords']:
                self.keyword_index[keyword].append(phrase)

            # Index by individual words
            words = phrase.split()
            for word in words:
                self.word_index[word].append(phrase)

    def match_with_context(self, text, context):
        """Match phrase with conversation context"""
        best_match = None
        highest_score = 0

        for phrase, data in self.all_phrases.items():
            score = self.calculate_match_score(text, phrase, data, context)

            if score > highest_score:
                highest_score = score
                best_match = {
                    'text': phrase,
                    'asl': data['asl'],
                    'confidence': score,
                    'type': self.get_phrase_type(phrase),
                    'priority': data.get('priority', 5)
                }

        return best_match

    def calculate_match_score(self, input_text, phrase, data, context):
        """Calculate matching score using multiple factors"""
        score = 0

        # Exact match (highest score)
        if input_text == phrase:
            score += 1.0
        # Contains phrase
        elif phrase in input_text:
            score += 0.9
        # Input contains phrase words
        else:
            # Word matching
            input_words = set(input_text.split())
            phrase_words = set(phrase.split())

            common_words = input_words.intersection(phrase_words)
            if common_words:
                word_match_ratio = len(common_words) / max(len(phrase_words), 1)
                score += word_match_ratio * 0.7

            # Keyword matching
            for keyword in data['keywords']:
                if keyword in input_text:
                    score += 0.3
                    break

            # Fuzzy matching for typos
            similarity = SequenceMatcher(None, input_text, phrase).ratio()
            if similarity > 0.6:
                score += similarity * 0.4

        # Context boosting
        if context.get('emergency_mode') and data.get('priority', 0) >= 9:
            score *= 1.2  # Boost emergency phrases in emergency mode

        if context.get('greeting_phase') and self.get_phrase_type(phrase) == 'greeting':
            score *= 1.1  # Boost greetings at start

        return min(score, 1.0)  # Cap at 1.0

    def find_partial_matches(self, partial_text):
        """Find phrases that start with or contain partial text"""
        matches = []
        partial_lower = partial_text.lower()

        for phrase, data in self.all_phrases.items():
            # Check if phrase starts with partial
            if phrase.startswith(partial_lower):
                confidence = 0.9
            # Check if phrase contains partial
            elif partial_lower in phrase:
                confidence = 0.7
            # Check if any word starts with partial
            elif any(word.startswith(partial_lower) for word in phrase.split()):
                confidence = 0.6
            else:
                continue

            matches.append({
                'text': phrase,
                'asl': data['asl'][:30] + "...",  # Truncate for display
                'confidence': confidence,
                'category': self.get_phrase_type(phrase)
            })

        # Sort by confidence
        matches.sort(key=lambda x: x['confidence'], reverse=True)
        return matches

    def get_phrase_type(self, phrase):
        """Get the category of a phrase"""
        if phrase in self.emergency_phrases:
            return 'emergency'
        elif phrase in self.greeting_phrases:
            return 'greeting'
        elif phrase in self.basic_needs_phrases:
            return 'needs'
        elif phrase in self.question_phrases:
            return 'question'
        elif phrase in self.response_phrases:
            return 'response'
        elif phrase in self.direction_phrases:
            return 'direction'
        else:
            return 'general'

    def get_emergency_phrases(self):
        """Get all emergency phrases"""
        return [(p, d['asl']) for p, d in self.emergency_phrases.items()]

    def get_greeting_phrases(self):
        """Get all greeting phrases"""
        return [(p, d['asl']) for p, d in self.greeting_phrases.items()]

    def get_response_phrases(self):
        """Get all response phrases"""
        return [(p, d['asl']) for p, d in self.response_phrases.items()]

    def get_common_phrases(self):
        """Get most common phrases across categories"""
        common = []
        for category in [self.greeting_phrases, self.basic_needs_phrases, self.response_phrases]:
            for phrase, data in list(category.items())[:5]:  # Top 5 from each
                common.append((phrase, data['asl']))
        return common