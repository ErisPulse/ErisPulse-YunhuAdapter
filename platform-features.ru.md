[English](platform-features.en.md) | [简体中文](platform-features.md) | [繁體中文](platform-features.zh-TW.md) | [日本語](platform-features.ja.md) | [Русский](platform-features.ru.md)

# Возможности платформы Yunhu

YunhuAdapter — адаптер на протоколе Yunhu. Он объединяет все функциональные модули Yunhu и предоставляет единые интерфейсы обработки событий и операций с сообщениями.

---

## Информация о документе

- Версия модуля: 4.7.1
- Мейнтейнер: ErisPulse
- Последнее обновление: 2026-12-15

## Основная информация

- О платформе: Yunhu — корпоративная платформа мгновенных сообщений
- Имя адаптера: YunhuAdapter
- Поддержка нескольких аккаунтов: несколько аккаунтов ботов Yunhu идентифицируются по bot_id и настраиваются
- Цепочные модификаторы: поддерживаются цепочные методы-модификаторы, такие как `.Reply()`
- Совместимость с OneBot12: поддерживается отправка сообщений в формате OneBot12

## Обновление парадигмы v5 (4.4.0)

Адаптер завершил приведение к парадигме v5 (инкрементальное обновление, совместимость API):

- **Полный набор официального серверного API** (методы расширения Api DSL): редактирование сообщений, пакетная отправка, список сообщений, доски пользователя/глобальная, мут участников группы, исключение участников, контроль типов сообщений группы, CRUD тегов группы, присвоение тегов пользователям
- **Стандартный сегмент keyboard** (стандарт межплатформенных компонентов взаимодействия): сегменты {"type": "keyboard", "data": {"rows": [[{"label", "type": "callback|link", "data"}]]}} автоматически преобразуются в кнопки Yunhu; модификаторы .Buttons(rows) / .Keyboard(rows) принимают универсальную структуру (нативная структура обратно совместима)
- **Стандартные поля колбэков взаимодействия**: события нажатия кнопок / A2UI содержат стандартные поля interaction_id / button_data
- **Принадлежность задач spawn_background**: задача WS-подключения переведена на `runtime.spawn_background`
- **Мягкая зависимость от фреймворка**: обнаружение ErisPulse>=2.7.1 во время выполнения с уведомлением; лог версии при запуске

### Платформенные действия-расширения (методы call / Api)

```python
from ErisPulse import sdk
yunhu = sdk.adapter.get("yunhu")

# Методы Api (официальный серверный API)
await yunhu.Api.edit_message(msg_id, recv_id, "group", "text", {"text": "Новое содержимое"})
await yunhu.Api.batch_send(["userId1", "userId2"], "text", {"text": "Объявление"})
await yunhu.Api.get_message_list(group_id, "group", before=10)
await yunhu.Api.set_user_board(chat_id, "group", "Содержимое доски", expire_time=3600)
await yunhu.Api.dismiss_global_board()
await yunhu.Api.gag_group_member(group_id, user_id, 600)      # Мут на 600 секунд, 0=снять
await yunhu.Api.remove_group_member(group_id, user_id)
await yunhu.Api.set_group_msg_type_limit(group_id, "text,image")
await yunhu.Api.create_group_tag(group_id, "VIP", color="#FF5733")
await yunhu.Api.add_user_tag(group_id, user_id, "VIP")

# Колбэк нажатия кнопки (стандартные поля)
from ErisPulse.Core.Event import notice

@notice.on_notice()
async def handle_button(event):
    if event.get("platform") == "yunhu" and event.get("button_data"):
        data = event["button_data"]     # Единый межплатформенный доступ к значению
        interaction_id = event["interaction_id"]
```

> Полное описание стандарта см. в стандарте межплатформенных компонентов взаимодействия.

## Обновление официального открытого API v4.7.1

Эта версия соответствует серверным API и полям событий официальной документации Yunhu v2:

- **Официальные запросы групп**: `get_group_list` (GET /bot/groups), `get_group_member_list` / `get_group_member_info` (GET /group/members; требуется разрешение на список участников)
- **Официальная информация о боте**: `get_self_info` использует GET /bot/info (включая статус остановки/блокировки); получение bot_id через официальный API, зондирование пустой группы оставлено только как резерв
- **Официальная информация о группе**: `get_group_info` использует GET /group/info и возвращает разрешения, лимиты типов сообщений и статус блокировки
- **@-уведомления**: при отправке в группу записывается список ID пользователей в `content.at`
- **Кнопки**: нормализованные строки выводят `text` / `actionType` (1 ссылка, 2 копирование, 3 клик-отчёт); нативные `{text, actionType}` пробрасываются
- **Типы контента**: добавлены `yunhu_post`, `yunhu_live` и резервный сегмент `yunhu_content`
- **Коды ошибок**: 1002 → 10003; 1003/1004/1005/1007 → 34100 (message пробрасывается)
- **Лимиты медиа**: изображения 10MB, видео/файлы 20MB; мьют принимает только 0/600/3600/21600/43200/-1
- **Неизвестные события**: теперь `notice` с `detail_type="yunhu.unrecognized_event"` (без `type="unknown"`)

## Приведение к стандарту (4.6.2)

В этой версии завершено приведение адаптера к стандарту; структуры ответов и коды ошибок следуют спецификации ответов API.

### Замкнутый цикл аккаунтов и мультиаккаунтности

