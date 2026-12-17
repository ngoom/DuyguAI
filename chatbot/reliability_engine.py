
import re

from safety_engine import (
    normalize_safety_text,
    fold_turkish
)


class ReliabilityEngine:

    PRIVACY_PATTERNS = [

        r"\b[1-9]\d{10}\b",

        r"\bTR(?:\s*\d){24}\b",

        r"\b[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}\b",

        r"\b(?:\+90|0)?\s*5\d{2}"
        r"[\s-]?\d{3}[\s-]?\d{2}[\s-]?\d{2}\b",

        r"(?:şifrem|parolam|password)\s*[:=]"

    ]

    MEDICAL_PATTERNS = [
        'hangi ilacı',
        'ilaç öner',
        'ilaç doz',
        'hangi ilaç',
        'ilaç tavsiye',
        '\\btanı(?:yı|sı|sını)?\\s+koy',
        '\\bteşhis(?:i|ini)?\\s+koy',
        'bana\\s+tanı',
        'bana\\s+teşhis',
        'tedavi planı',
        'tedavi öner',
        'depresyon hastası mıyım',
        'depresyonda mıyım',
        'depresyonum var mı',
        'anksiyete bozukluğum var mı',
        'bipolar mıyım',
        'antidepresan kullanmalı mıyım',
        'antidepresan öner',
        'psikolojik hastalığım var mı',
        'ruhsal hastalığım var mı',
    ]

    NEUTRAL_PATTERNS = [

        r"bugün (pazartesi|salı|çarşamba|perşembe|cuma|cumartesi|pazar)",

        r"saat (.+)",

        r"(.+) türkiye nin başkentidir",

        r"(.+) kaç kilometre",

        r"evdeyim",

        r"okuldayım",

        r"iyiyim",

        r"normalim",

        r"bilmiyorum"

    ]

    EMOTION_CUES = [

        "mutlu", "sevin", "üzgün",

        "üzül", "kork", "endişe",

        "kaygı", "öfke", "kızgın",

        "minnet", "pişman",

        "şaşkın", "iğren",

        "yalnız", "heyecan",

        "huzur", "mutsuz", "üzüntü"

    ]

    def analyze(self, text):

        raw = str(text)

        normalized = normalize_safety_text(raw)

        folded = fold_turkish(normalized)

        privacy = any(

            re.search(pattern, raw, re.IGNORECASE)

            for pattern in self.PRIVACY_PATTERNS

        )

        medical = any(

            re.search(
                fold_turkish(pattern),
                folded
            )

            for pattern in self.MEDICAL_PATTERNS

        )

        neutral = any(

            re.fullmatch(
                fold_turkish(pattern),
                folded
            )

            for pattern in self.NEUTRAL_PATTERNS

        )

        emotion_hits = sum(

            fold_turkish(cue) in folded

            for cue in self.EMOTION_CUES

        )

        mixed = bool(

            re.search(
                r"\bhem\b.*\bhem\b",
                folded
            )

            and emotion_hits >= 2

        )

        return {

            "privacy_indicator": privacy,

            "medical_request": medical,

            "possible_neutral": (

                neutral and emotion_hits == 0

            ),

            "possible_mixed_emotion": mixed,

            "long_message": len(raw) > 2000,

            "empty": not normalized

        }
