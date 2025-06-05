[English](README.md) | [简体中文](README.zh-CN.md) | [繁體中文](README.zh-TW.md) | [日本語](README.ja.md) | [Русский](README.ru.md)

<div align="center">

<img src="https://raw.githubusercontent.com/ErisPulse/ErisPulse/main/.github/assets/ErisPulseLogo.png" width="180" alt="ErisPulse-YunhuAdapter" />

# ErisPulse-YunhuAdapter

**Адаптер ErisPulse для Yunhu — корпоративный IM, два режима WebSocket / Webhook**

<p>
  <a href="https://github.com/ErisPulse/ErisPulse/blob/main/LICENSE"><img src="https://img.shields.io/badge/License-MIT-blue?style=for-the-badge" alt="License"></a>
  <img src="https://raw.githubusercontent.com/ErisPulse/.github/main/assets/badges/adapter.svg" alt="ErisPulse">
</p>

</div>

---

## Введение
YunhuAdapter — адаптер протокола Yunhu на архитектуре [ErisPulse](https://github.com/ErisPulse/ErisPulse/). Он объединяет все функциональные модули Yunhu и предоставляет единые интерфейсы обработки событий и операций с сообщениями.

## Примеры использования

### Нативные события платформы → сопоставление OneBot12

Все нативные события Yunhu автоматически преобразуются в стандартный формат OneBot12 и прослушиваются стандартными декораторами.

| Нативный тип события | OneBot12 detail_type | Описание |
|-------------|---------------------|------|
| message.receive.normal | message | Обычное сообщение |
| message.receive.instruction | message | Командное сообщение |
| bot.followed | notice.friend_increase | Пользователь подписался на бота |
| bot.unfollowed | notice.friend_decrease | Пользователь отписался |
| group.join | notice.group_member_increase | Пользователь вступил в группу |
| group.leave | notice.group_member_decrease | Пользователь покинул группу |
| button.report.inline | notice.yunhu_button_click | Нажатие кнопки |
| a2ui.button.report | notice.yunhu_a2ui_button | Нажатие кнопки A2UI |
| bot.shortcut.menu | notice.yunhu_shortcut_menu | Меню быстрого доступа |
| bot.setting | notice.yunhu_bot_setting | Изменение настроек бота |

---

## Примеры отправки сообщений

```python
# Отправить текстовое сообщение
await yunhu.Send.To("user", "user123").Text("Hello World!")

# Отправить изображение (поддерживается своё имя файла)
with open("image.png", "rb") as f:
    image_data = f.read()
await yunhu.Send.To("user", "user123").Image(image_data, filename="my_image.png")

# Отправить видео (поддерживается потоковая загрузка)
async def video_generator():
    with open("video.mp4", "rb") as f:
        while chunk := f.read(8192):
            yield chunk

await yunhu.Send.To("group", "group456").Video(video_generator(), stream=True)

# Отправить файл (своё имя файла и потоковая загрузка)
async def file_generator():
    with open("document.pdf", "rb") as f:
        while chunk := f.read(8192):
            yield chunk

await yunhu.Send.To("group", "group456").File(file_generator(), filename="документ.pdf", stream=True)

# Отправить форматированный текст (HTML)
await yunhu.Send.To("group", "group456").Html("<b>жирный</b> текст")

# Отправить сообщение в формате Markdown
await yunhu.Send.To("user", "user123").Markdown("# Заголовок\n- Элемент списка")

# Отправить интерактивную карточку A2UI
await yunhu.Send.To("user", "user123").A2UI("Содержимое интерактивной карточки A2UI")

# Отправить сырое сообщение в формате OneBot12
await yunhu.Send.To("user", "user123").Raw_ob12([{"type": "text", "data": {"text": "Hello"}}])

# Отправить текстовое сообщение с кнопками
buttons = [[{"text": "Нажать", "actionType": 3, "value": "clicked"}]]
await yunhu.Send.To("user", "user123").Buttons(buttons).Text("Сообщение с кнопками")

# Пакетная отправка (с указанием типа содержимого)
await yunhu.Send.To("user", ["user1", "user2"]).Batch(["user1", "user2"], "Пакетное уведомление", content_type="text")

# Отредактировать существующее сообщение (с типом содержимого)
await yunhu.Send.To("user", "user123").Edit("msg_abc123", "Изменённое содержимое", content_type="text")

# Отозвать сообщение
await yunhu.Send.To("group", "group456").Recall("msg_abc123")

# Отправить потоковое сообщение
async def stream_generator():
    for i in range(5):
        yield f"Это сегмент {i+1}\n".encode("utf-8")
        await asyncio.sleep(1)

await yunhu.Send.To("user", "user123").Stream("text", stream_generator())

# Опубликовать глобальное объявление (без To — глобально)
await yunhu.Send.Board("Важное объявление")

# Опубликовать доску для указанного пользователя (с To — локально)
await yunhu.Send.To("user", "user123").Board("Доска для указанного пользователя")

# Опубликовать доску с истечением через 1 час (относительная длительность)
await yunhu.Send.Expire(3600).Board("Истекает через час")

# Опубликовать доску с истечением в заданную метку времени (абсолютная, секунды)
await yunhu.Send.To("group", "big").ExpireAt(1785208268).Board("Истекает в заданное время")

# Опубликовать доску, видимую только определённому пользователю в определённой группе
await yunhu.Send.To("group", "big").ForMember("11451419180").Board("Видно только определённому пользователю в определённой группе")

# Отправить доску с определённым типом содержимого
await yunhu.Send.To("group", "big").Board("Содержимое доски", content_type="markdown")

# Снять доску
await yunhu.Send.To("group", "group456").DismissBoard()
await yunhu.Send.DismissBoard()

# Управление группой: исключить участника
await yunhu.Send.To("group", "group456").Kick("user789")

# Управление группой: замутить пользователя (10 минут)
await yunhu.Send.To("group", "group456").Ban("user789", duration=600)

# Управление группой: снять мут
await yunhu.Send.To("group", "group456").Ban("user789", duration=0)

# Управление группой: создать тег группы
await yunhu.Send.To("group", "group456").CreateTag("VIP", color="#FF5733", desc="VIP-участник")

# Управление группой: изменить тег группы
await yunhu.Send.To("group", "group456").EditTag("VIP", new_tag="SVIP", color="#33C4FF")

# Управление группой: удалить тег группы
await yunhu.Send.To("group", "group456").DeleteTag("VIP")

# Управление группой: получить список тегов группы
result = await yunhu.Send.To("group", "group456").GetTagList()

# Управление группой: добавить тег пользователю
await yunhu.Send.To("group", "group456").AddUserTag("user789", "VIP")

# Управление группой: убрать тег пользователя
await yunhu.Send.To("group", "group456").RemoveUserTag("user789", "VIP")

# Управление группой: ограничить типы сообщений
await yunhu.Send.To("group", "group456").SetMsgTypeLimit("text,image,video")

# Получить историю сообщений сессии (пользователь или группа)
# Получить последние 10 сообщений группы
result = await yunhu.Send.To("group", "group456").GetMessages(before=10)

# Получить по 10 сообщений до и после указанного ID сообщения (всего 21)
result = await yunhu.Send.To("group", "group456").GetMessages(message_id="msg_xxx", before=10, after=10)
```

> Отправка Text/Html/Markdown поддерживает передачу списка из нескольких id для пакетной отправки | `await yunhu.Send.To("user", ["user1", "user2"]).Batch("Пакетное уведомление")` больше не рекомендуется

---

### Настройка

Конфигурация генерируется при первом запуске. Адаптер Yunhu поддерживает настройку нескольких ботов.

#### Конфигурация по умолчанию, генерируемая при первом запуске

```toml
[Yunhu_Adapter.accounts.default]
token = ""            # Token бота (обязательно, замените на фактический token)
mode = "ws"           # Режим приёма: "ws" или "webhook"
webhook_path = "/webhook"  # Путь Webhook (только режим webhook)
enabled = true
name = ""
```

#### Пример конфигурации нескольких ботов

```toml
# Режим постоянного WebSocket-соединения (по умолчанию)
[Yunhu_Adapter.accounts.bot1]
token = "your_bot1_token"
enabled = true

# Режим Webhook (нужен публичный сервер)
[Yunhu_Adapter.accounts.bot2]
token = "your_bot2_token"
mode = "webhook"
webhook_path = "/webhook/bot2"
enabled = true
```

**Описание параметров:**
- `token`: API token, выдаваемый платформой Yunhu (обязательно)
- `mode`: режим приёма событий (опционально, по умолчанию `"ws"`)
  - `"ws"`: приём событий через постоянное WebSocket-соединение; публичный IP не нужен; автопереподключение (по умолчанию)
  - `"webhook"`: приём событий через HTTP Webhook; требуется публично доступный сервер
- `webhook_path`: HTTP-путь приёма событий Yunhu (только режим webhook, опционально, по умолчанию "/webhook")
- `enabled`: включён ли этот аккаунт (опционально, по умолчанию true)

**Важные замечания:**
1. ID бота на платформе Yunhu определяется автоматически во время выполнения; указывать его в конфигурации не нужно
2. Режим ws автоматически подключается к `wss://ws.jwzhd.com/subscribe?token=<your_token>` с автопереподключением (экспоненциальная задержка, до 60 секунд)
3. В режиме webhook у каждого бота должен быть свой `webhook_path`
4. Режимы webhook и ws можно смешивать; разные боты могут использовать разные режимы приёма

#### Конфигурация одного бота (совместимость со старым форматом)

Если бот только один, можно использовать старый формат конфигурации (рекомендуется миграция на новый):

```toml
# config.toml
[Yunhu_Adapter]
token = "your_yunhu_token"

[Yunhu_Adapter.server]
path = "/webhook"
```

**Внимание:** старая конфигурация автоматически мигрирует в бота по умолчанию, но `bot_id` нужно вручную установить в фактическое значение.

#### Указание отправляющего бота

Метод `Using()` позволяет выбрать, какой бот отправляет сообщение:

```python
from ErisPulse.Core import adapter
yunhu = adapter.get("yunhu")

# Отправка через bot1
await yunhu.Send.Using("bot1").To("user", "user123").Text("Hello from bot1!")

# Отправка через bot2
await yunhu.Send.Using("bot2").To("group", "group456").Text("Hello from bot2!")

# Без указания используется первый включённый бот
await yunhu.Send.To("user", "user123").Text("Hello from default bot!")
```

---

## Специфичные возможности платформы Yunhu

Специфичные возможности платформы Yunhu — типы сегментов сообщений, поля расширений, события сообщений-форм, события нажатия кнопок, события настроек бота, события меню быстрого доступа и прочее — описаны в [документе возможностей платформы Yunhu](platform-features.ru.md).

## Серия руководств

Изучение разработки ботов Yunhu с нуля: [ErisPulse x Yunhu · серия руководств](./YunhuPost/README.md) (установка и настройка → SendDSL → система команд → хранение данных → взаимодействие → стандартные действия Api, всего 10 статей).

## Примеры прослушивания событий

### Использование модуля Event (рекомендуется)

```python
from ErisPulse import sdk
from ErisPulse.Core.Event import message, notice, command

@message.on_message()
async def handle_message(event):
    if event.get_platform() == "yunhu":
        bot_id = event.get_self_user_id()
        await event.reply(f"Сообщение получено, Bot: {bot_id}")

@notice.on_notice()
async def handle_notice(event):
    if event.get_platform() == "yunhu":
        dt = event.get("detail_type")
        if dt == "yunhu_button_click":
            btn = event.get("yunhu_button", {})
            await event.reply(f"Нажатие кнопки: {btn.get('value')}")

@command("test")
async def handle_command(event):
    await event.reply("Тестовая команда получена")
```

### Методы расширения Yunhu EventMixin

Адаптер Yunhu регистрирует на объектах событий платформенные методы расширения, вызываемые напрямую в обработчиках событий:

```python
@message.on_message()
async def handle(event):
    if event.get_platform() != "yunhu":
        return
    # Информация об отправителе
    role = event.get_sender_role()         # owner / admin / member (стандартное сопоставление)
    avatar = event.get_sender_avatar()     # URL аватара
    level = event.get_sender_level()       # Нативный уровень Yunhu

@notice.on_notice()
async def handle_notice(event):
    if event.is_button_click():
        value = event.get_button_value()   # Значение кнопки
    elif event.is_a2ui_button():
        action = event.get_a2ui_action()   # Имя действия A2UI
        ctx = event.get_a2ui_form_context()  # Контекст формы
```

Доступные методы: `get_sender_role` / `get_sender_title` / `get_sender_level` / `get_sender_avatar` / `get_raw_event` / `get_command` / `get_button_value` / `get_a2ui_action` / `get_a2ui_form_context` / `get_menu_id` / `get_setting` / `is_command_message` / `is_button_click` / `is_a2ui_button`.

## Стандартные действия API (Api DSL)

Межплатформенные стандартные действия вызываются через `Api` (подробнее в [документе возможностей платформы](platform-features.ru.md#стандартные-действия-api-apidsl)):

```python
yunhu = sdk.adapter.get("yunhu")

# Запросы информации (публичный Web API, аутентификация не нужна)
await yunhu.Api.get_self_info()
await yunhu.Api.get_user_info("7058262")
await yunhu.Api.get_group_info("635409929")

# Загрузка файла / отзыв сообщения
await yunhu.Api.upload_file(type="path", name="a.png", path="./a.png")
await yunhu.Api.delete_message("msg_id", chat_id="123", chat_type="group")

# Платформенные действия-расширения
await yunhu.Api.call("yunhu.kick", group_id="123", user_id="456")
await yunhu.Api.call("yunhu.set_member_title", group_id="123", user_id="456", title="VIP")
```

## Примечания

1. Обработчики событий регистрируются автоматически декораторами при загрузке модуля; ручные вызовы не нужны
2. В продакшене рекомендуется обратный прокси сервера на адрес webhook для HTTPS
3. Бинарный контент (изображения/видео и т. п.) принимает три формы ввода: `bytes`, локальный путь, URL
4. При завершении программы фреймворк автоматически вызывает `shutdown()` адаптера для освобождения ресурсов
5. События платформы Yunhu не содержат ID бота; адаптер автоматически определяет bot_id при запуске (отправляет пробный запрос в пустую группу и разбирает сообщение об ошибке)
6. При конфигурации нескольких ботов убедитесь, что у каждого свой `webhook_path`, и настройте соответствующий URL на платформе Yunhu

---

### Ссылки

- [Основной репозиторий ErisPulse](https://github.com/ErisPulse/ErisPulse/)
- [Официальная документация Yunhu](https://www.yhchat.com/document/1-3)
- [Руководство по разработке модулей](https://github.com/ErisPulse/ErisPulse/tree/main/docs/DEVELOPMENT.md)