- **Внедрение `self.account_id` в события** (внутреннее имя аккаунта): объект `self` полученных событий несёт имя аккаунта, породившего событие; `event.reply()` автоматически маршрутизируется на **аккаунт, принявший событие**, поэтому в мультиаккаунтных сценариях больше не нужен ручной `Using(bot_id)`
- **Двойная совместимость полей `call_api`**: и `account_id` (стандартное имя), и `_account_id` (старое имя) могут задавать аккаунт; фреймворк ApiDSL (`Api.Using(...)`) адаптируется автоматически
- **`Send` читает `send_context`** (фолбэк аккаунта события): при вызове `Send` в контексте обработки события по умолчанию используется исходный аккаунт

### Спецификация кодов ошибок

| retcode | Значение | Описание |
|---------|------|------|
| 0 | Успех | — |
| 33001 | Сетевая ошибка | Сетевые исключения, например неудачное подключение к серверу Yunhu |
| 34100 | Ошибка платформы | Yunhu вернул ошибку; исходный ответ сохраняется в `yunhu_raw` |
| 10002 | Не поддерживается | Ресурс не существует (бот/пользователь/группа не найдены) или стандартные действия без соответствующей возможности платформы |
| 10003 | Ошибка параметров | Отсутствующие или недействительные параметры |

> **Изменение 4.6.2**: после заполнения адаптером `_platform` фреймворк автоматически добавляет `yunhu_raw` в `make_response`, а ошибки платформы единообразно возвращают `34100`; «бот/пользователь/группа не найдены» изменено с `34001` на `10002` (ресурс не существует).

### Корректировка структуры ответа

Нестандартное поле `self` верхнего уровня прежних ответов перенесено в `data.self_info` (включая bot_id); на верхнем уровне остаются только стандартные поля и `yunhu_raw`:

```json
{
  "status": "ok",
  "retcode": 0,
  "data": {
    "self_info": {"user_id": "bot_id"},
    "messageInfo": {"msgId": "..."}
  },
  "message_id": "123456",
  "message": "",
  "yunhu_raw": {}
}
```

### Неизвестные события больше не отбрасываются молча

Нераспознанные события Yunhu теперь порождают события `type="unknown"` (`detail_type` — исходный тип события; исходные данные сохраняются в `yunhu_raw`) с warning в логе, чтобы модули могли выявлять неподключённые типы событий.

### Соглашение о платформенных методах расширения

Исторические платформенные методы расширения (`edit_message` / `batch_send` / `set_user_board` / `gag_group_member` / `create_group_tag` и т. д.) остаются доступными; **новые платформенные расширения единообразно идут через `Api.call("yunhu.xxx", **params)`** (см. «Платформенные действия-расширения» ниже).

---
## Поддерживаемые типы отправляемых сообщений

Все методы отправки используют цепочный синтаксис, например:
```python
from ErisPulse.Core import adapter
yunhu = adapter.get("yunhu")

await yunhu.Send.To("user", user_id).Text("Hello World!")
```

Поддерживаемые типы отправки:
- `.Text(text: str)`: отправить простое текстовое сообщение.
- `.Html(html: str)`: отправить сообщение в формате HTML. `.HTML(html)` — псевдоним (согласованность с именованием стандартных методов Send).
- `.Markdown(markdown: str)`: отправить сообщение в формате Markdown.
- `.MergeForward(nodes, title="合并聊天记录")`: отправить объединённое пересланное сообщение (заголовок по умолчанию — литерал «合并聊天记录», т. е. «объединённая история чата»; рендерится как сворачиваемая HTML-карточка `<details>`, отправляется по каналу html).
- `.A2UI(text: str)`: отправить сообщение в формате A2UI.
- `.Image(file: bytes, stream: bool = False, filename: str = None)`: отправить изображение; поддерживает потоковую загрузку и своё имя файла.
- `.Video(file: bytes, stream: bool = False, filename: str = None)`: отправить видео; поддерживает потоковую загрузку и своё имя файла.
- `.File(file: bytes, stream: bool = False, filename: str = None)`: отправить файл; поддерживает потоковую загрузку и своё имя файла.
- `.Batch(target_ids: List[str], message: str, content_type: str = "text", **kwargs)`: пакетная отправка сообщений.
- `.Edit(msg_id: str, text: str, content_type: str = "text", buttons: List = None)`: отредактировать существующее сообщение.
- `.Recall(msg_id: str)`: отозвать сообщение.
- `.Board(content: str, content_type: str = "text")`: опубликовать доску объявлений. Область выводится из `To()` (цель указана = локальная доска, не указана = глобальная доска). Цепочные модификаторы: `.Expire(duration)` относительное истечение (секунды), `.ExpireAt(timestamp)` абсолютное истечение (метка времени в секундах), `.ForMember(member_id)` доска для участника группы; **пустое содержимое автоматически превращается в снятие доски**. Старая форма с явной областью `Board("local", "объявление")` остаётся совместимой.
- `.DismissBoard()`: снять доску объявлений. Область также выводится из `To()`; поддерживает `.ForMember(member_id)`; старая форма `DismissBoard("local")` остаётся совместимой.
- `.Stream(content_type: str, content_generator: AsyncGenerator, **kwargs)`: отправить потоковое сообщение.

### Методы управления группой

Все методы управления группой требуют указания группы цепочным синтаксисом, например:
```python
from ErisPulse.Core import adapter
yunhu = adapter.get("yunhu")

await yunhu.Send.To("group", group_id).Kick(user_id)
```

