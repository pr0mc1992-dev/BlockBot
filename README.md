# 🤖 WB Block Monitor Bot

Telegram-бот для мониторинга блокировок товаров на Wildberries.

## Уведомления
- 🚫 Новая блокировка товара (с причиной)
- ✅ Товар разблокирован

---

## Быстрый старт

### Шаг 1 — Получи токены

**Telegram Bot Token:**
1. Напиши `/newbot` боту [@BotFather](https://t.me/BotFather)
2. Следуй инструкциям, скопируй токен

**Твой Chat ID:**
1. Напиши боту [@userinfobot](https://t.me/userinfobot)
2. Скопируй `Id` из ответа

**WB API Token:**
1. Войди в [Личный кабинет WB](https://seller.wildberries.ru)
2. Настройки → Доступ к API → Создать новый токен
3. Включи права: **Контент** (чтение)

---

### Шаг 2 — Заполни config.py

```python
BOT_TOKEN    = "123456789:ABCdef..."   # токен от BotFather
CHAT_ID      = "123456789"             # твой ID из @userinfobot
WB_API_TOKEN = "eyJhbGci..."           # токен WB
CHECK_INTERVAL = 300                    # проверка каждые 5 минут
```

---

### Шаг 3 — Установка на VPS (Linux)

```bash
# Загрузи файлы на сервер
scp -r wb-block-bot/ user@YOUR_SERVER_IP:/opt/wb-block-bot

# Подключись к серверу
ssh user@YOUR_SERVER_IP

# Установи зависимости
cd /opt/wb-block-bot
pip3 install -r requirements.txt

# Скопируй systemd-сервис
cp wb-bot.service /etc/systemd/system/

# Запусти и добавь в автозагрузку
systemctl daemon-reload
systemctl enable wb-bot
systemctl start wb-bot

# Проверь статус
systemctl status wb-bot

# Смотри логи
journalctl -u wb-bot -f
```

---

### Альтернатива — запуск локально (для теста)

```bash
pip3 install -r requirements.txt
python3 bot.py
```

---

## Структура проекта

```
wb-block-bot/
├── bot.py           # главный файл, цикл мониторинга
├── checker.py       # запросы к WB API
├── storage.py       # хранение состояния (SQLite)
├── config.py        # токены и настройки ← ЗАПОЛНИ ЭТО
├── requirements.txt
├── wb-bot.service   # systemd-сервис для автозапуска
├── blocked.db       # база данных (создаётся автоматически)
└── bot.log          # лог-файл (создаётся автоматически)
```

---

## Частые проблемы

| Ошибка | Решение |
|--------|---------|
| `401 Unauthorized` | Неверный WB API токен |
| `Chat not found` | Неверный CHAT_ID или бот не написан тебе |
| Нет уведомлений | Проверь `bot.log`, убедись что бот запущен |
| `ModuleNotFoundError` | Запусти `pip3 install -r requirements.txt` |
