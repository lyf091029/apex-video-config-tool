# APEX 画质配置工具 / APEX Video Config Tool

[简体中文](#简体中文) · [English](#english)

**宣传片 / Promo Video (38s, 1080p)**：[在线观看或下载 MP4](https://github.com/lyf091029/apex-video-config-tool/releases/download/v1.0.0/APEX-Video-Config-Tool-Promo.mp4)

一款面向 Windows 的 Apex Legends `videoconfig.txt` 图形化管理工具：自动跨盘定位真正生效的配置文件，提供一键预设与逐项精细调校，写入前自动备份，应用后询问是否将文件设为只读。

A Windows GUI/CLI utility for Apex Legends `videoconfig.txt`: it automatically locates the **active** config across drives (Windows "Saved Games" can be relocated), offers one-click presets plus 35 fine-grained settings, backs up before every write, and asks whether to set the file read-only after applying.

---

## 简体中文

### 功能亮点

- **跨盘自动定位**：读取注册表中的 `FOLDERID_SavedGames`（`{4C5C32FF-BB9D-43B0-B5B4-2D72E54EAAA4}`），并扫描所有固定盘符常见目录；按 `settings.cfg` / `psoCache.pso` 的最新写入时间判定当前生效副本，避免改错 C 盘里的旧文件。
- **一键画质预设**：竞技优先、均衡画质、最低画质、最高画质；另可快捷设置分辨率、显示模式（全屏 / 无边框 / 窗口）、垂直同步与自适应分辨率。
- **35 项精细调校**：按显示与画面、纹理、模型与特效、阴影与光照分类，支持搜索、数值/下拉控件、修改高亮与单项还原。
- **安全写入流程**：变更预览（`旧值 → 新值`）→ 确认后自动生成 `videoconfig.txt.bak_时间戳` 备份 → 写入 → **弹窗询问是否设为只读** → 一键恢复备份。
- **只读属性双向切换**：当前可写时可「设为只读 / 保持可写 / 暂不修改」，当前只读时可「保持只读 / 取消只读 / 暂不修改」；防止游戏退出时覆盖手动配置。
- **游戏运行保护**：检测到 `r5apex.exe` 运行时阻止写入，避免退出游戏后配置被覆盖。
- **Material 3 风格界面**：浅色 / 深色主题切换，PySide6 原生渲染；同时提供 PowerShell 命令行版本。

### 为什么文件不一定在 C 盘？

Apex 的配置不在游戏安装目录，而在 Windows「保存的游戏」已知文件夹下：`Saved Games\Respawn\Apex\local\videoconfig.txt`。该文件夹是**可重定向**的（注册表 `HKCU\Software\Microsoft\Windows\CurrentVersion\Explorer\User Shell Folders`），因此可能位于 D 盘或其他盘。本工具会自动解析真实位置，并在「路径与备份」页列出所有发现的副本与时间戳。

### 快速开始

**方式一：使用打包好的 exe**

运行由 `build_exe.ps1` 生成的 `APEX画质配置工具.exe`（单文件，无需安装 Python）。

**方式二：从源码运行**

```powershell
python -m pip install -r requirements.txt
python qt_app.py
```

**方式三：打包为 exe**

```powershell
python -m pip install -r requirements.txt
powershell -ExecutionPolicy Bypass -File .\build_exe.ps1
```

产物输出到项目根目录的 `APEX画质配置工具.exe`。

**命令行版本（PowerShell）**

```powershell
# 只查看发现哪些盘、哪份生效
.\apex_videoconfig.ps1 -List

# 预演变更，不写入
.\apex_videoconfig.ps1 -Preset competitive -Width 1920 -Height 1080 -WhatIf

# 正式应用（先退出游戏）
.\apex_videoconfig.ps1 -Preset competitive -Width 1920 -Height 1080

# 只改指定参数
.\apex_videoconfig.ps1 -Set @{ 'mat_antialias_mode' = '12'; 'csm_enabled' = '0' }
```

### 预设对照

| 预设 | 定位 | 特点 |
|---|---|---|
| 竞技优先 (competitive) | 推荐 · 高帧率 | 关闭阴影与冗余特效，保留较高纹理预算与敌人可见度 |
| 均衡画质 (balanced) | 折中方案 | 保留太阳阴影，关闭点光源阴影与粒子特效 |
| 最低画质 (low) | 极限帧数 | 对应游戏内最低档，并关闭游戏菜单无法关闭的项 |
| 最高画质 (high) | 画面优先 | TSAA、最高纹理预算、完整阴影与光效 |

### 项目结构

```
.
├── README.md               # 中英双语说明
├── app.py                  # 核心引擎：跨盘定位、预设、解析/写入、备份、只读属性
├── qt_app.py               # PySide6 图形界面
├── apex_videoconfig.ps1    # PowerShell 命令行工具
├── build_exe.ps1           # 一键打包脚本
├── requirements.txt
├── scripts/make_icon.py    # 生成应用图标
└── ui/                     # 图标与 WebView 预览界面（可选）
```

### 注意事项

- 应用设置前请先**退出 Apex Legends**，否则游戏退出时会覆盖 `videoconfig.txt`。
- 本工具只编辑 `videoconfig.txt`，不修改游戏程序文件、反作弊组件或注册表游戏项。
- 每次写入都会在同目录生成时间戳备份；如出现异常，可在「路径与备份」中一键恢复，或手动把 `.bak_时间戳` 改名回 `videoconfig.txt`。
- 设为只读后若想在游戏内调整画质，需先在工具中取消只读或手动去掉文件只读属性。
- 本项目为第三方社区工具，与 Respawn Entertainment / Electronic Arts 无关联。

---

## English

### Features

- **Cross-drive auto-detection**: resolves Windows `FOLDERID_SavedGames` (`{4C5C32FF-BB9D-43B0-B5B4-2D72E54EAAA4}`) from the registry and scans common folders on every fixed drive. It picks the **active** copy using the latest `settings.cfg` / `psoCache.pso` timestamps, so you never accidentally edit a stale copy on another drive.
- **One-click presets**: Competitive, Balanced, Lowest, Highest — plus quick controls for resolution, display mode (fullscreen / borderless / windowed), V-Sync and adaptive resolution.
- **35 fine-grained settings**: grouped into Display, Textures, Models & Effects, and Shadows & Lighting, with search, numeric/dropdown controls, modified highlighting and per-row reset.
- **Safe write flow**: diff preview (`old → new`) → automatic timestamped `videoconfig.txt.bak_YYYYMMDD_HHMMSS` backup → write → **post-apply prompt asking whether to set the file read-only** → one-click backup restore.
- **Bidirectional read-only toggle**: when writable, choose *Set read-only / Keep writable / Don't change*; when read-only, choose *Keep read-only / Remove read-only / Don't change*. Read-only prevents the game from overwriting your config on exit.
- **Running-game guard**: blocks writes while `r5apex.exe` is running.
- **Material 3 inspired UI**: light/dark themes, native PySide6 rendering; also ships a PowerShell CLI version.

### Why the config may not be on C:

Apex stores `videoconfig.txt` in the Windows **Saved Games** known folder (`Saved Games\Respawn\Apex\local\videoconfig.txt`), not in the game install directory. That folder is relocatable via `HKCU\Software\Microsoft\Windows\CurrentVersion\Explorer\User Shell Folders`, so it can live on D: or another drive. This tool resolves the real path and lists every discovered copy with timestamps on the **Paths & Backups** tab.

### Getting started

**Option 1: Prebuilt executable**

Run `APEX画质配置工具.exe` produced by `build_exe.ps1` (single file, no Python required).

**Option 2: Run from source**

```powershell
python -m pip install -r requirements.txt
python qt_app.py
```

**Option 3: Build the executable**

```powershell
python -m pip install -r requirements.txt
powershell -ExecutionPolicy Bypass -File .\build_exe.ps1
```

The exe is written to the repository root as `APEX画质配置工具.exe`.

**PowerShell CLI**

```powershell
.\apex_videoconfig.ps1 -List
.\apex_videoconfig.ps1 -Preset competitive -Width 1920 -Height 1080 -WhatIf
.\apex_videoconfig.ps1 -Preset competitive -Width 1920 -Height 1080
.\apex_videoconfig.ps1 -Set @{ 'mat_antialias_mode' = '12'; 'csm_enabled' = '0' }
```

### Presets

| Preset | Focus | Notes |
|---|---|---|
| Competitive | Recommended · FPS | Disables shadows and heavy effects while keeping texture budget and enemy visibility |
| Balanced | Middle ground | Keeps sun shadows, disables spot shadows and particle effects |
| Lowest | Maximum FPS | Matches in-game Low plus file-only settings the menu cannot disable |
| Highest | Visual quality | TSAA, max texture budget, full shadows and lighting |

### Notes & disclaimer

- **Exit Apex Legends before applying**; otherwise the game may overwrite `videoconfig.txt` on exit.
- Only `videoconfig.txt` is edited — no game binaries, anti-cheat components or game registry keys are touched.
- A timestamped backup is created before every write; restore it from the **Paths & Backups** tab or rename the `.bak_*` file back to `videoconfig.txt`.
- To change graphics settings in-game after enabling read-only, remove the read-only flag first (via this tool or Windows file properties).
- Unofficial community tool; not affiliated with Respawn Entertainment or Electronic Arts.
