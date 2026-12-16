# 贡献指南

欢迎补全词条、新增语言包或修复问题。提交前请先阅读本指南与
[翻译规范](TRANSLATION.md)。

## 开发环境

- Python 3.10+（开发环境使用 3.13 及以上）
- 标准库 `tkinter`（Windows 官方安装包默认附带）
- 运行时依赖：`websocket-client`（CDP 页面连接）、`pillow`（界面与托盘图标）、
  `pystray`（系统托盘常驻）

## 目录约定

- 语言包：`locales/<语言代码>.json`
- 补丁器源码：`src/`
- 打包脚本：`scripts/`
- 文档：`docs/`

## 补全已有语言包

1. 对照运行页面中面向用户的界面文案，把「原文 → 译文」写入对应语言包的
   `strings` 字段；高频功能词、按钮与短语应优先收录，以固定在线兜底可能产生的直译偏差。
2. 按 [翻译规范](TRANSLATION.md) 自检占位符与术语。
3. 运行命令行扫描确认语言包可正常加载：

   ```bash
   python main.py --list-langs
   ```

## 新增语言包

1. 复制 `locales/zh-CN.json` 为 `locales/<语言代码>.json`，语言代码遵循 BCP 47
   （如 `zh-TW`、`ja-JP`、`ko-KR`、`ru-RU`、`fr-FR`、`de-DE`、`es-ES`）。
2. 填写 `meta`：`id`、`name`、`english_name`、`target`、`target_version`、
   `last_updated`、`status`。
3. 先以英文原文作为键，逐条填入译文；暂未收录的条目在界面先交在线兜底，仍不可译时保持英文。
   已有整份译文对照表时，可用 `python scripts/merge_locale.py --lang <语言代码> --map <对照表.json>`
   生成语言包，脚本按简体中文的词条顺序输出并统计缺译条数。
4. 语言包放入 `locales/` 目录即被自动发现，无需在代码中注册；同时在
   `src/core/ui_i18n.py` 的 `TARGET_LANGUAGES` 登记，界面的语言包列表才会出现该语种。

## 补丁器界面词条

补丁器界面词条位于 `src/core/ui_i18n.py`：`UI_LANGUAGES` 登记可选界面语言，`STRINGS` 按语言 ID 存放词条（默认简体中文为 `zh-CN`）：

- 带占位符的词条（如 `{cached}`、`{n}`、`{sec}`）须在译文中原样保留。
- 新增界面语言时，在 `UI_LANGUAGES` 登记语言 ID，并在 `STRINGS` 补齐对应词条；缺失词条自动回退简体中文。
- 界面文案须控制在侧栏与按钮可容纳的长度，避免长词在窄栏内被折断。

## 提交规范

- 提交信息使用简明中文描述，格式如 `docs: 补全首页引导词条`、`feat: 新增繁体中文语言包`。
- 不提交目标程序的可执行文件、动态链接库、解包前端资产与打包产物（已在 `.gitignore` 中忽略）。
- 不随仓库分发被本地化程序的任何原始二进制文件。

## 报告问题

提交 Issue 时请附上：目标程序版本、操作系统、所用语言包、补丁器日志，以及
出现问题的界面截图；不要提交包含账户、密钥或隐私信息的内容。
