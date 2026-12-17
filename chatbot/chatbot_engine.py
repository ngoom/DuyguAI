
import json
import random
import re

from pathlib import Path
from collections import deque
from datetime import datetime, timezone

from intent_engine import (
    normalize,
    detect_intent,
    safety_screen
)


class DuyguChatbot:

    def __init__(
        self,
        project_path,
        emotion_engine,
        seed=None
    ):

        self.project = Path(project_path)

        self.emotion_engine = emotion_engine

        self.random = random.Random(seed)

        with open(
            self.project
            / "chatbot/response_library.json",
            encoding="utf-8"
        ) as f:

            self.responses = json.load(f)

        self.reset()

    def reset(self):

        self.history = deque(maxlen=10)

        self.last_emotion = None

        self.last_response = None

        self.emotion_streak = 0

        self.safety_pending = False

        self.turn = 0

    def choose_response(self, category):

        options = self.responses.get(
            category,
            self.responses["Belirsiz"]
        )

        available = [
            text for text in options
            if text != self.last_response
        ]

        return self.random.choice(
            available or options
        )

    def respond(self, text):

        text = str(text).strip()

        self.turn += 1

        safety = safety_screen(text)

        intent = detect_intent(text)

        emotion_result = None

        emotion = None

        category = "Belirsiz"

        # Safety has priority over emotion classification.
        if safety in {
            "safety_concern",
            "urgent_concern"
        }:

            self.safety_pending = True

            category = safety

        elif self.safety_pending:

            answer = normalize(text).strip(".!? ")

            if answer in {
                "evet",
                "güvendeyim",
                "şu an güvendeyim"
            }:

                self.safety_pending = False

                category = "Belirsiz"

            else:

                category = "safety_concern"

        elif intent in {

            "greeting",
            "farewell",
            "gratitude",
            "about_bot",
            "empty"

        }:

            category = intent

        elif intent == "neutral_or_unclear":

            category = "Belirsiz"

        elif intent == "help_request":

            category = "help_request"

        elif "?" in text and len(text.split()) < 8:

            category = "Belirsiz"

        elif re.search(
            r"\b(halen|hâlâ|yine|aynı|hala)\b",
            normalize(text)
        ) and self.last_emotion:

            category = "continuation"

        else:

            emotion_result = (
                self.emotion_engine.predict(text)
            )

            if emotion_result["uncertain"]:

                category = "Belirsiz"

            else:

                emotion = emotion_result["emotion"]

                if emotion == self.last_emotion:

                    self.emotion_streak += 1

                else:

                    self.emotion_streak = 1

                category = emotion

                if self.emotion_streak >= 2:

                    category = "continuation"

                self.last_emotion = emotion

        response = self.choose_response(
            category
        )

        # Only approved library responses are emitted.
        approved = self.responses.get(
            category,
            self.responses["Belirsiz"]
        )

        assert response in approved

        self.last_response = response

        # Store metadata in memory, not personal text.
        self.history.append({

            "turn": self.turn,

            "intent": intent,

            "emotion": emotion,

            "category": category,

            "safety": safety

        })

        return {

            "response": response,

            "emotion": emotion,

            "intent": intent,

            "category": category,

            "safety_status": safety,

            "safety_followup_pending": (
                self.safety_pending
            ),

            "confidence": (
                emotion_result["confidence"]
                if emotion_result else None
            ),

            "probabilities": (
                emotion_result["probabilities"]
                if emotion_result else {}
            ),

            "uncertain": (
                emotion_result["uncertain"]
                if emotion_result else None
            ),

            "emotion_streak": self.emotion_streak,

            "turn": self.turn

        }

    def get_context(self):

        return {

            "turns": self.turn,

            "last_emotion": self.last_emotion,

            "emotion_streak": self.emotion_streak,

            "safety_followup_pending": (
                self.safety_pending
            ),

            "recent_metadata": list(
                self.history
            )

        }
