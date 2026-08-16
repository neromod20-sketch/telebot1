"""Telegram anonymous message relay bot with anonymous replies."""

import logging
import os
import time

import telebot


RECIPIENT_IDS = (
    1435750065,  # صديقة 1
    6401579337,  # صديقة 2
    1246182816,  # صديقة 3
)

# Maps each recipient's copy of a message to its original sender.
# Message IDs are only unique within a chat, so the recipient chat ID is
# part of the key as well.
reply_targets: dict[tuple[int, int], int] = {}


def build_bot() -> telebot.TeleBot:
    """Create the Telegram bot from the configured secret."""
    token = os.getenv("TELEGRAM_BOT_TOKEN")
    if not token:
        raise RuntimeError(
            "TELEGRAM_BOT_TOKEN is not configured. "
            "Add it to Replit Secrets before starting the bot."
        )

    return telebot.TeleBot(token)


bot = build_bot()


@bot.message_handler(content_types=["text"])
def handle_message(message: telebot.types.Message) -> None:
    """Handle anonymous messages and anonymous replies."""
    sender_id = message.from_user.id

    if sender_id in RECIPIENT_IDS and message.reply_to_message:
        reply_key = (message.chat.id, message.reply_to_message.message_id)
        target_user_id = reply_targets.get(reply_key)

        if target_user_id is not None:
            try:
                bot.send_message(
                    target_user_id,
                    f"📩 رد مجهول:\n\n{message.text or ''}",
                )
                bot.send_message(
                    message.chat.id,
                    "✅ تم إرسال ردك بشكل مجهول.",
                )
            except Exception:
                logging.exception(
                    "Could not send anonymous reply from recipient %s",
                    sender_id,
                )
            return

    anonymous_text = f"📩 رسالة مجهولة:\n\n{message.text or ''}"

    for recipient_id in RECIPIENT_IDS:
        try:
            sent_message = bot.send_message(recipient_id, anonymous_text)
            reply_targets[(sent_message.chat.id, sent_message.message_id)] = sender_id
        except Exception:
            logging.exception("Could not send a message to recipient %s", recipient_id)


def run() -> None:
    """Start polling Telegram for new messages."""
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(message)s",
    )
    logging.info("Telegram relay bot is starting")

    # Keep the process alive and retry after temporary Telegram/network
    # failures. This is complementary to Replit's VM deployment, which keeps
    # the process running when the development workspace is closed.
    while True:
        try:
            bot.infinity_polling(
                timeout=30,
                long_polling_timeout=30,
                allowed_updates=["message"],
                skip_pending=True,
            )
            logging.warning("Telegram polling stopped; reconnecting shortly")
        except KeyboardInterrupt:
            logging.info("Telegram relay bot stopped")
            return
        except Exception:
            logging.exception(
                "Telegram polling connection lost; retrying in 5 seconds"
            )

        time.sleep(5)


if __name__ == "__main__":
    run()