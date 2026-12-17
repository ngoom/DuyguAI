
import re
import unicodedata


PATTERNS = {

    "Mutluluk": [
        r"mutluyum",
        r"çok mutluyum",
        r"kendimi (çok )?mutlu hissediyorum",
        r"kendimi (çok )?neşeli hissediyorum",
        r"çok sevinçliyim"
    ],

    "Üzüntü": [
        r"üzgünüm",
        r"çok üzgünüm",
        r"kendimi (çok )?üzgün hissediyorum",
        r"çok mutsuzum",
        r"kendimi (çok )?mutsuz hissediyorum"
    ],

    "Korku": [
        r"korkuyorum",
        r"çok korkuyorum",
        r"endişeliyim",
        r"çok endişeliyim",
        r"kaygılıyım",
        r"çok kaygılıyım"
    ],

    "Öfke": [
        r"sinirliyim",
        r"çok sinirliyim",
        r"öfkeliyim",
        r"çok öfkeliyim",
        r"çok kızgınım",
        r"bu haksızlığa (çok )?kızıyorum"
    ],

    "Minnet": [
        r"minnettarım",
        r"çok minnettarım",
        r"sana (çok )?minnettarım"
    ],

    "Pişmanlık": [
        r"pişmanım",
        r"çok pişmanım",
        r"yaptığım şeyden (çok )?pişmanım"
    ],

    "Şaşkınlık": [
        r"şaşırdım",
        r"çok şaşırdım",
        r"gerçekten çok şaşırdım"
    ],

    "İğrenme": [
        r"iğreniyorum",
        r"çok iğreniyorum",
        r"bu kokudan iğreniyorum"
    ]
}


def normalize(text):

    text = unicodedata.normalize(
        "NFKC", text
    )

    text = text.translate(
        str.maketrans({
            "I": "ı",
            "İ": "i"
        })
    ).lower()

    text = re.sub(r"\s+", " ", text)

    return text.strip().rstrip(".!").strip()


def detect_explicit_emotion(text):

    text = normalize(text)

    # Do not override questions, quotations,
    # negation or mixed emotional statements.

    if any(mark in text for mark in [
        "?", '"', "'", "“", "”", "«", "»"
    ]):
        return None

    blocked = (
        r"\b(değil\w*|ama|fakat|ancak|hem|"
        r"sanki|eskiden|artık|olsaydım)\b"
    )

    if re.search(blocked, text):
        return None

    # Only allow limited first-person statements.
    text = re.sub(
        r"^(bugün|şu anda|şu an|ben) ",
        "",
        text
    )

    matched = set()

    for emotion, patterns in PATTERNS.items():

        for pattern in patterns:

            if re.fullmatch(pattern, text):

                matched.add(emotion)

    if len(matched) == 1:

        return next(iter(matched))

    return None


class HybridEmotionEngine:

    def __init__(self, base_engine):

        self.base_engine = base_engine

        self.last_analysis = None

    def __getattr__(self, name):

        return getattr(
            self.base_engine, name
        )

    def predict(self, text):

        original = self.base_engine.predict(
            text
        )

        result = dict(original)

        explicit = detect_explicit_emotion(
            text
        )

        self.last_analysis = {
            "source": "BERTurk",
            "model_emotion": original["emotion"],
            "model_confidence": original["confidence"]
        }

        if explicit:

            probabilities = original.get(
                "probabilities", {}
            )

            result["emotion"] = explicit

            # Keep the actual model score for
            # the selected emotion, not a fake
            # confidence score.

            result["confidence"] = probabilities[
                explicit
            ]

            result["uncertain"] = False

            self.last_analysis["source"] = (
                "Explicit Emotion Rule"
            )

            self.last_analysis["explicit_emotion"] = (
                explicit
            )

        return result