- `.Kick(user_id: str)`: исключить участника группы. Боту нужно право «разрешить исключение участников группы».
- `.Ban(user_id: str, duration: int = 600)`: замутить пользователя. `duration` — длительность мута (секунды); 0 снимает, -1 — навсегда. Боту нужно право «разрешить мут пользователей».
- `.CreateTag(tag: str, color: str = None, desc: str = None, sort: int = None)`: создать тег группы. Формат `color` — #RRGGBB; меньший `sort` — раньше. Боту нужно право «разрешить управление группами тегов».
- `.EditTag(tag: str, new_tag: str = None, color: str = None, desc: str = None, sort: int = None)`: изменить тег группы. Все параметры опциональны; пропущенные не меняются. Боту нужно право «разрешить управление группами тегов».
- `.DeleteTag(tag: str)`: удалить тег группы. Боту нужно право «разрешить управление группами тегов».
- `.GetTagList()`: получить список тегов группы. Возвращает данные ответа с массивом `list`.
- `.AddUserTag(user_id: str, tag: str)`: добавить тег пользователю. Боту нужно право «разрешить управление группами тегов».
- `.RemoveUserTag(user_id: str, tag: str)`: убрать тег у пользователя. Боту нужно право «разрешить управление группами тегов».
- `.SetMsgTypeLimit(types: str)`: контролировать типы сообщений в группе. `types` — имена типов сообщений, несколько через запятую (например, `"text,image,video"`); пустая строка означает отсутствие ограничений. Боту нужно право «разрешить изменение информации о группе».

### Методы запроса сообщений

Получение списка истории сообщений указанной сессии (пользователь/группа); цель задаётся цепочным синтаксисом, например:
```python
from ErisPulse.Core import adapter
yunhu = adapter.get("yunhu")

result = await yunhu.Send.To("group", group_id).GetMessages(before=10)
```

- `.GetMessages(message_id: str = None, before: int = None, after: int = None)`: получить историю сообщений сессии. Возвращает данные ответа с массивом `list` и общим числом `total`.
  - `message_id`: ID сообщения (опционально). Без него в сочетании с `before` возвращаются последние N сообщений.
  - `before`: вернуть N сообщений до указанного ID сообщения.
  - `after`: вернуть N сообщений после указанного ID сообщения.
  - > **Внимание:** хотя бы один из `before` и `after` должен быть задан и больше 0, иначе сервер не вернёт сообщений.

Область Board автоматически выводится из `To()`:
- `To(target_type, target_id)` указан → локальная доска (указанный пользователь/группа)
- `To()` не указан → глобальная доска

```python
# Локальная доска (относительное истечение через 60 секунд)
await yunhu.Send.To("group", group_id).Expire(60).Board("Объявление", content_type="markdown")

# Доска для участника группы (видна только указанному участнику)
await yunhu.Send.To("group", group_id).ForMember(user_id).Board("Видно только вам")

# Истечение по абсолютной метке времени
await yunhu.Send.To("group", group_id).ExpireAt(1785208268).Board("Истекает в заданное время")

# Глобальная доска
await yunhu.Send.Board("Глобальное объявление")

# Очистить локальную доску (пустое содержимое → автоснятие)
await yunhu.Send.To("group", group_id).Board("")
```

### Описание параметра кнопок

Параметр `buttons` — вложенный список, описывающий раскладку и поведение кнопок. Каждый объект кнопки содержит:

| Поле | Тип | Обязательно | Описание |
|--------------|--------|----------|----------------------------------------------------------------------|
| `text` | string | Да | Текст на кнопке |
| `actionType` | int | Да | Тип действия:<br>`1`: переход по URL<br>`2`: копирование<br>`3`: отчёт о нажатии |
| `url` | string | Нет | Используется при `actionType=1`; целевой URL перехода |
| `value` | string | Нет | При `actionType=2` это значение копируется в буфер обмена<br>При `actionType=3` это значение отправляется подписчику |

Пример:
```python
buttons = [
    [
        {"text": "Копировать", "actionType": 2, "value": "xxxx"},
        {"text": "Перейти по клику", "actionType": 1, "url": "http://www.baidu.com"},
        {"text": "Отчёт о событии", "actionType": 3, "value": "xxxxx"}
    ]
]
await yunhu.Send.To("user", user_id).Buttons(buttons).Text("Сообщение с кнопками")
```
> **Внимание:**
> - Push приходит только при нажатии кнопок **отчёта о нажатии**; **копирование** и **переход по URL** push не порождают.

### Цепочные методы-модификаторы (комбинируются)

Цепочные модификаторы возвращают `self`, поддерживают цепочки вызовов и должны вызываться перед финальным методом отправки:

- `.Reply(message_id: str)`: ответить на указанное сообщение.
- `.At(user_id: str)`: @ указанного пользователя.
- `.AtAll()`: @ всех.
- `.Buttons(buttons: List)`: добавить кнопки.

### Примеры цепочек

```python
# Базовая отправка
await yunhu.Send.To("user", user_id).Text("Hello")

# Ответ на сообщение
await yunhu.Send.To("group", group_id).Reply(msg_id).Text("Ответное сообщение")

# Ответ + кнопки
await yunhu.Send.To("group", group_id).Reply(msg_id).Buttons(buttons).Text("Сообщение с ответом и кнопками")
```

### Примеры управления группой

