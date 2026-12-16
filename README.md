# GitHub Copilot 桌面端本地化补丁

面向 **GitHub Copilot Desktop**（Windows x64）的图形化本地化启动器：自动探测目标程序，
以运行时注入方式加载可插拔语言包译文。全程不改动原程序、不生成整包副本；静态词典
优先命中，未收录的界面文本由在线翻译接口补充并写入本机缓存，补丁器驻留后台跟随界面
动态刷新。

> 本项目为**非官方第三方本地化补丁**，与 GitHub Inc. 无关联；仅供个人学习与本地化使用，
> 请遵守原软件许可，风险自行承担。详见 [docs/LEGAL.md](docs/LEGAL.md)。

---

## 功能特性

- **启动器注入**：图形界面引导，自动定位目标程序，选择语言后由本工具拉起并注入译文。
- **不写原程序**：仅在运行时向页面上下文注入词典脚本，不修改可执行文件与安装目录。
- **两级译文**：静态语言包词典优先（覆盖全部前端界面文案）；未收录文本交在线接口翻译，结果存入本机缓存，
  同一文本在同一语言下不会重复联网；接口不可用时保留原文。
- **后台常驻**：注入后补丁器收起到系统托盘，持续监听界面动态文本；从托盘菜单可重新
  打开主界面或退出程序。
- **语言包可插拔**：新增语言只需添加一份 JSON，无需改动补丁器代码。
- **兼容校验**：启动前比对程序版本与适配信息，版本不一致时明确提示。
- **多语言界面**：补丁器自身界面支持简体中文、English、日本語、한국어、Русский、Français、Deutsch、Español 八种语言，右上角弹层切换并持久化；目标程序译文可在简 / 繁 / 日 / 韩语言包中选择。
- **动态跟随**：注入脚本监听页面变更，随界面动态渲染持续替换可见文本。
- **安装包**：提供单文件安装程序（约 34 MB，含程序与词典），默认装到 `D:\CopilotL10n`，创建桌面与开始菜单快捷方式，在系统「应用和功能」里登记卸载入口；无需管理员权限。安装向导与卸载程序同样支持上述八种界面语言，右上角弹层切换并持久化。安装目录内另附「卸载 Copilot 本地化补丁器.exe」，可完全清理程序文件。

## 适用范围

| 项目 | 说明 |
| --- | --- |
| 目标程序 | GitHub Copilot Desktop |
| 适配版本 | 1.8.0、1.7.0（Windows x64 / PE） |
| 界面译文语言 | 简体中文、繁体中文、日本語、한국어、Русский、Français、Deutsch、Español |
| 技术形态 | Tauri 应用，WebView2 渲染；经 CDP 调试通道在运行时注入词典脚本 |
| 不支持 | 32 位程序、macOS / Linux 版本 |

> 官方版本更新后，界面文案可能变动；如版本号未在适配列表中，建议先按
> [贡献指南](docs/CONTRIBUTING.md) 重新核对并补全语言包。

## 工作原理

```text
探测目标程序 → 版本 / 兼容性校验 → 选择语言包
      → 附加 WebView2 调试参数启动目标程序 → 经 CDP 连接页面
      → 注入词典脚本（遍历可见文本与无障碍标签，并监听动态变更）
      → 未收录文本进入待译队列，后台线程分批送在线接口翻译并回写，结果本机缓存
```

注入仅在经本工具拉起的实例中生效；直接双击原程序图标打开的实例不经过本通道。
补丁器只处理前端显示文本，不绕过授权、不修改功能逻辑、不附带原程序二进制。

## 译文说明

- **静态词典**：`locales/` 下的语言包收录高频界面文案，命中即替换，离线可用、译文稳定。
  覆盖范围含按钮、标题、设置项与悬停提示；产品名、用户名、终端配色方案名按原样保留。
- **在线兜底**：词典未覆盖的文本由公共翻译接口临时翻译，仅用于补足界面显示；专有名词、
  长句与部分短语的机器译文可能不够准确，可在语言包中补充对应词条以固定译文。
- **本地缓存**：译文缓存在本机用户数据目录，清理缓存不会影响程序运行，仅会使未收录
  文本重新走一次在线翻译。
- **网络要求**：在线兜底需保持网络连接；词典命中的部分不依赖网络。

---

## 快速开始（普通用户）

1. 从 Releases 下载对应分发包，解压到任意目录。
2. 若 GitHub Copilot 正在运行，请先完全退出，避免重复实例占用。
3. 运行补丁器：
   - 图形界面：双击 `CopilotL10n.exe`（或解压目录中的可执行文件）。
   - 命令行：`python main.py`（无参数默认进入图形界面）。
