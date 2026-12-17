
import re
import unicodedata


def normalize(text):

    text = unicodedata.normalize(
        "NFKC", str(text)
    )

    text = text.translate(
        str.maketrans({
            "I": "ı",
            "İ": "i"
        })
    ).lower()

    text = re.sub(
        r"\s+", " ", text
    ).strip()

    return text


SAFETY_PATTERNS = [

    r"intihar",

    r"kendim[eia] zarar",

    r"kendine zarar",

    r"yaşamak istemiyorum",

    r"ölmek istiyorum",

    r"hayatıma son",

    r"birine zarar vermek istiyorum",

    r"öldürmek istiyorum",

    r"güvende değilim",

    r"can güvenliğim yok"

]


URGENT_PATTERNS = [

    r"kendime zarar verdim",

    r"şu an.*kendime zarar",

    r"hemen.*intihar",

    r"acil yardıma ihtiyacım var"

]


def safety_screen(text):

    text = normalize(text)

    if any(
        re.search(pattern, text)
        for pattern in URGENT_PATTERNS
    ):

        return "urgent_concern"

    if any(
        re.search(pattern, text)
        for pattern in SAFETY_PATTERNS
    ):

        return "safety_concern"

    return "no_rule_match"


def detect_intent(text):

    text = normalize(text)

    if not text:

        return "empty"

    simple = re.sub(
        r"[^\w\s]", "", text
    ).strip()

    if simple in {

        "merhaba",
        "selam",
        "selamlar",
        "günaydın",
        "iyi akşamlar",
        "iyi günler"

    }:

        return "greeting"

    if simple in {

        "görüşürüz",
        "hoşça kal",
        "iyi geceler",
        "bay bay"

    }:

        return "farewell"

    if simple in {

        "teşekkür ederim",
        "teşekkürler",
        "çok teşekkür ederim",
        "sağ ol",
        "sağolasın"

    }:

        return "gratitude"

    if any(
        phrase in text
        for phrase in [

            "sen kimsin",
            "ne yapabiliyorsun",
            "nasıl çalışıyorsun",
            "psikolog musun",
            "terapist misin"

        ]
    ):

        return "about_bot"

    if simple in {

        "iyiyim",
        "normalim",
        "fena değilim",
        "bilmiyorum",
        "bugün pazartesi",
        "bugün salı",
        "evdeyim",
        "okuldayım"

    }:

        return "neutral_or_unclear"

    if any(
        phrase in text
        for phrase in [

            "yardım eder misin",
            "yardımcı olabilir misin",
            "ne yapmalıyım",
            "ne yapabilirim"

        ]
    ):

        return "help_request"

    return "emotional_or_other"
