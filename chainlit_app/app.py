
import sys
import os
import time
import asyncio
import secrets
import threading

from pathlib import Path
from functools import lru_cache

import chainlit as cl

PROJECT = Path(__file__).resolve().parent.parent

sys.path.insert(
    0, str(PROJECT / "chatbot")
)

from emotion_engine import EmotionEngine
from explicit_emotion import HybridEmotionEngine
from secure_chatbot import DuyguChatbotV2
from reliability_engine import ReliabilityEngine


MODEL_LOCK = threading.Lock()


@lru_cache(maxsize=1)
def get_engine():

    return EmotionEngine(
        PROJECT,
        device="cpu"
    )


def create_bot():

    hybrid = HybridEmotionEngine(get_engine())

    bot = DuyguChatbotV2(
        PROJECT,
        hybrid,
        seed=42
    )

    bot.demo_hybrid_engine = hybrid

    return bot


def generate_reply(bot, text):

    with MODEL_LOCK:

        hybrid = bot.demo_hybrid_engine

        hybrid.last_analysis = None

        result = bot.respond(text)

        return result, hybrid.last_analysis


@cl.password_auth_callback
def authenticate(username, password):

    expected = os.environ.get(
        "DUYGUAI_DEMO_PASSWORD", ""
    )

    if (
        expected
        and username == "demo@duyguai.com"
        and secrets.compare_digest(
            password, expected
        )
    ):

        return cl.User(
            identifier="demo"
        )

    return None


@cl.set_starters
async def set_starters():

    return [

        cl.Starter(
            label="Mutluluk",
            message=(
                "Bugün çok güzel bir haber aldım."
            )
        ),

        cl.Starter(
            label="Sınav kaygısı",
            message=(
                "Yarınki sınav yüzünden "
                "çok endişeliyim."
            )
        ),

        cl.Starter(
            label="Üzüntü",
            message=(
                "Bugün kendimi biraz "
                "üzgün hissediyorum."
            )
        ),

        cl.Starter(
            label="DuyguAI hakkında",
            message="Sen kimsin?"
        )

    ]


@cl.on_chat_start
async def start():

    cl.user_session.set("bot", None)

    cl.user_session.set(
        "lock", asyncio.Lock()
    )

    cl.user_session.set(
        "turns", 0
    )


@cl.on_message
async def main(message: cl.Message):

    text = message.content.strip()

    lock = cl.user_session.get("lock")

    if lock is None:
        lock = asyncio.Lock()
        cl.user_session.set("lock", lock)

    async with lock:

        if not text:

            await cl.Message(
                content=(
                    "Lütfen bir örnek mesaj yazın."
                )
            ).send()

            return

        if text == "/reset":

            bot = cl.user_session.get("bot")

            if bot is not None:
                bot.reset()

            cl.user_session.set("turns", 0)

            await cl.Message(
                content="Sohbet bağlamı sıfırlandı."
            ).send()

            return

        # Avoid retaining detected personal
        # information in visible chat history.
        privacy = ReliabilityEngine().analyze(text)

        if privacy["privacy_indicator"]:

            message.content = (
                "[Kişisel bilgi gizlendi]"
            )

            await message.update()

        try:

            bot = cl.user_session.get("bot")

            if bot is None:

                bot = await asyncio.to_thread(
                    create_bot
                )

                cl.user_session.set(
                    "bot", bot
                )

            start_time = time.perf_counter()

            result, analysis = await asyncio.to_thread(
                generate_reply,
                bot,
                text
            )

            latency = (
                time.perf_counter() - start_time
            ) * 1000

            response = result["response"]


            if result.get("model_used"):

                emotion = result.get("emotion")

                confidence = result.get("confidence")

                source = (analysis or {}).get(
                    "source", "BERTurk"
                )

                response += "\n\n---\n\n"

                if source == "Explicit Emotion Rule":

                    response += (
                        f"**İfade edilen duygu:** "
                        f"{emotion}\n\n"
                        "Analiz yöntemi: Açık duygu ifadesi"
                    )

                elif result.get("uncertain"):

                    response += (
                        "**Duygu analizi:** Belirsiz\n\n"
                        "Analiz yöntemi: BERTurk"
                    )

                else:

                    response += (
                        f"**Olası duygu:** {emotion}\n\n"
                        "Analiz yöntemi: BERTurk"
                    )

                if (
                    source != "Explicit Emotion Rule"
                    and confidence is not None
                ):

                    response += (
                        f"\n\nModel skoru: "
                        f"%{confidence * 100:.1f}"
                    )

                response += (
                    f"\n\n*Yanıt süresi: "
                    f"{latency:.0f} ms*"
                )

                response += (
                    "\n\n*Bu analiz klinik "
                    "değerlendirme değildir.*"
                )

            await cl.Message(

                author="DuyguAI",

                content=response

            ).send()

            turns = cl.user_session.get(
                "turns"
            ) or 0

            cl.user_session.set(
                "turns", turns + 1
            )

        except Exception:

            await cl.Message(

                author="DuyguAI",

                content=(
                    "Yanıt oluşturulamadı. "
                    "Bu uygulama acil yardım "
                    "hizmeti değildir. "
                    "Acil tehlike varsa Türkiye'de "
                    "112'yi arayın."
                )

            ).send()


@cl.on_chat_end
async def end():

    bot = cl.user_session.get("bot")

    if bot is not None:

        bot.reset()

    cl.user_session.set("bot", None)
