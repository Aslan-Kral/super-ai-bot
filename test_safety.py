import contextlib
import importlib
import io
import logging
import unittest
from unittest.mock import Mock, patch

import ai_bot
from test_ai_bot import FakeBot

TOKEN = "123456:FAKE_TEST_TOKEN"


class SafetyTests(unittest.TestCase):
    def test_invalid_tokens_never_construct_client(self):
        for token in ("", " ", "abc", "123:abc def", "123:abc\nxyz"):
            with self.subTest(token=token), self.assertRaises(ValueError):
                ai_bot.create_bot(token, bot_factory=lambda *a, **k: self.fail("client created"))

    def test_explicit_token_overrides_environment(self):
        with patch.dict("os.environ", {"TELEGRAM_BOT_TOKEN": "999:OTHER"}):
            self.assertEqual(ai_bot.create_bot(TOKEN, bot_factory=FakeBot).token, TOKEN)

    def test_import_has_no_network_or_client_side_effect(self):
        with patch("socket.socket", side_effect=AssertionError("network forbidden")):
            with patch("telebot.TeleBot", side_effect=AssertionError("client forbidden")):
                importlib.reload(ai_bot)

    def test_fail_closed_handler_does_not_report_raw_exception(self):
        with self.assertRaises(ai_bot.SafePollingError) as result:
            ai_bot.FailClosedHandler().handle(RuntimeError(TOKEN))
        self.assertNotIn(TOKEN, str(result.exception))
        self.assertTrue(result.exception.__suppress_context__)

    def test_runtime_failures_are_sanitized_and_cleanup_runs(self):
        for failure in (RuntimeError, ValueError, ConnectionError):
            bot = Mock()
            bot.polling.side_effect = failure(TOKEN)
            output = io.StringIO()
            with self.subTest(failure=failure), patch("ai_bot.create_bot", return_value=bot):
                with contextlib.redirect_stderr(output):
                    self.assertNotEqual(ai_bot.main(), 0)
            self.assertNotIn(TOKEN, output.getvalue())
            bot.stop_bot.assert_called_once()

    def test_missing_dependency_is_sanitized(self):
        with patch("ai_bot.create_bot", side_effect=ImportError(TOKEN)):
            with contextlib.redirect_stderr(io.StringIO()) as output:
                self.assertEqual(ai_bot.main(), 2)
        self.assertNotIn(TOKEN, output.getvalue())

    def test_interrupt_cleans_up_and_restores_logger(self):
        bot = Mock()
        bot.polling.side_effect = KeyboardInterrupt
        logger = logging.getLogger("TeleBot")
        previous = logger.disabled
        with patch("ai_bot.create_bot", return_value=bot):
            self.assertEqual(ai_bot.main(), 0)
        bot.stop_bot.assert_called_once()
        self.assertEqual(logger.disabled, previous)

    def test_cleanup_failure_is_sanitized(self):
        bot = Mock()
        bot.stop_bot.side_effect = RuntimeError(TOKEN)
        with patch("ai_bot.create_bot", return_value=bot):
            with contextlib.redirect_stderr(io.StringIO()) as output:
                self.assertEqual(ai_bot.main(), 1)
        self.assertNotIn(TOKEN, output.getvalue())


class RealClientOfflineTests(unittest.TestCase):
    def test_real_dispatch_and_api_failure_without_network(self):
        from telebot import apihelper, types
        with patch("socket.socket", side_effect=AssertionError("network forbidden")):
            bot = ai_bot.create_bot(TOKEN)
            self.assertFalse(bot.threaded)
            with patch.object(bot, "reply_to") as reply:
                for command, expected in (("/start", "henüz bağlı değildir"),
                                          ("/help", "henüz bağlı değildir"),
                                          ("/premium", "henüz kullanıma açılmadı"),
                                          ("Merhaba", "henüz bağlı değil")):
                    message = types.Message.de_json({
                        "message_id": 1, "date": 0,
                        "chat": {"id": 1, "type": "private"}, "text": command})
                    bot.process_new_messages([message])
                    self.assertIn(expected, reply.call_args.args[1])
                    self.assertNotRegex(reply.call_args.args[1], r"TR\d{2}|99 TL|Sınırsız")
            bot._user = types.User(123456, False, "Offline", username="offline_bot")
            with patch.object(bot, "get_updates", side_effect=apihelper.ApiException(TOKEN, "offline", None)):
                with self.assertRaises(ai_bot.SafePollingError):
                    bot.polling(non_stop=False, interval=0, timeout=1, logger_level=None)
            bot.stop_bot()


if __name__ == "__main__":
    unittest.main()
