"""Telegram command bot. AI replies and paid subscriptions are not implemented."""
import logging
import re
import os
import sys


class ConfigurationError(ValueError):
    """Invalid local configuration."""


class SafePollingError(RuntimeError):
    """Runtime failure with no upstream exception details."""


class FailClosedHandler:
    def handle(self, exception):
        raise SafePollingError("Telegram işlemi durduruldu.") from None


def create_bot(token=None, *, bot_factory=None):
    token = (token if token is not None else os.environ.get("TELEGRAM_BOT_TOKEN", "")).strip()
    if not re.fullmatch(r"[0-9]+:[A-Za-z0-9_-]+", token):
        raise ConfigurationError("TELEGRAM_BOT_TOKEN ortam değişkenini ayarlayın.")
    if bot_factory is None:
        from telebot import TeleBot
        bot_factory = TeleBot
    bot = bot_factory(token, threaded=False, exception_handler=FailClosedHandler())

    @bot.message_handler(commands=["start", "help"])
    def start(message):
        bot.reply_to(
            message,
            "👋 <b>Merhaba! Super AI Asistan'a hoş geldin.</b>\n\n"
            "Bu sürüm komut botudur. Yapay zekâ yanıtları henüz bağlı değildir.\n"
            "Üyelik durumunu görmek için /premium yazabilirsin.",
            parse_mode="HTML",
        )

    @bot.message_handler(commands=["premium"])
    def premium(message):
        bot.reply_to(
            message,
            "🌟 <b>Super AI Premium</b>\n\n"
            "Ücretli üyelik henüz kullanıma açılmadı. "
            "Ödeme doğrulama ve üyelik etkinleştirme sistemi hazır değildir.\n"
            "Lütfen bu bot üzerinden ödeme veya dekont göndermeyin.",
            parse_mode="HTML",
        )

    @bot.message_handler(content_types=["text"])
    def unsupported(message):
        bot.reply_to(
            message,
            "Yapay zekâ yanıt servisi henüz bağlı değil. "
            "Kullanılabilir komutlar: /start, /help ve /premium.",
        )

    return bot


def main():
    bot = None
    logger = logging.getLogger("TeleBot")
    previous_disabled = logger.disabled
    logger.disabled = True
    try:
        bot = create_bot()
        bot.polling(
            non_stop=False,
            timeout=20,
            long_polling_timeout=20,
            logger_level=None,
            allowed_updates=["message"],
        )
    except ConfigurationError:
        print("Bot başlatılamadı: TELEGRAM_BOT_TOKEN eksik veya geçersiz.", file=sys.stderr)
        return 2
    except ImportError:
        print("Bağımlılıklar eksik: pip install -r requirements.txt", file=sys.stderr)
        return 2
    except KeyboardInterrupt:
        return 0
    except Exception:
        print("Bot durduruldu: Telegram işlemi başarısız. Yapılandırmayı ve bağlantıyı kontrol edin.", file=sys.stderr)
        return 1
    finally:
        if bot is not None:
            try:
                bot.stop_bot()
            except Exception:
                print("Bot kaynakları kapatılamadı.", file=sys.stderr)
                logger.disabled = previous_disabled
                return 1
        logger.disabled = previous_disabled
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
