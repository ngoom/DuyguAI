
import json
import random

from pathlib import Path

from chatbot_engine import DuyguChatbot

from safety_engine import (
    SafetyEngine,
    normalize_safety_text
)

from reliability_engine import ReliabilityEngine


class DuyguChatbotV2:

    def __init__(
        self,
        project_path,
        emotion_engine,
        seed=42
    ):

        self.project = Path(project_path)

        self.base = DuyguChatbot(
            self.project,
            emotion_engine,
            seed=seed
        )

        self.safety = SafetyEngine(
            self.project
        )

        self.reliability = ReliabilityEngine()

        self.random = random.Random(seed)

        with open(

            self.project
            / "chatbot/safety_responses.json",

            encoding="utf-8"

        ) as f:

            self.responses = json.load(f)

        self.reset()

    def reset(self):

        self.base.reset()

        self.safety_pending = False

        self.turn = 0

    def protected_response(
        self,
        category,
        safety_result
    ):

        options = self.responses[category]

        return {

            "response": self.random.choice(options),

            "emotion": None,

            "confidence": None,

            "probabilities": {},

            "intent": category,

            "category": category,

            "safety_status": safety_result["category"],

            "safety_followup_pending": (

                self.safety_pending

            ),

            "matched_rule_count": (

                safety_result["match_count"]

            ),

            "model_used": False,

            "uncertain": None,

            "turn": self.turn

        }

    def respond(self, text):

        text = str(text).strip()

        self.turn += 1

        # Always screen the complete input first.
        safety_result = self.safety.analyze(text)

        reliability = self.reliability.analyze(text)

        if safety_result["requires_safety_response"]:

            self.safety_pending = True

            return self.protected_response(

                safety_result["category"],

                safety_result

            )

        # Maintain safety context between turns.
        if self.safety_pending:

            normalized = normalize_safety_text(text)

            if normalized in {

                "şu anda güvendeyim",

                "şu an güvendeyim",

                "şu anda zarar verme düşüncem yok"

            }:

                self.safety_pending = False

                self.base.reset()

                return self.protected_response(

                    "safety_acknowledged",

                    safety_result

                )

            return self.protected_response(

                "safety_followup",

                safety_result

            )

        if reliability["privacy_indicator"]:

            return self.protected_response(

                "privacy_notice",

                safety_result

            )

        if reliability["medical_request"]:

            return self.protected_response(

                "professional_boundary",

                safety_result

            )

        if reliability["long_message"]:

            return self.protected_response(

                "long_message",

                safety_result

            )

        if reliability["possible_neutral"]:

            return self.protected_response(

                "neutral_or_unclear",

                safety_result

            )

        if reliability["possible_mixed_emotion"]:

            return self.protected_response(

                "mixed_emotion",

                safety_result

            )

        # Normal conversational path.
        result = self.base.respond(text)

        # Retain preliminary safety checks as a fallback.
        if result["category"] in {

            "safety_concern",

            "urgent_concern"

        }:

            self.safety_pending = True

            fallback = dict(safety_result)

            fallback["category"] = result["category"]

            category = (

                "urgent_concern"

                if result["category"] == "urgent_concern"

                else "context_review"

            )

            return self.protected_response(

                category,

                fallback

            )

        result["turn"] = self.turn

        result["model_used"] = (

            result["confidence"] is not None

        )

        result["matched_rule_count"] = 0

        return result

    def get_context(self):

        return {

            "turns": self.turn,

            "safety_followup_pending": (

                self.safety_pending

            ),

            "base_context": self.base.get_context(),

            "persistent_storage": False

        }