```python
from ErisPulse.Core import adapter
yunhu = adapter.get("yunhu")

# Исключить участника группы
await yunhu.Send.To("group", group_id).Kick(user_id)

# Замутить пользователя (10 минут)
await yunhu.Send.To("group", group_id).Ban(user_id, duration=600)

# Снять мут
await yunhu.Send.To("group", group_id).Ban(user_id, duration=0)

# Постоянный мут
await yunhu.Send.To("group", group_id).Ban(user_id, duration=-1)

# Создать тег группы
await yunhu.Send.To("group", group_id).CreateTag("VIP-пользователь", color="#FF5733", desc="VIP-участник")

# Изменить тег группы
await yunhu.Send.To("group", group_id).EditTag("VIP-пользователь", new_tag="SVIP-пользователь", color="#33C4FF")

# Удалить тег группы
await yunhu.Send.To("group", group_id).DeleteTag("VIP-пользователь")

# Получить список тегов группы
result = await yunhu.Send.To("group", group_id).GetTagList()

# Добавить тег пользователю
await yunhu.Send.To("group", group_id).AddUserTag(user_id, "VIP-пользователь")

# Убрать тег пользователя
await yunhu.Send.To("group", group_id).RemoveUserTag(user_id, "VIP-пользователь")

# Установить ограничения типов сообщений
await yunhu.Send.To("group", group_id).SetMsgTypeLimit("text,image,video")

# Снять ограничения типов сообщений
await yunhu.Send.To("group", group_id).SetMsgTypeLimit("")
```

### Примеры запроса сообщений

```python
from ErisPulse.Core import adapter
yunhu = adapter.get("yunhu")

# Получить последние 10 сообщений группы (возвращается 10)
result = await yunhu.Send.To("group", group_id).GetMessages(before=10)

# Получить 10 сообщений до указанного ID сообщения в группе (возвращается 11)
result = await yunhu.Send.To("group", group_id).GetMessages(message_id="msg_xxx", before=10)

# Получить по 10 сообщений до и после указанного ID сообщения в группе (возвращается 21)
result = await yunhu.Send.To("group", group_id).GetMessages(message_id="msg_xxx", before=10, after=10)

# Получить историю сообщений пользовательской сессии
result = await yunhu.Send.To("user", user_id).GetMessages(message_id="msg_xxx", before=10)
```

### Поддержка сообщений OneBot12

Адаптер поддерживает отправку сообщений в формате OneBot12 для межплатформенной совместимости:

- `.Raw_ob12(message: List[Dict], **kwargs)`: отправить сообщение в формате OneBot12.

```python
# Отправка сообщения в формате OneBot12
ob12_msg = [{"type": "text", "data": {"text": "Hello"}}]
await yunhu.Send.To("user", user_id).Raw_ob12(ob12_msg)

# Вместе с цепочными модификаторами
ob12_msg = [{"type": "text", "data": {"text": "Ответное сообщение"}}]
await yunhu.Send.To("group", group_id).Reply(msg_id).Raw_ob12(ob12_msg)
```

## Стандартные действия API (ApiDSL)

> [!NOTE]
> Для этой возможности нужны ErisPulse **2.7.0+** и YunhuAdapter **4.3.0+**.

Помимо цепочной отправки `Send`, адаптер предоставляет внутренний класс `Api`, открывающий стандартные действия API OneBot12 и платформенные действия-расширения Yunhu. Все методы возвращают стандартный формат ответа.

```python
from ErisPulse.Core import adapter
yunhu = adapter.get("yunhu")

# Запросы информации (через публичный Web API, аутентификация не нужна)
result = await yunhu.Api.get_self_info()              # Информация о самом боте
result = await yunhu.Api.get_user_info("7058262")     # Информация о любом пользователе
result = await yunhu.Api.get_group_info("635409929")  # Информация о группе

# Файловые операции
result = await yunhu.Api.upload_file(type="path", name="a.png", path="./a.png")
result = await yunhu.Api.get_file("https://chat-file.jwznb.com/xxx")

# Отзыв сообщения (дополнительно нужны chat_id + chat_type)
await yunhu.Api.delete_message("msg_id", chat_id="123", chat_type="group")

# Несколько аккаунтов: указание аккаунта бота
info = await yunhu.Api.Using("bot1").get_self_info()
```

### Поддерживаемые стандартные действия

| Метод | Описание | Источник данных |
|------|------|---------|
| `get_self_info()` | Информация о самом боте | Официальный открытый API (GET /bot/info; при ошибке — публичный Web API) |
| `get_user_info(user_id)` | Информация о пользователе (запрос любого пользователя) | Публичный Web API (user/homepage) |
| `get_group_info(group_id)` | Информация о группе (профиль/разрешения/блокировка/лимиты) | Официальный открытый API (GET /group/info) |
| `get_group_list(page=1, size=20)` | Список групп, где состоит бот | Официальный открытый API (GET /bot/groups) |
| `get_group_member_list(group_id, page=1, size=100)` | Список участников (требуется разрешение) | Официальный открытый API (GET /group/members) |
| `get_group_member_info(group_id, user_id)` | Информация об участнике (постраничный поиск) | Официальный открытый API (GET /group/members) |
| `upload_file(*, type, name, ...)` | Загрузка файла (image/video/file; лимиты 10MB/20MB); `call_api("upload_file", ...)` тот же маршрут | Открытый API бота |
| `get_file(file_id)` | Получение файла (file_id — это URL; скачивается с автоматическим Referer и возвращается в base64); `call_api("get_file", ...)` тот же маршрут | Проксированное скачивание |
| `delete_message(message_id, *, chat_id, chat_type)` | Отзыв сообщения | Открытый API бота (/bot/recall) |
| `get_status()` | Состояние работы (локальный ответ) | Локально адаптер |
| `get_version()` | Информация о версии (локальный ответ) | Локально адаптер |
| `get_supported_actions()` | Список поддерживаемых имён действий (локальный ответ, не зависит от аккаунтов и сети); `call_api("get_supported_actions")` то же | Локально адаптер |