4. 按向导逐步操作：在「目标程序」页确认路径与版本，在「选择语言」页挑选语言，
   在「确认信息」页核对汇总，点击「启动并注入」。
5. 处理完成后在「执行结果」页查看注入状态；如需不注入译文直接打开，可点击「原版启动」。
6. 向导结束后补丁器驻留托盘；关闭主窗口不会退出后台监听，从托盘菜单选择「退出」才会结束程序。

### 常用命令行

```bash
# 扫描本机目标程序
python main.py --scan

# 列出可用语言包
python main.py --list-langs

# 指定目标与语言，启动并注入译文
python main.py --target "D:\GitHub Copilot\github.exe" --lang zh-CN

# 仅以原版方式启动，不注入译文
python main.py --plain
```

---

## 目录结构

```text
copilot-desktop-l10n/
├─ main.py                  # 根入口
├─ locales/                 # 可插拔语言包（JSON 外置词典）
│  ├─ zh-CN.json
│  ├─ zh-TW.json
│  ├─ ja-JP.json
│  ├─ ko-KR.json
│  ├─ ru-RU.json
│  ├─ fr-FR.json
│  ├─ de-DE.json
│  └─ es-ES.json
├─ src/
│  ├─ cli.py                # 命令行兜底入口
│  ├─ paths.py              # 资源 / 数据目录解析
│  ├─ core/
│  │  ├─ app_detect.py      # 目标探测、版本与哈希
│  │  ├─ compat.py          # 适配信息与兼容性校验
│  │  ├─ locale_bundle.py    # 语言包模型与加载校验
│  │  ├─ launcher.py         # 启动器：CDP 连接、词典注入与后台回写
│  │  ├─ translator.py       # 在线翻译服务：批量、缓存与线程安全
│  │  ├─ process_lock.py     # 单实例互斥体与已有窗口唤醒
│  │  └─ ui_i18n.py          # 补丁器界面词条与目标语言包登记
│  └─ ui/
│     ├─ app.py             # tkinter 图形界面
│     └─ tray.py            # 系统托盘常驻管理
├─ scripts/
│  ├─ build.py              # PyInstaller 打包脚本
│  └─ build_installer.py    # 生成单文件安装包（内含程序与词典）
├─ installer/
│  └─ setup_ui.py           # 安装 / 卸载向导界面
├─ assets/                  # 界面与打包图标（app_icon.png，app.ico 打包时生成）
└─ docs/                    # 翻译规范、贡献、打包、合规文档
```

## 语言包格式

语言包为 JSON，位于 `locales/<语言代码>.json`：

```json
{
  "meta": {
    "id": "zh-CN",
    "name": "简体中文",
    "target": "GitHub Copilot Desktop",
    "target_version": "1.8.0",
    "last_updated": "2026-12-15",
    "status": "draft"
  },
  "strings": {
    "Add a project": "添加项目"
  }
}
```

- `strings` 中键为界面原文，值为译文；未收录的原文先交在线兜底，仍不可译时保持不变。
- 占位符（`{name}`、`${expr}`、`%s`、`%d` 等）必须在译文中原样保留。
- 翻译规范与术语表见 [docs/TRANSLATION.md](docs/TRANSLATION.md)。

## 从源码运行

```bash
# 环境：Python 3.10+（推荐 3.13 及以上），需使用官网完整安装包（自带 Tcl/Tk 与 tkinter）
pip install websocket-client pillow pystray
python main.py
```

> 精简版或嵌入式 Python 可能不含 Tcl/Tk 运行时，会导致图形界面无法启动；
> 打包也应在带完整 Tcl/Tk 的解释器下进行。

打包发布：

```bash
pip install pyinstaller websocket-client pillow pystray
# 目录模式（启动快，推荐）
python scripts/build.py
# 或单文件模式
python scripts/build.py --onefile
```

## 文档

- [翻译规范与术语表](docs/TRANSLATION.md)
- [贡献指南与新增语言包](docs/CONTRIBUTING.md)
- [打包与发布流程](docs/PACKAGING.md)
- [合规与免责声明](docs/LEGAL.md)

## 技术生态

- [Tauri](https://tauri.app) 与 [WebView2](https://developer.microsoft.com/microsoft-edge/webview2/) 应用框架。
- Chrome DevTools Protocol（CDP）页面脚本注入通道。

## 许可

补丁器工具与本仓库内撰写的译文采用 [MIT 许可证](LICENSE)。该许可不授予对被本地化
第三方程序的任何权利，原程序的许可条款继续有效。
