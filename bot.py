import asyncio
import logging
from datetime import datetime
from telegram import Bot
from telegram.constants import ParseMode
from checker import get_blocked_items
from storage import load_state, save_state
from config import BOT_TOKEN, CHAT_ID, CHECK_INTERVAL

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.FileHandler("bot.log"),
        logging.StreamHandler()
    ]
)
log = logging.getLogger(__name__)

bot = Bot(token=BOT_TOKEN)


async def send_blocked_notification(item: dict):
    errors_text = "\n".join(f"• {e}" for e in item["errors"]) if item["errors"] else "• Причина не указана"
    msg = (
        f"🚫 *Товар заблокирован\!*\n\n"
        f"📦 Артикул: `{item['vendorCode']}`\n"
        f"🆔 nmID: `{item['nmID']}`\n"
        f"📝 Название: {escape(item['title'])}\n\n"
        f"⚠️ *Причина:*\n{errors_text}\n\n"
        f"🕐 {datetime.now().strftime('%d.%m.%Y %H:%M')}"
    )
    await bot.send_message(chat_id=CHAT_ID, text=msg, parse_mode=ParseMode.MARKDOWN_V2)


async def send_unblocked_notification(item: dict):
    msg = (
        f"✅ *Товар разблокирован\!*\n\n"
        f"📦 Артикул: `{item['vendorCode']}`\n"
        f"🆔 nmID: `{item['nmID']}`\n"
        f"📝 Название: {escape(item['title'])}\n\n"
        f"🕐 {datetime.now().strftime('%d.%m.%Y %H:%M')}"
    )
    await bot.send_message(chat_id=CHAT_ID, text=msg, parse_mode=ParseMode.MARKDOWN_V2)


def escape(text: str) -> str:
    """Экранирование спецсимволов для MarkdownV2"""
    special = r"_*[]()~`>#+-=|{}.!"
    return "".join(f"\\{c}" if c in special else c for c in str(text))


async def run():
    log.info("Бот запущен. Начинаем мониторинг блокировок WB...")
    await bot.send_message(
        chat_id=CHAT_ID,
        text="🤖 *Бот запущен\!*\nМониторинг блокировок Wildberries активен\\.",
        parse_mode=ParseMode.MARKDOWN_V2
    )

    while True:
        try:
            log.info("Проверяем блокировки...")
            current_blocked = get_blocked_items()
            current_ids = {item["nmID"]: item for item in current_blocked}

            known_state = load_state()  # dict: {nmID: item}

            # Новые блокировки
            new_blocked = [item for nmid, item in current_ids.items() if nmid not in known_state]
            # Разблокированные
            unblocked = [item for nmid, item in known_state.items() if nmid not in current_ids]

            for item in new_blocked:
                log.info(f"Новая блокировка: nmID={item['nmID']}, vendorCode={item['vendorCode']}")
                await send_blocked_notification(item)

            for item in unblocked:
                log.info(f"Разблокирован: nmID={item['nmID']}, vendorCode={item['vendorCode']}")
                await send_unblocked_notification(item)

            save_state(current_ids)

        except Exception as e:
            log.error(f"Ошибка при проверке: {e}", exc_info=True)
            try:
                await bot.send_message(
                    chat_id=CHAT_ID,
                    text=f"❌ Ошибка при проверке WB:\n`{escape(str(e))}`",
                    parse_mode=ParseMode.MARKDOWN_V2
                )
            except Exception:
                pass

        await asyncio.sleep(CHECK_INTERVAL)


if __name__ == "__main__":
    asyncio.run(run())