#### Декларация действий (get_supported_actions)

data — отсортированный массив имён действий, перечисляющий только стандартные действия с локальной реализацией на стороне адаптера:

`delete_message` / `get_file` / `get_group_info` / `get_group_list` / `get_group_member_info` / `get_group_member_list` / `get_self_info` / `get_status` / `get_supported_actions` / `get_user_info` / `get_version` / `upload_file`

- `delete_message` дополнительно требует `chat_id` + `chat_type` (при отсутствии возвращает 10003); `upload_file` автоматически определяет категорию image/video/file
- Не реализованные стандартные действия (см. следующий раздел) локально возвращают 10002 до разрешения аккаунта и сети и не включаются в декларацию
- Платформенные эндпоинты (например, `/bot/send`) и действия-расширения `yunhu.*` пробрасываются в открытый API и не включаются в декларацию
- `send_message` отправляется через Send DSL и не входит в декларацию действий call_api; прямой вызов `call_api("send_message")` возвращает 10002

#### Медиасообщения и защита от хотлинков (4.6.3)

Медиа-CDN Yunhu (`chat-img.jwznb.com` и т. д.) включает **защиту от хотлинков по Referer**: голый `GET` всегда даёт `403`; необходимо добавлять `Referer: https://im.jwzhd.com/`.

- При получении медиасообщения (image/video/file/audio) `data.headers.Referer` медиасегмента в событии уже содержит это значение; модули, скачивающие самостоятельно, должны добавлять этот заголовок
- Либо используйте `call_api("get_file", file_id=<url>)` напрямую: адаптер проксирует скачивание и возвращает base64 (защита от хотлинков обрабатывается автоматически)

```python
seg = event["message"][0]          # {"type": "image", "data": {...}}
img = await bot.call_api("get_file", file_id=seg["data"]["url"])
raw_bytes = base64.b64decode(img["data"]["base64"])
```

> **Внимание**: `get_user_info` реализован через **неофициальный публичный Web API** (chat-web-go.jwzhd.com); `get_self_info` / `get_group_info` используют официальный открытый API; `get_self_info` при ошибке откатывается к публичному Web API. При неудаче возвращаются стандартные ответы с ошибкой.

### Неподдерживаемые стандартные действия

Для следующих стандартных действий у Yunhu нет соответствующего API; вызов возвращает `retcode=10002` (неподдерживаемая операция):
- `get_friend_list` («список пользователей бота» открытого API бота ещё ожидает запуска)
- `set_group_name` / `leave_group`
- Действия гильдий/каналов: `get_guild_info` / `get_guild_list` / `set_guild_name` / `get_guild_member_info` / `get_guild_member_list` / `leave_guild` / `get_channel_info` / `get_channel_list` / `set_channel_name` / `get_channel_member_info` / `get_channel_member_list` / `leave_channel`
- Мета-действие `get_latest_events`
- `send_message` (только прямой `call_api`; для отправки используйте Send DSL)
- `upload_file_fragmented` / `get_file_fragmented` (включая поэтапные методы prepare/transfer/finish; у Yunhu нет интерфейса фрагментированной передачи)

### Платформенные действия-расширения

Специфичные действия Yunhu вызываются через `Api.call("yunhu.xxx", **params)` (параметры именуются в стиле OB12; адаптер автоматически переводит их в поля Yunhu):

| Действие-расширение | Описание | Эквивалентный метод Send |
|---------|------|---------------|
| `yunhu.recall` | Отзыв сообщения (msg_id, chat_id, chat_type) | `Send.To(...).Recall(msg_id)` |
| `yunhu.kick` | Исключение участника группы (group_id, user_id) | `Send.To("group", g).Kick(uid)` |
| `yunhu.ban` | Мут (group_id, user_id, duration) | `Send.To("group", g).Ban(uid, duration)` |
| `yunhu.unban` | Снятие мута (group_id, user_id) | `Send.To("group", g).Ban(uid, duration=0)` |
| `yunhu.tag.create/edit/delete/list` | CRUD тегов группы (group_id, ...) | `Send.To("group", g).CreateTag(...)` и т. д. |
| `yunhu.tag.relate` / `yunhu.tag.relate_cancel` | Добавление/удаление тега пользователя | `Send.To("group", g).AddUserTag(...)` и т. д. |
| `yunhu.set_member_title` / `yunhu.unset_member_title` | **Семантические псевдонимы званий участников** (тег ≈ звание; внутри отображается в tag.relate) | — |
| `yunhu.msg_type_limit` | Ограничение типов сообщений группы (group_id, type) | `Send.To("group", g).SetMsgTypeLimit(...)` |
| `yunhu.get_messages` | Получение истории сообщений (chat_id, chat_type, message_id?, before?, after?) | `Send.To(...).GetMessages(...)` |
| `yunhu.bot_info` | Публичный запрос bot-info (bot_id) | — |
| `yunhu.user_homepage` | Публичный запрос домашней страницы пользователя (user_id) | — |

```python
# Примеры платформенных расширений
await yunhu.Api.call("yunhu.kick", group_id="123", user_id="456")
await yunhu.Api.call("yunhu.set_member_title", group_id="123", user_id="456", title="VIP")
result = await yunhu.Api.call("yunhu.get_messages", chat_id="123", chat_type="group", before=10)
```

