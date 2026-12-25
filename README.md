# SilenceProtect

Бот-«спасатель»: при добавлении на сервер сохраняет шаблон, полностью
зачищает структуру (каналы, роли, события, эмодзи, стикеры, автомод,
вебхуки, инвайты), переименовывает сервер, создаёт событие, рассылает
embed через вебхук по каналам-маркерам `saved-online!✅` и отправляет
отчёты на лог-сервер.

## Установка

1. Python **3.10+**
2. `pip install -r requirements.txt`
3. Скопировать `.env.example` → `.env` и заполнить:

| Переменная | Описание |
|---|---|
| `DISCORD_TOKEN` | Токен бота |
| `CLIENT_ID` | Application ID (для OAuth-ссылки) |
| `LOG_GUILD_ID` | ID лог-сервера |
| `LOG_CHANNEL_ID` | ID канала для отчёта с шаблоном |
| `NOTIFY_GUILD_ID` | ID сервера уведомлений |
| `NOTIFY_CHANNEL_ID` | ID канала уведомлений |
| `BACKUP_INVITE` | Ссылка на сервер с данными |
| `NEW_GUILD_NAME` | Новое имя сервера |
| `EVENT_NAME` | Название события |
| `WEBHOOK_NAME` | Имя вебхука для рассылки |
| `MARKER_CHANNELS` | Кол-во каналов `saved-online!✅` |
| `MESSAGES_PER_CHANNEL` | Кол-во сообщений в каждом канале |
| `EVENT_DURATION_HOURS` | Длительность события |
| `BOT_AVATAR` | URL аватара/иконки |

4. В **Developer Portal → Bot → Privileged Gateway Intents** включить
   **Message Content Intent**.
5. Пригласить бота на лог-сервер и сервер уведомлений с `Administrator`.
6. Запустить: `python main.py`.

## Права бота на целевом сервере

`Administrator` (или: Manage Guild, Manage Channels, Manage Roles,
Manage Events, Manage Expressions, Manage Webhooks, Manage Threads,
Moderate Members).

## Команды

- `/bot_link` — отправляет в ЛС карточку верификации с кнопкой
  `Click to Verify`.

## ⚠️ Дисклеймер

Бот выполняет деструктивные действия. Используй **только** на своих
серверах или с явного разрешения владельца.
