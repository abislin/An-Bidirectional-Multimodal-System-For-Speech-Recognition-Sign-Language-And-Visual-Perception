"""
ASL Phrases and Common Words Database
For quick communication by hearing-impaired users
"""


class ASLPhrases:
    def __init__(self):
        # Common words categorized by use cases
        self.common_words = {
            # Greetings
            "hello": "👋 HELLO - Wave hand with palm facing forward",
            "hi": "👋 HI - Wave hand casually",
            "good morning": "☀️ GOOD MORNING - One hand on chin, other arm raised like sunrise",
            "good afternoon": "🌤️ GOOD AFTERNOON - Hand at 45-degree angle from forehead",
            "good evening": "🌙 GOOD EVENING - Hand lowered from chin to chest",
            "good night": "😴 GOOD NIGHT - Hands together near cheek like sleeping",
            "welcome": "🤝 WELCOME - Open palm moving inward toward chest",
            "thanks": "👍 THANK YOU - Hand from chin moving forward and down",
            "thank you": "👍 THANK YOU - Hand from chin moving forward and down",
            "welcome back": "🔄 WELCOME BACK - Circular motion with open palm",
            "see you later": "👋 SEE YOU LATER - Two fingers pointing to eyes then outward",
            "see you soon": "👋 SEE YOU SOON - Point to eyes then quick outward motion",
            "take care": "💚 TAKE CARE - Both hands patting chest then crossing",

            # Basic Needs
            "water": "💧 WATER - W hand tapping chin (like drinking)",
            "food": "🍔 FOOD - F hand moving toward mouth",
            "eat": "🍽️ EAT - Pinched fingers moving toward mouth",
            "drink": "🥤 DRINK - C-shaped hand moving to mouth",
            "hungry": "🍽️ HUNGRY - C-shaped hand moving down chest",
            "thirsty": "💧 THIRSTY - Index finger tracing down throat",
            "toilet": "🚽 TOILET - T hand shaking side to side",
            "bathroom": "🚻 BATHROOM - T hand shaking (variation)",
            "sleep": "😴 SLEEP - Hands together near cheek, eyes closed",
            "rest": "💤 REST - Both hands on chest, leaning forward",
            "medicine": "💊 MEDICINE - Middle finger on palm (taking pill)",
            "doctor": "👨‍⚕️ DOCTOR - M hand on wrist (taking pulse)",
            "hospital": "🏥 HOSPITAL - H hand drawing cross on arm",
            "help": "🆘 HELP - One hand supporting the other, both moving up",
            "emergency": "🚨 EMERGENCY - Fast repeated fist pumps",

            # Feelings & Emotions
            "happy": "😊 HAPPY - Both hands brushing up chest repeatedly",
            "sad": "😢 SAD - Both hands moving down face like tears",
            "angry": "😠 ANGRY - Clawed hands near chest, aggressive expression",
            "tired": "😫 TIRED - Slouched posture, hands dropping down",
            "confused": "😕 CONFUSED - Fingers wiggling near forehead",
            "scared": "😨 SCARED - Both hands open near chest, backing away",
            "excited": "🎉 EXCITED - Both hands opening rapidly from chest",
            "love": "❤️ LOVE - Crossed arms over chest",
            "like": "👍 LIKE - Thumbs up",
            "dislike": "👎 DISLIKE - Thumbs down",
            "hurt": "🤕 HURT - Two index fingers pointing toward each other",
            "pain": "😖 PAIN - Poking motion at painful area",

            # Questions
            "what": "❓ WHAT - Both hands open, palms up, shaking slightly",
            "who": "👤 WHO - Thumb on chin, fingers wiggling",
            "where": "📍 WHERE - Pointing index finger moving in circles",
            "when": "⏰ WHEN - Left index pointing, right circle moving around it",
            "why": "🤔 WHY - Touch forehead then open hand forward",
            "how": "❓ HOW - Both hands fists, rotating around each other",
            "how much": "💰 HOW MUCH - Both hands chopping outward",
            "how many": "🔢 HOW MANY - Fingers flicking upward repeatedly",
            "which": "🔄 WHICH - A hand shaking side to side",

            # Time Related
            "now": "⏱️ NOW - Y hands moving down sharply",
            "later": "⏰ LATER - L hand moving forward",
            "today": "📅 TODAY - Both hands flat, one tapping other then forward",
            "tomorrow": "🌅 TOMORROW - A hand moving forward from cheek",
            "yesterday": "🌇 YESTERDAY - A hand moving backward over shoulder",
            "week": "📆 WEEK - 1 hand sliding across flat palm",
            "month": "🗓️ MONTH - 1 hand sliding down across palm",
            "year": "📅 YEAR - Both fists rotating around each other",
            "morning": "🌄 MORNING - Left arm flat, right arm rising",
            "afternoon": "☀️ AFTERNOON - Right arm at 45 degrees",
            "evening": "🌆 EVENING - Right arm lowering",
            "night": "🌙 NIGHT - Both hands curving down like night sky",

            # Family
            "mother": "👩 MOTHER - Open hand with thumb on chin",
            "father": "👨 FATHER - Open hand with thumb on forehead",
            "brother": "👬 BROTHER - Both hands forming L, then B hand",
            "sister": "👭 SISTER - Both hands forming L, then S hand",
            "baby": "👶 BABY - Arms cradling and rocking",
            "child": "🧒 CHILD - Hand patting head height",
            "family": "👪 FAMILY - F hands making circle then outward",
            "friend": "🤝 FRIEND - Both index fingers hooking together",
            "husband": "👨‍👩 HUSBAND - H hand on forehead then clasping",
            "wife": "👩‍👨 WIFE - W hand on chin then clasping",

            # Actions
            "go": "🚶 GO - Pointing fingers moving forward",
            "come": "🏃 COME - Index finger beckoning",
            "stop": "✋ STOP - One hand chopping into open palm",
            "wait": "⏸️ WAIT - Both hands open, fingers wiggling",
            "start": "▶️ START - Index finger pointing up, rotating",
            "finish": "🏁 FINISH - Both hands slicing outward",
            "work": "💼 WORK - Both fists tapping together",
            "play": "🎮 PLAY - Y hands shaking",
            "study": "📚 STUDY - Open hand moving across palm",
            "learn": "🎓 LEARN - Hand taking from open palm to forehead",
            "teach": "👨‍🏫 TEACH - Hands moving from mouth outward twice",

            # Places
            "home": "🏠 HOME - O hand touching cheek then chin",
            "school": "🏫 SCHOOL - Clapping hands then opening",
            "office": "🏢 OFFICE - O hand on forehead",
            "store": "🏪 STORE - S hands shaking",
            "market": "🛒 MARKET - Both M hands circling",
            "park": "🌳 PARK - Both P hands moving outward",
            "restaurant": "🍽️ RESTAURANT - R hand moving to mouth",

            # Emergency
            "fire": "🔥 FIRE - Fluttering fingers upward",
            "police": "👮 POLICE - P hand on chest (badge)",
            "accident": "💥 ACCIDENT - Both fists crashing together",
            "danger": "⚠️ DANGER - Both hands open, pushing forward",
            "safe": "🛡️ SAFE - Both hands covering each other",
            "lost": "😕 LOST - Confused look, hands open questioning",

            # Daily Needs
            "money": "💰 MONEY - Flat hand tapping chest",
            "pay": "💵 PAY - Flat hand moving from palm outward",
            "buy": "🛒 BUY - B hand taking from palm",
            "sell": "🏷️ SELL - Both hands moving apart like giving",
            "phone": "📞 PHONE - Y hand near ear",
            "call": "📲 CALL - C hand near ear then outward",
            "message": "💬 MESSAGE - Both index fingers moving from mouth outward",
            "write": "✍️ WRITE - Pinched fingers moving across palm",

            # Social
            "sorry": "😔 SORRY - Fist rubbing chest in circles",
            "please": "🙏 PLEASE - Open hand rubbing chest",
            "excuse me": "🤚 EXCUSE ME - Hand waving near face",
            "pardon": "👂 PARDON - Open hand near ear",
            "congratulations": "🎉 CONGRATULATIONS - Both hands waving in air",
            "good luck": "🍀 GOOD LUCK - Both thumbs up moving forward",
            "bless you": "🙌 BLESS YOU - Both hands waving above head",

            # Responses
            "yes": "👍 YES - S hand nodding like a head",
            "no": "❌ NO - Two fingers tapping thumb",
            "maybe": "🤔 MAYBE - M hands rocking side to side",
            "okay": "👌 OKAY - OK hand sign",
            "good": "👍 GOOD - Open hand moving from mouth to palm",
            "bad": "👎 BAD - Thumb down from chin",
            "perfect": "✨ PERFECT - P hands moving apart",
            "great": "🌟 GREAT - G hands moving upward",
        }

        # Complete sentences for quick communication
        self.common_sentences = {
            # Greetings
            "hello how are you": "👋 HELLO + ❓ HOW ARE YOU - Wave then point to person with questioning look",
            "nice to meet you": "🤝 NICE MEET YOU - Shake hands then point to person",
            "how are you feeling": "😊 HOW YOU FEEL - Questioning gesture then hand on chest",
            "long time no see": "⏰ LONG TIME NO SEE - Time gesture then cover eyes gesture",

            # Basic Needs
            "i need water": "💧 I NEED WATER - Point to self, need gesture, then drink motion",
            "i am hungry": "🍽️ I HUNGRY - Point to self, then hungry gesture",
            "where is the bathroom": "🚻 WHERE BATHROOM - Questioning gesture then bathroom sign",
            "i need help": "🆘 I NEED HELP - Point to self, need gesture, then help sign",
            "please wait": "⏸️ PLEASE WAIT - Please gesture, then wait sign",
            "i am tired": "😫 I TIRED - Point to self, then tired gesture",
            "i feel sick": "🤒 I FEEL SICK - Point to self, feel gesture, then sick sign",
            "need medicine": "💊 NEED MEDICINE - Need gesture then medicine sign",

            # Questions
            "what is your name": "❓ YOUR NAME - Question gesture, point to person, name sign",
            "my name is": "👤 MY NAME - Point to self, name sign, then spell",
            "where are you from": "📍 YOU FROM - Question gesture, point to person, from sign",
            "how old are you": "🎂 HOW OLD YOU - Question, age gesture, point to person",
            "do you understand": "🧠 UNDERSTAND YOU - Understand sign then point to person",

            # Directions
            "which way to go": "🚶 WHICH WAY GO - Question, direction gesture, go sign",
            "turn left": "⬅️ TURN LEFT - Left hand pointing left",
            "turn right": "➡️ TURN RIGHT - Right hand pointing right",
            "go straight": "⬆️ GO STRAIGHT - Both hands pointing forward",
            "stop here": "✋ STOP HERE - Stop sign then point down",

            # Feelings
            "i am happy": "😊 I HAPPY - Point to self, then happy gesture",
            "i am sad": "😢 I SAD - Point to self, then sad gesture",
            "i love you": "❤️ I LOVE YOU - Point to self, love sign, point to you",
            "i miss you": "💔 I MISS YOU - Point to self, miss gesture, point to you",
            "i am sorry": "😔 I SORRY - Point to self, then sorry sign",

            # Family & Relationships
            "this is my mother": "👩 THIS MY MOTHER - Point, mother sign",
            "this is my father": "👨 THIS MY FATHER - Point, father sign",
            "i have a brother": "👬 I HAVE BROTHER - Point to self, have gesture, brother sign",
            "i have a sister": "👭 I HAVE SISTER - Point to self, have gesture, sister sign",

            # Daily Activities
            "what time is it": "⏰ WHAT TIME - Question gesture then point to watch",
            "lets eat together": "🍽️ LET'S EAT TOGETHER - Invitation gesture, eat sign, both hands together",
            "lets go": "🚶 LET'S GO - Invitation gesture, go sign",
            "see you tomorrow": "👋 SEE YOU TOMORROW - See sign, point, tomorrow sign",

            # Emergency
            "call for help": "📞 CALL HELP - Phone gesture then help sign",
            "there is a fire": "🔥 THERE FIRE - Point then fire gesture",
            "i need a doctor": "👨‍⚕️ I NEED DOCTOR - Point to self, need gesture, doctor sign",
            "its an emergency": "🚨 EMERGENCY - Fast emergency sign",

            # Shopping
            "how much does it cost": "💰 HOW MUCH COST - Question, money gesture, point to item",
            "i want to buy this": "🛒 I WANT BUY THIS - Point to self, want gesture, buy sign, point",
            "too expensive": "💸 TOO EXPENSIVE - Money gesture flying away",

            # Responses
            "i understand": "🧠 I UNDERSTAND - Point to self, understand sign",
            "i dont understand": "🤷 I NOT UNDERSTAND - Point to self, not gesture, confused look",
            "please repeat": "🔄 PLEASE REPEAT - Please gesture then repeat sign",
            "speak slowly": "🐢 SPEAK SLOWLY - Talking gesture then slow motion",
            "can you write it": "✍️ CAN YOU WRITE - Question, point, write gesture",

            # Compliments
            "you are beautiful": "✨ YOU BEAUTIFUL - Point, beautiful sign",
            "good job": "👍 GOOD JOB - Thumbs up, job sign",
            "well done": "👏 WELL DONE - Clapping gesture",
            "take care": "💚 TAKE CARE - Care sign",

            # Farewell
            "goodbye": "👋 GOODBYE - Wave goodbye",
            "see you later": "👋 SEE YOU LATER - See sign, later sign",
            "take care of yourself": "💚 TAKE CARE YOU - Care sign pointing to person",
            "come again": "🏃 COME AGAIN - Beckoning then repeat sign",
        }

        # Special phrases for impaired communication
        self.special_needs = {
            # Medical
            "need wheelchair": "♿ NEED WHEELCHAIR - Need gesture then wheelchair sign",
            "deaf": "🧏 DEAF - Point to ear then cover with hand",
            "hard of hearing": "👂 HARD HEARING - Hand near ear, then hardness gesture",
            "speech impaired": "🗣️ SPEECH IMPAIRED - Point to mouth, negative shake",
            "need interpreter": "👥 NEED INTERPRETER - Need gesture, both hands alternating",

            # Assistance
            "can you help me": "🆘 CAN HELP ME - Question, help sign, point to self",
            "where is help desk": "📍 WHERE HELP DESK - Question, help sign, desk gesture",
            "need assistance": "🤝 NEED ASSISTANCE - Need gesture, help sign",

            # Information
            "do you speak sign language": "🧏 YOU SIGN - Question, point, sign language gesture",
            "i am learning asl": "📚 I LEARN ASL - Point, learn sign, ASL sign",
            "please write it down": "✍️ PLEASE WRITE - Please gesture then write on palm",
        }

    def get_word(self, word):
        """Get ASL sign for a word"""
        word_lower = word.lower().strip()
        if word_lower in self.common_words:
            return self.common_words[word_lower]
        return None

    def get_sentence(self, sentence):
        """Get ASL signs for a sentence"""
        sentence_lower = sentence.lower().strip()
        if sentence_lower in self.common_sentences:
            return self.common_sentences[sentence_lower]
        return None

    def get_special_needs(self, phrase):
        """Get ASL for special needs phrases"""
        phrase_lower = phrase.lower().strip()
        if phrase_lower in self.special_needs:
            return self.special_needs[phrase_lower]
        return None

    def search_phrases(self, keyword):
        """Search for phrases containing keyword"""
        results = []
        keyword_lower = keyword.lower()

        # Search in common words
        for word, sign in self.common_words.items():
            if keyword_lower in word:
                results.append((word, sign, "word"))

        # Search in sentences
        for sentence, sign in self.common_sentences.items():
            if keyword_lower in sentence:
                results.append((sentence, sign, "sentence"))

        # Search in special needs
        for phrase, sign in self.special_needs.items():
            if keyword_lower in phrase:
                results.append((phrase, sign, "special"))

        return results[:10]  # Return top 10 results

    def get_categories(self):
        """Get all available categories"""
        return {
            "greetings": ["hello", "hi", "good morning", "goodbye"],
            "basic_needs": ["water", "food", "toilet", "help", "medicine"],
            "feelings": ["happy", "sad", "angry", "tired", "love"],
            "questions": ["what", "who", "where", "when", "why", "how"],
            "family": ["mother", "father", "brother", "sister", "baby"],
            "emergency": ["fire", "police", "doctor", "emergency", "accident"],
            "daily": ["eat", "drink", "sleep", "work", "play"],
            "responses": ["yes", "no", "maybe", "okay", "good"],
            "special_needs": list(self.special_needs.keys())[:5]
        }