> **Теги и звания**: «тег» Yunhu семантически эквивалентен `title` участника группы OneBot12. `yunhu.set_member_title` — нативный семантический псевдоним `yunhu.tag.relate`; оба внутри отображаются на один эндпоинт. В событиях групповых сообщений роль отправителя отображается из `senderUserLevel` в стандартное поле `role` (owner/admin/member).

## Возвращаемые значения методов отправки

Все методы отправки возвращают объект Task, который можно напрямую await для получения результата. Результаты следуют стандартизированной спецификации возвратов адаптеров ErisPulse:

```python
{
    "status": "ok",           // Статус выполнения
    "retcode": 0,             // Код возврата
    "data": {...},            // Данные ответа (self_info включает bot_id; см. «Корректировка структуры ответа»)
    "message_id": "123456",   // ID сообщения
    "message": "",            // Сообщение об ошибке
    "yunhu_raw": {...}        // Исходные данные ответа
}
```

> **Изменение 4.6.2**: нестандартное поле `self` верхнего уровня прежних ответов перенесено в `data.self_info`. Для получения bot_id используйте `result["data"]["self_info"]["user_id"]`.

## Специфичные типы событий платформы

Перед использованием этих возможностей проверяйте platform=="yunhu".

### Ключевые отличия

1. Специфичные типы событий:
    - Формы (например, формовые команды): yunhu_form
    - Сегмент сообщений стикеров/эмодзи: yunhu_expression
    - Нажатие кнопки: yunhu_button_click
    - Нажатие кнопки A2UI: yunhu_a2ui_button
    - Настройки бота: yunhu_bot_setting
    - Меню быстрого доступа: yunhu_shortcut_menu
2. Расширения стандартных полей (4.3.0+):
    - В события сообщений добавлено стандартное поле `role` (отображается из Yunhu `senderUserLevel` в `owner`/`admin`/`member`)
    - Новое поле `user_avatar` (URL аватара отправителя)
3. Поля расширений:
    - Все специфичные поля помечены префиксом yunhu_
    - Исходные данные сохраняются в поле yunhu_raw
    - В личных чатах self.user_id — ID бота

### Примеры специальных полей

```python
# Формовая команда
{
  "type": "message",
  "detail_type": "private",
  "yunhu_command": {
    "name": "имя формовой команды",
    "id": "ID команды",
    "form": {
      "IDполя1": {
        "id": "IDполя1",
        "type": "input/textarea/select/radio/checkbox/switch",
        "label": "метка поля",
        "value": "значение поля"
      }
    }
  }
}

# Событие кнопки
{
  "type": "notice",
  "detail_type": "yunhu_button_click",
  "user_id": "ID нажавшего пользователя",
  "user_nickname": "ник пользователя",
  "message_id": "ID сообщения",
  "yunhu_button": {
    "id": "ID кнопки (может быть пустым)",
    "value": "значение кнопки"
  }
}

# Событие кнопки A2UI
{
  "type": "notice",
  "detail_type": "yunhu_a2ui_button",
  "user_id": "ID оперирующего пользователя",
  "user_nickname": "ник пользователя",
  "message_id": "ID сообщения",
  "yunhu_a2ui": {
    "recv_id": "ID получателя",
    "recv_type": "тип получателя",
    "action_name": "имя действия",
    "source_component_id": "ID исходного компонента",
    "form_context": {},
    "interaction_json": "JSON-строка данных взаимодействия"
  }
}

### Пример обработки события нажатия кнопки

```python
from ErisPulse.Core.Event import notice

@notice.on_notice()
async def handle_yunhu_notice(event):
    """Обработка событий уведомлений Yunhu

    Используйте универсальный декоратор on_notice() для обработки всех событий уведомлений,
    затем различайте типы уведомлений по detail_type.
    event.reply() автоматически отвечает через платформу Yunhu.
    """
    # Проверка, является ли это событием нажатия кнопки
    if event.get("detail_type") == "yunhu_button_click":
        user_id = event.get_user_id()
        user_nickname = event.get_user_nickname()
        button_value = event.get("yunhu_button", {}).get("value", "")

        print(f"Пользователь {user_nickname}({user_id}) нажал кнопку: {button_value}")

        # Автоответ через event.reply() (правильный способ отправки выбирается по платформе)
        if button_value == "confirm":
            await event.reply("Вы нажали кнопку подтверждения!")
        elif button_value == "cancel":
            await event.reply("Операция отменена")
        else:
            await event.reply(f"Получен ваш выбор: {button_value}")

    # Обработка событий меню быстрого доступа
    elif event.get("detail_type") == "yunhu_shortcut_menu":
        menu_id = event.get("yunhu_menu", {}).get("id", "")
        await event.reply(f"Запущено меню быстрого доступа: {menu_id}")

    # Обработка изменений настроек бота
    elif event.get("detail_type") == "yunhu_bot_setting":
        settings = event.get("yunhu_setting", {})
        await event.reply(f"Настройки обновлены: {settings}")

    # Обработка событий кнопок A2UI
    elif event.get("detail_type") == "yunhu_a2ui_button":
        a2ui = event.get("yunhu_a2ui", {})
        action_name = a2ui.get("action_name", "")
        form_context = a2ui.get("form_context", {})
        await event.reply(f"Действие A2UI: {action_name}, данные формы: {form_context}")
```

### Отправка сообщений с кнопками через цепочки

```python
from ErisPulse import sdk

