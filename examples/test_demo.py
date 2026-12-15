import unittest
from unittest.mock import AsyncMock

from demo import handle


class HandlerTests(unittest.IsolatedAsyncioTestCase):
    async def test_ignored_updates(self):
        model = AsyncMock()
        for event in ({}, {"chat": {"type": "group"}, "text": "hello"},
                      {"chat": {"type": "private"}, "text": "  "}):
            self.assertEqual(await handle({"message": event}, model), [])
        model.answer.assert_not_awaited()

    async def test_command_skips_model(self):
        model = AsyncMock()
        event = {"message": {"chat": {"type": "private"}, "text": "/start"}}
        self.assertTrue((await handle(event, model))[0]["text"].startswith("Welcome"))
        model.answer.assert_not_awaited()

    async def test_model_reply(self):
        model = AsyncMock()
        model.answer.return_value = "Saturday"
        event = {"message": {"chat": {"type": "private"}, "text": " When? "}}
        self.assertEqual(await handle(event, model),
                         [{"method": "sendMessage", "text": "Saturday"}])
        model.answer.assert_awaited_once_with("When?")
