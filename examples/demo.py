"""Offline teaching example. Both Telegram and inference are simulated."""
import asyncio
from typing import Protocol


class Responder(Protocol):
    async def answer(self, question: str) -> str:
        ...


class MockModel:
    async def answer(self, question: str) -> str:
        await asyncio.sleep(0)
        if "hours" in question.casefold():
            return "The demo studio opens at 10 AM on Saturdays."
        return "I only know the studio hours in this demo."


async def handle(update: dict, model: Responder) -> list[dict]:
    """Turn a Telegram-shaped fixture into simulated sendMessage operations."""
    message = update.get("message") or {}
    chat = message.get("chat") or {}
    text = message.get("text")
    if chat.get("type") != "private" or not isinstance(text, str) or not text.strip():
        return []
    if text.strip() == "/start":
        reply = "Welcome! Ask about our studio hours."
    else:
        reply = await model.answer(text.strip())
    return [{"method": "sendMessage", "text": reply}]


async def main() -> None:
    model = MockModel()
    for question in ("/start", "What are your Saturday hours?", "Can I book a visit?"):
        update = {"message": {"chat": {"type": "private"}, "text": question}}
        print("Visitor  |", question)
        for action in await handle(update, model):
            print("Bot      |", action["text"])


if __name__ == "__main__":
    asyncio.run(main())