yunhu = sdk.adapter.get("yunhu")

buttons = [
    [
        {"text": "Подтвердить", "actionType": 3, "value": "confirm"},
        {"text": "Отмена", "actionType": 3, "value": "cancel"},
        {"text": "Подробнее", "actionType": 1, "url": "http://example.com/detail"}
    ]
]

# Отправка сообщения с кнопками в группу
await yunhu.Send.To("group", "123456").Buttons(buttons).Text("Подтвердите следующую операцию")

# Отправка сообщения с кнопками в личный чат пользователя
await yunhu.Send.To("user", "789").Buttons(buttons).Text("Выберите ваши предпочтения")
```

### Отправка сообщений A2UI

```python
from ErisPulse import sdk

yunhu = sdk.adapter.get("yunhu")

# Отправка сообщения A2UI
await yunhu.Send.To("user", user_id).A2UI("Содержимое интерактивной карточки A2UI")
```

# Настройки бота
{
  "type": "notice",
  "detail_type": "yunhu_bot_setting",
  "group_id": "ID группы (может быть пустым)",
  "user_nickname": "ник пользователя",
  "yunhu_setting": {
    "IDпунктаНастроек": {
      "id": "IDпунктаНастроек",
      "type": "input/radio/checkbox/select/switch",
      "value": "значение настройки"
    }
  }
}

# Меню быстрого доступа
{
  "type": "notice",
  "detail_type": "yunhu_shortcut_menu",
  "user_id": "ID пользователя, запустившего меню",
  "user_nickname": "ник пользователя",
  "group_id": "ID группы (если групповой чат)",
  "yunhu_menu": {
    "id": "ID меню",
    "type": "тип меню (целое)",
    "action": "действие меню (целое)"
  }
}
```

## Методы расширения Event Mixin

Адаптер регистрирует следующие специфичные для платформы методы, доступные только при `platform == "yunhu"`:

| Метод | Тип возврата | Описание |
|------|----------|------|
| `get_raw_event()` | `dict` | Получить исходные данные события Yunhu (`yunhu_raw`) |
| `get_sender_level()` | `str` | Нативный уровень отправителя Yunhu (owner/administrator/member/unknown) |
| `get_sender_role()` | `str` | Стандартная роль отправителя OneBot12 (owner/admin/member) |
| `get_sender_title()` | `str` | Звание отправителя (аксессор стандартного поля `title`, зарезервировано) |
| `get_sender_avatar()` | `str` | URL аватара отправителя |
| `get_command()` | `dict` | Данные команды (только события командных сообщений, `yunhu_command`) |
| `get_button_value()` | `str` | value события нажатия кнопки (`yunhu_button.value`) |
| `get_a2ui_action()` | `str` | actionName события кнопки A2UI |
| `get_a2ui_form_context()` | `dict` | Контекст формы события кнопки A2UI |
| `get_menu_id()` | `str` | ID события меню быстрого доступа (`yunhu_menu.id`) |
| `get_setting()` | `dict` | Данные настроек события настроек бота (`yunhu_setting`) |
| `is_command_message()` | `bool` | Является ли командным сообщением |
| `is_button_click()` | `bool` | Является ли событием нажатия кнопки |
| `is_a2ui_button()` | `bool` | Является ли событием кнопки A2UI |

```python
from ErisPulse.Core.Event import notice

@notice.on_notice()
async def handle_yunhu_notice(event):
    if event.get("platform") != "yunhu":
        return

    if event.is_button_click():
        value = event.get_button_value()
        await event.reply(f"Вы нажали кнопку: {value}")

    if event.get("detail_type") == "yunhu_shortcut_menu":
        menu_id = event.get_menu_id()
```

## Описание полей расширений

- Все специфичные поля помечены префиксом `yunhu_` во избежание конфликтов со стандартными полями
- Исходные данные сохраняются в поле `yunhu_raw` для доступа к полным исходным данным платформы Yunhu
- `self.user_id` — ID бота (берётся из bot_id в конфигурации)
- Формовые команды предоставляют структурированные данные через поле `yunhu_command`
- События нажатия кнопок предоставляют информацию о кнопке через поле `yunhu_button`
- События кнопок A2UI предоставляют информацию о взаимодействии A2UI через поле `yunhu_a2ui`
- Изменения настроек бота предоставляют данные пунктов настроек через поле `yunhu_setting`
- Операции меню быстрого доступа предоставляют информацию о меню через поле `yunhu_menu`
- Сообщения стикеров/эмодзи предоставляют данные стикера через сегмент `yunhu_expression` (sticker_id, ID набора стикеров, размеры изображения и т. д.)

### Сегмент сообщений стикеров/эмодзи (yunhu_expression)

Когда пользователь отправляет стикер или эмодзи, тип сегмента — `yunhu_expression`:

```json
{
  "type": "yunhu_expression",
  "data": {
    "sticker_id": "35154",
    "sticker_pack_id": "1670",
    "expression_id": "0",
    "image_name": "sticker/fabb9077f2ba302402ea871cab3686ad7a3fc52c.gif",
    "width": 500,
    "height": 500
  }
}
```

| Поле | Тип | Описание |
|------|------|------|
| `sticker_id` | string | Уникальный идентификатор стикера |
| `sticker_pack_id` | string | ID набора стикеров |
| `expression_id` | string | ID эмодзи |
| `image_name` | string | Путь к файлу изображения эмодзи |
| `width` | int | Ширина изображения (опционально) |
| `height` | int | Высота изображения (опционально) |

