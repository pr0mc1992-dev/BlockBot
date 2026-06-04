import requests
import logging
from config import WB_API_TOKEN

log = logging.getLogger(__name__)

CARDS_URL = "https://content-api.wildberries.ru/content/v2/cards/list"


def get_blocked_items() -> list[dict]:
    """
    Получает все товары с WB и возвращает только заблокированные.
    Использует пагинацию для обхода всего каталога.
    """
    headers = {"Authorization": WB_API_TOKEN}
    blocked = []
    cursor = {}
    page = 1

    while True:
        payload = {
            "settings": {
                "cursor": {**cursor, "limit": 100},
                "filter": {"withPhoto": -1}
            }
        }

        try:
            resp = requests.post(CARDS_URL, headers=headers, json=payload, timeout=30)
            resp.raise_for_status()
        except requests.exceptions.HTTPError as e:
            if resp.status_code == 401:
                raise Exception("Неверный WB API токен. Проверь config.py") from e
            raise

        data = resp.json()
        cards = data.get("cards", [])
        log.info(f"Страница {page}: получено {len(cards)} товаров")

        for card in cards:
            if _is_blocked(card):
                blocked.append(_extract(card))

        cur = data.get("cursor", {})
        total = cur.get("total", 0)

        # Если получили меньше 100 — это последняя страница
        if len(cards) < 100:
            break

        cursor = {
            "updatedAt": cur.get("updatedAt"),
            "nmID": cur.get("nmID")
        }
        page += 1

    log.info(f"Итого заблокировано: {len(blocked)} товаров")
    return blocked


def _is_blocked(card: dict) -> bool:
    """Проверяет, заблокирован ли товар по различным признакам"""
    # Явные ошибки контента
    if card.get("errors"):
        return True

    # Статус модерации
    moderation = card.get("moderation", {})
    if moderation.get("status") in ("rejected", "banned"):
        return True

    # Запрет к продаже
    if card.get("sellForbidden") is True:
        return True

    return False


def _extract(card: dict) -> dict:
    """Извлекает нужные поля из карточки товара"""
    # Собираем все ошибки
    errors = []

    raw_errors = card.get("errors", [])
    if isinstance(raw_errors, list):
        for e in raw_errors:
            if isinstance(e, str):
                errors.append(e)
            elif isinstance(e, dict):
                errors.append(e.get("description") or e.get("message") or str(e))

    moderation = card.get("moderation", {})
    if moderation.get("status") in ("rejected", "banned"):
        reason = moderation.get("reason") or moderation.get("comment", "")
        errors.append(f"Модерация: {reason}" if reason else "Отклонено модерацией")

    if card.get("sellForbidden"):
        errors.append("Продажа запрещена")

    # Название из sizes или напрямую
    title = card.get("title") or card.get("subjectName") or "Без названия"

    return {
        "nmID": card.get("nmID"),
        "vendorCode": card.get("vendorCode", "—"),
        "title": title,
        "errors": errors
    }
