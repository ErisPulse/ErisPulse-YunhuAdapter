# 更新日志

所有版本更新遵循 [语义化版本控制](https://semver.org/lang/zh-CN/) 规范。

> **如何阅读本日志**
> 每个版本分为 "新增"/"变更"/"修复"/"移除"/"废弃" 等部分。建议开发者在升级前先阅读对应版本的 Breaking Change 和修复内容。

> **贡献日志**
> 如需为新版本添加日志，请在对应版本号下补充内容，并注明日期和主要贡献者。

---

## 规则

### 必须包含的信息
1. **贡献者信息**：每项变更必须标明贡献者，格式为 `@Github用户名`
2. **变更类型**：明确标识变更类型（新增/变更/修复/移除/废弃等）
3. **日期信息**：版本发布日期采用 `YYYY/MM/DD` 格式

### 示例格式

```markdown
## [version] - 2025/08/20
> 开发版本

### 新增

- By [贡献者](https://github.com/贡献者)
  - `模块名` 模块新增功能描述：
    - 具体功能点1
    - 具体功能点2
```

---

## [4.7.1] - 2026-12-15

### 修复

- 移除按业务帧接收空闲（90s）判定半开并重连的逻辑：底层 aiohttp 心跳 ping/pong 不可见于 `receive()`，安静连接会被周期性误判重连；半开检测改由 aiohttp 心跳（pong 超时以 ERROR 帧结束 `receive()`）负责。

## [4.7.0] - 2026-12-13

> 开发版本

### 新增

- 官方开放 API 群组能力：`get_group_list`（GET /bot/groups）、`get_group_member_list` / `get_group_member_info`（GET /group/members，需群主或管理员开启成员列表授权）
- `get_self_info` 优先使用官方 GET /bot/info（含停用/封禁状态），启动 bot_id 获取不再依赖空群探测（探测保留为兜底）
- `get_status` / `get_version` 本地实现；`get_supported_actions` 声明同步扩展
- 群消息 @ 通知：发送时写入 `content.at` 用户 ID 列表（仅群聊生效）
- 内容类型：文章（`yunhu_post`）、音视频通话（`yunhu_live`）与未知类型降级段（`yunhu_content`，含 alt_message）
- 事件字段：`bot.setting` 解析 settingJson 并补充 group_name/avatar；快捷菜单补充 bot_id/sender_type/send_time/chat_type；按钮事件补充 recv_id/recv_type/msg_id

### 变更

- **行为变更**：标准按钮行归一化输出官方字段 `text` / `actionType`（link → 1、copy → 2、callback → 3 点击汇报）
- **行为变更**：未识别事件不再产出 `type="unknown"`，改为 `notice` + `detail_type="yunhu.unrecognized_event"`（原始数据保留在 `yunhu_raw`）
- `get_group_info` 改用官方 GET /group/info，data 增加 permissions / msg_type_limit / 封禁字段；`group_create_by` 保留为空串以兼容既有消费方
- 媒体上传增加体积前置校验：图片 10MB、视频/文件 20MB（超限返回 10003）
- `gag_group_member` 校验禁言时长仅接受 0/600/3600/21600/43200/-1

### 修复

- 官方错误码映射：1002 → 10003，1003/1004/1005/1007 → 34100（平台 message 透传，原始响应保留）

---

## [4.6.10] - 2026-12-13

### 修复

- `call_api` 对未实现的 OneBot12 标准动作（含 `send_message`、`get_status`/`get_version`/`get_latest_events`、频道体系等 24 个）改为在账户解析与网络之前本地返回 `retcode=10002`，无账户时不再抛 `ValueError`、也不再透传到开放 API 返回平台错误。
- `call_api("delete_message", ...)` 路由到 `Api.delete_message`（此前掉入 POST 端点透传），与 `get_supported_actions` 声明一致。

## [4.6.9] - 2026-12-11

### 新增

- 声明 `min_sdk_version = "2.7.1"`：ErisPulse 低于该版本时加载期报错并跳过本适配器。

## [4.6.8] - 2026/12/11

### 新增

- 公共 `get_supported_actions`（Api DSL 与 call_api 本地应答，不依赖账户与网络）：返回适配器本地实现的标准动作列表；平台端点与 yunhu.* 扩展透传、不支持动作 10002，语义见 platform-features.md。

## [4.6.7] - 2026/12/11

### 修复

- 清除静默吞异常：WS 清理/重连、HTTP 客户端释放、meta 事件、版本检测与 filetype MIME/扩展名探测失败等路径分级记录日志（带 Bot 上下文），探测失败走后缀兜底软降级。

## [4.6.6] - 2026/12/11

### 修复

- WS 重连改为指数退避+抖动+上限（1s 起、60s 封顶，连续失败 8 次后冷却 300s 再试探，不永久停止）；接收空闲超过 90s 判定半开连接并触发重连，断开时显式关闭旧连接（5s 上限），连接稳定存活 60s 后退避计数清零。

## [4.6.5] - 2026/12/11

### 变更

- `call_api("upload_file")` 路由到 `Api.upload_file` 原生上传（按 image/video/file 自动判类），不再落入平台端点 POST 兜底；`call_api("get_file")` 保持代理下载。
- `upload_file_fragmented` / `get_file_fragmented` 及阶段方法加入不支持集合，返回 `retcode=10002`；平台真实失败仍透传 `34100`。

## [4.6.4] - 2026/12/09

### 修复

- `Api.list_group_tags` 改为 POST `/group/tag/list`（平台该端点仅接受 POST；此前 GET 打到 404 空响应，被兜底成 `code:-1` 并误报 `retcode=10002`）。`GetTagList` DSL 与 `yunhu.tag.list` 扩展动作本走 POST，不受影响。

## [4.3.0] - 2026/08/06

### 新增
- **标准 Api 动作（ApiDSL）**：新增 `Api` 内部类，提供跨平台标准动作
  - `get_self_info()` / `get_user_info(user_id)` / `get_group_info(group_id)`：通过公开 Web API（chat-web-go.jwzhd.com，非官方）实现信息查询，返回数据含昵称/头像/人数/VIP 等扩展字段，并输出信息日志
  - `upload_file(*, type, name, ...)`：自动判定 image/video/file 类别上传到对应端点
  - `get_file(file_id)`：云湖 file_id 即下载 URL，直接返回
  - `delete_message(message_id, *, chat_id, chat_type)`：撤回消息（云湖要求 chat_id+chat_type）
  - 不支持的标准动作（get_friend_list / get_group_list / 群成员 / set_group_name / leave_group）返回 retcode=10002
- **平台扩展动作**：通过 `Api.call("yunhu.xxx", ...)` 调用云湖特有动作
  - `yunhu.recall` / `yunhu.kick` / `yunhu.ban` / `yunhu.unban`
  - `yunhu.tag.create/edit/delete/list/relate/relate_cancel`
  - `yunhu.set_member_title` / `yunhu.unset_member_title`（标签≈头衔的原生语义别名，内部映射到 tag.relate）
  - `yunhu.msg_type_limit` / `yunhu.get_messages` / `yunhu.bot_info` / `yunhu.user_homepage`
- **EventMixin 事件扩展方法**：事件对象可直接调用 `get_sender_role()` / `get_sender_title()` / `get_button_value()` / `get_a2ui_action()` / `get_command()` / `get_menu_id()` / `get_setting()` 等
- **声明式翻译键（I18nClass）**：配置字段的 zh-CN/en 翻译集中声明，框架自动注册
- **全局配置类（ConfigClass）**：`base_url` / `web_api_base_url` / `ws_base_url` 可配置（带默认值）

### 变更
- Converter 继承 `BaseConverter` 基类，复用公共字段构建与消息段辅助方法
- 配置字段 metadata 迁移到 `ui` 新格式（兼容 `webui` 旧格式）
- 事件新增标准 `role` 字段（由 senderUserLevel 映射）与 `user_avatar` 字段
- 新增 `on_config_update` 热更新回调，API 地址变更时自动同步
- 网络层统一使用 `ErisPulse.Core.client`，不再顶层依赖 aiohttp（仅 multipart 上传处函数内局部导入 FormData）
- **上传逻辑重构**：下载改用 `resp.read()`（修复 `resp.raw.content.iter_chunked` 流式读取因 client eager-read 导致的 "Connection closed" 失败）；类型检测 / multipart 上传 / 失败回退文案统一为适配器级共享辅助方法（`_detect_extension` / `_build_upload_filename` / `_perform_upload` / `_extract_upload_key`）
- **Api 扩展参数映射修复**：`tag.*` / `msg_type_limit` 等扩展动作补全 OB12→云湖参数键名翻译（group_id→groupId 等）
- **call_api 参数清理**：剔除 `ApiDSL._merge_context` 泄漏的 `account_id` 参数，避免其进入请求体/查询串导致 "Invalid variable type"
- **call_api 响应数据保留**：非批量成功响应不再用 `{"message_id", "time"}` 覆盖平台返回的真实 `data`（如标签列表 / 历史消息 / 看板），发送类响应仍注入 `message_id`/`time` 保持向后兼容
- `yunhu.bot_info` / `yunhu.user_homepage` 扩展动作返回标准化 OB12 响应（含 `self` 字段），并记录查询日志

### 移除
- 移除 `aiohttp` 直接依赖（ErisPulse 已内置，无需重复声明）

---

## [3.6.0] - 2026/02/12  

### 新增
- 链式修饰支持：新增 `.Reply(message_id)` 等链式修饰方法，支持消息回复等操作
- OneBot12消息格式支持：新增 `.Raw_ob12()` 方法，支持发送OneBot12格式消息
- 多机器人配置及管理：支持通过 bot_id 识别机器人账户，同时配置多个云湖机器人
- 日志信息优化：增强日志中的bot_id识别信息，便于调试和追踪

## [3.4.0] - 2025/08/21

### 变更
- 向 `convert` 模块添加 `yunhu_raw_type` 字段
- 删除提交原始数据的接口（交由ErisPulse处理原生事件分发）

---

## [3.3.2] - 2025/08/20

### 修复
- 修复config调用问题

---

## [3.2.1] - 2025/08/20

### 修复
- 修复流式发送时返回信息为非OneBot12格式的错误

---

## [3.2.0] - 2025/08/20

### 新增
- 平台原生事件映射关系添加原始事件提交

### 变更
- 修改注册路由的方法为最新实现，移除原兼容性模式

### 移除
- 移除 `CheckExist` 发送接口

---

## [2.8.0]

### 新增
- 添加 ErisPulse 2.0.0 对于OneBot12协议对转的兼容

---

## [2.7.0]

### 新增
- 编辑消息支持传入按钮
- 上传文件时可以传入文件名（包括流式）

---

## [2.6.0]

### 新增
- File/Image/Video 支持流式上传模式