# 打包与发布流程

## 版本号

遵循语义化版本号：`MAJOR.MINOR.PATCH`。

- `MAJOR`：补丁流程或语言包格式发生不兼容变更；
- `MINOR`：新增语言包、新增功能补丁规则；
- `PATCH`：词条修订、缺陷修复。

每次发布前更新根目录 `CHANGELOG.md`，并在 `src/__init__.py` 同步 `__version__`。

## 打包前检查

1. 目标程序已退出，无残留进程占用。
2. 语言包通过加载校验：`python main.py --list-langs`。
3. 在干净环境完成一次「启动并注入」闭环，确认：
   - 经本工具拉起的目标程序可正常启动；
   - 已收录词条显示为译文，未收录文本经在线接口回写后生效；
   - 页面动态切换后译文仍跟随生效；
   - 结果页日志展示缓存命中与在线翻译统计；
   - 关闭主窗口后补丁器收起到托盘，托盘菜单可重新打开主界面或退出；
   - 「原版启动」可不注入译文直接拉起。

## 本地构建

```bash
pip install pyinstaller websocket-client pillow pystray

# 目录模式（启动快，推荐作为分发包）
python scripts/build.py

# 单文件模式
python scripts/build.py --onefile
```

产物位于 `dist/` 目录。分发包须包含：

```text
CopilotL10n/
├─ CopilotL10n.exe（或入口脚本）
├─ locales/
└─ 运行所需的随包依赖
```

## 产物核验

- 解压分发包后，在无开发环境的干净机器上启动图形界面，确认可探测目标、选择语言、
  完成启动注入。
- 计算产物压缩包的 SHA-256 并记录到 Release 说明，供使用者核对完整性。

## 安装程序（推荐分发给最终用户）

`installer/setup_ui.py` 是自带界面的安装向导，风格与补丁器本体一致（白底、圆角、
Microsoft YaHei UI），默认安装到 `D:\CopilotL10n`，安装时创建桌面与开始菜单快捷方式、
写入 HKCU 卸载信息，并在安装目录生成卸载入口。

```bash
# 先构建主程序（目录模式），再打安装包
python scripts/build.py
python scripts/build_installer.py
```

产物：`dist/CopilotL10n-Setup.exe`（单文件，内含压缩后的主程序）。

- 安装：双击运行，按「下一步 → 同意协议 → 选择位置 → 安装」完成。
- 无人值守安装：`CopilotL10n-Setup.exe --auto --dir=D:\CopilotL10n`（跳过向导，直接安装）；
  加 `--silent` 则安装完成后不自动启动补丁器。
- 卸载：开始菜单或「应用和功能」中的条目，也可直接运行安装目录内的
  `卸载 Copilot 本地化补丁器.exe`；无人值守卸载加 `--uninstall --silent`。
  卸载会删除安装目录、快捷方式与注册表项，译文缓存保留在用户数据目录。
- 安装包不做驱动级注册，全部写入用户目录与 HKCU，无需管理员权限。

注意：`installer/payload.zip`、`build/`、`dist/` 均被 `.gitignore` 排除，不进入 Git 历史；
分发包只通过 Release 资产提供。

## GitHub 发布流程

1. **初始化仓库**（首次）：

   ```bash
   git init
   git add .
   git commit -m "chore: 初始化汉化补丁器"
   ```

2. **创建远程仓库**：在 GitHub 新建空仓库（不勾选自动生成 README / LICENSE，
   避免与本地文件冲突），然后关联：

   ```bash
   git remote add origin https://github.com/<用户名>/<仓库名>.git
   git branch -M main
   git push -u origin main
   ```

3. **打标签并发布 Release**：

   ```bash
   git tag -a v1.0.0 -m "v1.0.0 初始版本"
   git push origin v1.0.0
   ```

   在仓库页面 `Releases → Draft a new release` 选择对应标签，上传分发包压缩包
   与校验值，填写更新说明（取自 `CHANGELOG.md`）。

4. **发布边界**：
   - 仓库只提交补丁器源码、语言包与文档；
   - 不提交被本地化程序的原始可执行文件、动态链接库或任何解包前端资产；
   - 大型分发包通过 Release 资产分发，不纳入 Git 历史。

## 发布后回归

- 核对 Release 资产可下载、校验值一致；
- 全新环境按 README「快速开始」走一遍完整流程；
- 记录官方版本更新带来的适配变化，必要时调整 `src/core/compat.py` 中的
  支持版本与已知哈希。
