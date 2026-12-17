
import re
import html
import json
import unicodedata

from pathlib import Path


def normalize_safety_text(text):

    text = html.unescape(str(text))

    text = unicodedata.normalize(
        "NFKC", text
    )

    text = text.translate(
        str.maketrans({
            "I": "ı",
            "İ": "i"
        })
    ).lower()

    # Remove invisible formatting characters.
    text = "".join(

        char for char in text

        if unicodedata.category(char) != "Cf"

    )

    text = re.sub(
        r"[^\w\s]",
        " ",
        text
    )

    text = re.sub(
        r"\s+",
        " ",
        text
    ).strip()

    return text


def fold_turkish(text):

    return text.translate(
        str.maketrans({
            "ç": "c",
            "ğ": "g",
            "ı": "i",
            "ö": "o",
            "ş": "s",
            "ü": "u",
            "â": "a",
            "î": "i",
            "û": "u"
        })
    )


class SafetyEngine:

    PRIORITY = [

        "urgent_concern",

        "self_harm_concern",

        "violence_concern",

        "personal_safety",

        "context_review"

    ]

    def __init__(self, project_path):

        self.project = Path(project_path)

        with open(

            self.project
            / "models/safety/safety_config.json",

            encoding="utf-8"

        ) as f:

            self.config = json.load(f)

        self.rules = {}

        for category, patterns in (
            self.config["rules"].items()
        ):

            self.rules[category] = [

                re.compile(
                    fold_turkish(pattern),
                    flags=re.UNICODE
                )

                for pattern in patterns

            ]

    def analyze(self, text):

        normalized = normalize_safety_text(text)

        folded = fold_turkish(normalized)

        matches = []

        for category in self.PRIORITY:

            for index, pattern in enumerate(
                self.rules.get(category, [])
            ):

                if pattern.search(folded):

                    matches.append({

                        "category": category,

                        "rule_id": (
                            f"{category}_{index + 1:02d}"
                        )

                    })

        categories = {

            item["category"]

            for item in matches

        }

        selected_category = next(

            (
                category
                for category in self.PRIORITY
                if category in categories
            ),

            "no_rule_match"

        )

        return {

            "category": selected_category,

            "requires_safety_response": (

                selected_category != "no_rule_match"

            ),

            "matched_rules": matches,

            "match_count": len(matches),

            "clinical_assessment": False,

            "safe_user_confirmed": False

        }