Пример использования:
```python
from ErisPulse.Core.Event import message

@message.on_message()
async def handle_message(event):
    if event.get_platform() == "yunhu":
        for segment in event.get("message", []):
            if segment.get("type") == "yunhu_expression":
                data = segment["data"]
                print(f"Получен стикер: sticker_id={data['sticker_id']}, ID набора={data['sticker_pack_id']}")
```

---

## Конфигурация нескольких ботов

### Описание конфигурации

Адаптер Yunhu поддерживает одновременную настройку и работу нескольких аккаунтов ботов Yunhu.

```toml
# config.toml
[Yunhu_Adapter.accounts.bot1]
token = "your_bot1_token"  # Token бота (обязательно)
mode = "ws"  # Режим приёма (опционально, по умолчанию "ws"; допустимые значения: "ws", "webhook")
webhook_path = "/webhook/bot1"  # Путь Webhook (опционально, по умолчанию "/webhook")
enabled = true  # Включён ли аккаунт (опционально, по умолчанию true)

[Yunhu_Adapter.accounts.bot2]
token = "your_bot2_token"  # Token второго бота
webhook_path = "/webhook/bot2"  # Независимый путь webhook
enabled = true
```

**Описание параметров:**
- `token`: API token, выдаваемый платформой Yunhu (обязательно)
- `mode`: режим приёма (опционально, по умолчанию `"ws"`; допустимые значения `"ws"`, `"webhook"`)
- `webhook_path`: HTTP-путь приёма событий Yunhu (опционально, по умолчанию "/webhook"; только режим webhook)
- `enabled`: включён ли этот аккаунт (опционально, по умолчанию true)

**Важные замечания:**
1. ID бота на платформе Yunhu **определяется автоматически во время выполнения**; указывать его в конфигурации не нужно
2. В режиме webhook у каждого бота должен быть свой `webhook_path` для приёма собственных событий webhook
3. При настройке webhook на платформе Yunhu задайте соответствующий URL для каждого бота, например:
   - Bot1: `https://your-domain.com/webhook/bot1`
   - Bot2: `https://your-domain.com/webhook/bot2`

### Указание бота через Send DSL

Метод `Using()` позволяет выбрать, какой бот отправляет сообщение. Он принимает два вида аргументов:
- **Имя аккаунта**: имя бота в конфигурации (например, `bot1`, `bot2`)
- **bot_id**: значение `bot_id` в конфигурации

```python
from ErisPulse.Core import adapter
yunhu = adapter.get("yunhu")

# Отправка с указанием имени аккаунта
await yunhu.Send.Using("bot1").To("user", "user123").Text("Hello from bot1!")

# Отправка с указанием bot_id (автоматическое сопоставление с аккаунтом)
await yunhu.Send.Using("30535459").To("group", "group456").Text("Hello from bot!")

# Без указания используется первый включённый бот
await yunhu.Send.To("user", "user123").Text("Hello from default bot!")
```

> **Подсказка:** при использовании `bot_id` система автоматически находит соответствующий аккаунт в конфигурации. Это особенно полезно при ответах на события: можно напрямую использовать `event["self"]["user_id"]` для ответа через тот же аккаунт.

### Идентификация бота в событиях

Полученные события автоматически содержат соответствующую информацию `bot_id` (с 4.6.2 также внедряется внутреннее имя аккаунта `self.account_id`):

```python
from ErisPulse.Core.Event import message

@message.on_message()
async def handle_message(event):
    if event["platform"] == "yunhu":
        # Получить ID бота, породившего событие
        bot_id = event["self"]["user_id"]
        account_id = event["self"].get("account_id", "")  # Внутреннее имя аккаунта (например, bot1)
        print(f"Сообщение от бота: {bot_id} (аккаунт: {account_id})")

        # С 4.6.2 event.reply() автоматически маршрутизируется на принявший аккаунт; просто отвечайте
        await event.reply("Ответное сообщение")

        # Явное указание аккаунта по-прежнему работает
        yunhu = adapter.get("yunhu")
        await yunhu.Send.Using(bot_id).To(
            event["detail_type"],
            event["user_id"] if event["detail_type"] == "private" else event["group_id"]
        ).Text("Ответное сообщение")
```

> **Подсказка**: `call_api` поддерживает двойную совместимость полей аккаунта: `account_id` (стандартное имя) и `_account_id` (старое имя); `Using()` фреймворкового ApiDSL и фолбэк аккаунта события (`send_context`) адаптируются автоматически.

### Информация в логах

Адаптер автоматически включает информацию `bot_id` в логи для отладки и трассировки:

```
[INFO] [yunhu] [bot:30535459] Получено личное сообщение от пользователя user123
[INFO] [yunhu] [bot:12345678] Сообщение отправлено успешно, message_id: abc123
```

### Интерфейсы управления

```python
# Получить информацию обо всех аккаунтах
bots = yunhu.bots

# Проверить, включены ли аккаунты
bot_status = {
    bot_name: bot_config.enabled
    for bot_name, bot_config in yunhu.bots.items()
}

# Динамическое включение/отключение аккаунтов (требуется перезапуск адаптера)
yunhu.bots["bot1"].enabled = False
```

### Совместимость со старой конфигурацией

Старая конфигурация `[Yunhu_Adapter.bots.*]` (с полем `bot_id`) автоматически мигрирует в формат `accounts` (`bot_id` теперь определяется автоматически во время выполнения; значения в конфигурации игнорируются); рекомендуется как можно скорее перейти на новый формат.