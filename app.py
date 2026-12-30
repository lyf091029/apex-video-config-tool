"""APEX 画质配置工具 - desktop UI backend.

Locates the active Apex Legends videoconfig.txt across drives (Windows Saved Games
known folder can be redirected), applies presets or fine-grained settings safely,
and manages timestamped backups.
"""
from __future__ import annotations

import ctypes
import datetime as dt
import json
import os
import re
import shutil
import string
import subprocess
import sys
from pathlib import Path
from typing import Any

try:
    import webview
except ImportError:  # Qt build does not need pywebview
    webview = None

SAVED_GAMES_GUID = "{4C5C32FF-BB9D-43B0-B5B4-2D72E54EAAA4}"
TAIL = Path("Respawn") / "Apex" / "local" / "videoconfig.txt"
LINE_RE = re.compile(r'^(\s*)"(setting\.[^"]+)"(\s+)"([^"]*)"(\s*)$')
CLOSE_RE = re.compile(r"^\s*\}\s*$")

PRESETS: dict[str, dict[str, str]] = {
    "competitive": {
        "setting.stream_memory": "3000000",
        "setting.dynamic_streaming_budget": "1",
        "setting.mat_picmip": "1",
        "setting.mat_forceaniso": "4",
        "setting.mat_mip_linear": "0",
        "setting.r_lod_switch_scale": "0.75",
        "setting.map_detail_level": "1",
        "setting.fadeDistScale": "1.000000",
        "setting.cl_particle_fallback_base": "3",
        "setting.cl_particle_fallback_multiplier": "2",
        "setting.particle_cpu_level": "0",
        "setting.cl_ragdoll_maxcount": "0",
        "setting.cl_ragdoll_self_collision": "0",
        "setting.cl_gib_allow": "0",
        "setting.r_decals": "0",
        "setting.r_createmodeldecals": "0",
        "setting.shadow_enable": "0",
        "setting.shadow_maxdynamic": "0",
        "setting.shadow_depth_dimen_min": "0",
        "setting.shadow_depth_upres_factor_max": "0",
        "setting.csm_enabled": "0",
        "setting.csm_coverage": "0",
        "setting.csm_cascade_res": "512",
        "setting.volumetric_lighting": "0",
        "setting.volumetric_fog": "0",
        "setting.ssao_quality": "0",
        "setting.mat_antialias_mode": "0",
    },
    "balanced": {
        "setting.stream_memory": "160000",
        "setting.dynamic_streaming_budget": "1",
        "setting.mat_picmip": "1",
        "setting.mat_forceaniso": "4",
        "setting.mat_mip_linear": "0",
        "setting.r_lod_switch_scale": "0.75",
        "setting.map_detail_level": "1",
        "setting.fadeDistScale": "1.000000",
        "setting.cl_particle_fallback_base": "3",
        "setting.cl_particle_fallback_multiplier": "2",
        "setting.particle_cpu_level": "0",
        "setting.cl_ragdoll_maxcount": "0",
        "setting.cl_ragdoll_self_collision": "1",
        "setting.cl_gib_allow": "0",
        "setting.r_decals": "0",
        "setting.r_createmodeldecals": "0",
        "setting.shadow_enable": "0",
        "setting.shadow_maxdynamic": "0",
        "setting.shadow_depth_dimen_min": "0",
        "setting.shadow_depth_upres_factor_max": "0",
        "setting.csm_enabled": "1",
        "setting.csm_coverage": "1",
        "setting.csm_cascade_res": "512",
        "setting.volumetric_lighting": "0",
        "setting.volumetric_fog": "0",
        "setting.ssao_quality": "0",
        "setting.mat_antialias_mode": "0",
    },
    "low": {
        "setting.stream_memory": "0",
        "setting.dynamic_streaming_budget": "1",
        "setting.mat_picmip": "2",
        "setting.mat_forceaniso": "1",
        "setting.mat_mip_linear": "0",
        "setting.r_lod_switch_scale": "0.6",
        "setting.map_detail_level": "1",
        "setting.fadeDistScale": "1.000000",
        "setting.cl_particle_fallback_base": "3",
        "setting.cl_particle_fallback_multiplier": "2",
        "setting.particle_cpu_level": "0",
        "setting.cl_ragdoll_maxcount": "0",
        "setting.cl_ragdoll_self_collision": "1",
        "setting.cl_gib_allow": "0",
        "setting.r_decals": "0",
        "setting.r_createmodeldecals": "0",
        "setting.shadow_enable": "0",
        "setting.shadow_maxdynamic": "0",
        "setting.shadow_depth_dimen_min": "0",
        "setting.shadow_depth_upres_factor_max": "0",
        "setting.csm_enabled": "1",
        "setting.csm_coverage": "1",
        "setting.csm_cascade_res": "512",
        "setting.volumetric_lighting": "0",
        "setting.volumetric_fog": "0",
        "setting.ssao_quality": "0",
        "setting.mat_antialias_mode": "0",
    },
    "high": {
        "setting.stream_memory": "3000000",
        "setting.dynamic_streaming_budget": "1",
        "setting.mat_picmip": "0",
        "setting.mat_forceaniso": "16",
        "setting.mat_mip_linear": "1",
        "setting.r_lod_switch_scale": "2",
        "setting.map_detail_level": "2",
        "setting.fadeDistScale": "1.000000",
        "setting.cl_particle_fallback_base": "0",
        "setting.cl_particle_fallback_multiplier": "1",
        "setting.particle_cpu_level": "2",
        "setting.cl_ragdoll_maxcount": "8",
        "setting.cl_ragdoll_self_collision": "1",
        "setting.cl_gib_allow": "1",
        "setting.r_decals": "256",
        "setting.r_createmodeldecals": "1",
        "setting.shadow_enable": "1",
        "setting.shadow_maxdynamic": "4",
        "setting.shadow_depth_dimen_min": "512",
        "setting.shadow_depth_upres_factor_max": "3",
        "setting.csm_enabled": "1",
        "setting.csm_coverage": "2",
        "setting.csm_cascade_res": "1024",
        "setting.volumetric_lighting": "1",
        "setting.volumetric_fog": "0",
        "setting.ssao_quality": "4",
        "setting.mat_antialias_mode": "12",
    },
}

# Friendly Chinese UI metadata for fine-grained editing
SETTING_DEFS: list[dict[str, Any]] = [
    {"group": "显示与画面", "key": "setting.defaultres", "label": "渲染宽度", "type": "number", "min": 640, "max": 7680, "hint": "与 defaultresheight 配合决定渲染分辨率"},
    {"group": "显示与画面", "key": "setting.defaultresheight", "label": "渲染高度", "type": "number", "min": 480, "max": 4320, "hint": "建议与显示器分辨率一致"},
    {"group": "显示与画面", "key": "setting.fullscreen", "label": "全屏模式", "type": "select", "options": [["0", "窗口"], ["1", "全屏"]], "hint": "1/1 全屏，0/1 无边框，0/0 窗口"},
    {"group": "显示与画面", "key": "setting.nowindowborder", "label": "无边框", "type": "select", "options": [["0", "有边框"], ["1", "无边框"]], "hint": "全屏时通常为 1"},
    {"group": "显示与画面", "key": "setting.mat_vsync_mode", "label": "垂直同步", "type": "select", "options": [["0", "关闭"], ["1", "双重缓冲"], ["2", "三重缓冲"], ["3", "自适应"], ["4", "半速自适应"]], "hint": "竞技玩家一般关闭"},
    {"group": "显示与画面", "key": "setting.dvs_enable", "label": "自适应分辨率", "type": "select", "options": [["0", "关闭"], ["1", "开启"]], "hint": "掉帧时自动降低渲染分辨率"},
    {"group": "显示与画面", "key": "setting.mat_backbuffer_count", "label": "后台缓冲数", "type": "number", "min": 0, "max": 3, "hint": "开启三重缓冲 V-Sync 时为 2，其余为 1"},
    {"group": "显示与画面", "key": "setting.gamma", "label": "亮度 (Gamma)", "type": "number", "min": 0.25, "max": 1.75, "step": 0.05, "hint": "数值越小越亮"},
    {"group": "纹理", "key": "setting.stream_memory", "label": "纹理流送预算", "type": "number", "min": 0, "max": 3000000, "step": 100000, "hint": "0 最小，3000000 最大；竞技可给高预算保证贴图清晰"},
    {"group": "纹理", "key": "setting.dynamic_streaming_budget", "label": "自动纹理预算", "type": "select", "options": [["0", "关闭"], ["1", "开启"]], "hint": "仅配置文件可调"},
    {"group": "纹理", "key": "setting.mat_picmip", "label": "纹理降采样 (Picmip)", "type": "select", "options": [["0", "0 (最清晰)"], ["1", "1 (推荐竞技)"], ["2", "2 (低)"], ["3", "3 (仅文件)"], ["4", "4 (最模糊)"]], "hint": "数值越高越模糊；3/4 仅配置文件可用"},
    {"group": "纹理", "key": "setting.mat_forceaniso", "label": "各向异性过滤", "type": "select", "options": [["1", "1x"], ["2", "2x"], ["4", "4x"], ["8", "8x"], ["16", "16x"]], "hint": "影响远处地面与墙面清晰度"},
    {"group": "纹理", "key": "setting.mat_mip_linear", "label": "三线性过滤", "type": "select", "options": [["0", "关闭"], ["1", "开启"]], "hint": "平滑纹理过渡"},
    {"group": "模型与特效", "key": "setting.r_lod_switch_scale", "label": "模型细节距离", "type": "number", "min": 0.0, "max": 2.0, "step": 0.05, "hint": "影响敌人与道具模型切换距离；低于 0.6 仅配置文件可调"},
    {"group": "模型与特效", "key": "setting.map_detail_level", "label": "地图细节", "type": "select", "options": [["0", "0"], ["1", "1 (低)"], ["2", "2 (高)"]], "hint": "场景装饰密度"},
    {"group": "模型与特效", "key": "setting.fadeDistScale", "label": "小物件淡出距离", "type": "number", "min": 0.5, "max": 1.5, "step": 0.05, "hint": "仅配置文件可调"},
    {"group": "模型与特效", "key": "setting.cl_particle_fallback_base", "label": "粒子效果等级", "type": "select", "options": [["0", "0 (高)"], ["3", "3 (低)"]], "hint": "0 高，3 低"},
    {"group": "模型与特效", "key": "setting.cl_particle_fallback_multiplier", "label": "粒子倍率", "type": "select", "options": [["1", "1 (高)"], ["2", "2 (低)"]], "hint": "1 高，2 低"},
    {"group": "模型与特效", "key": "setting.particle_cpu_level", "label": "CPU 粒子等级", "type": "number", "min": 0, "max": 2, "hint": "0 低，2 高"},
    {"group": "模型与特效", "key": "setting.cl_ragdoll_maxcount", "label": "布娃娃最大数量", "type": "number", "min": 0, "max": 8, "hint": "0 可提升帧数"},
    {"group": "模型与特效", "key": "setting.cl_ragdoll_self_collision", "label": "布娃娃碰撞", "type": "select", "options": [["0", "关闭"], ["1", "开启"]], "hint": "仅配置文件可调"},
    {"group": "模型与特效", "key": "setting.cl_gib_allow", "label": "碎块物理", "type": "select", "options": [["0", "关闭"], ["1", "开启"]], "hint": "击杀特效碎片"},
    {"group": "模型与特效", "key": "setting.r_decals", "label": "弹痕贴花数量", "type": "number", "min": 0, "max": 256, "step": 16, "hint": "0 关闭，256 高"},
    {"group": "模型与特效", "key": "setting.r_createmodeldecals", "label": "模型贴花", "type": "select", "options": [["0", "关闭"], ["1", "开启"]], "hint": "命中模型留下的痕迹"},
    {"group": "阴影与光照", "key": "setting.shadow_enable", "label": "点光源阴影", "type": "select", "options": [["0", "关闭"], ["1", "开启"]], "hint": "关闭可显著提升帧数"},
    {"group": "阴影与光照", "key": "setting.shadow_maxdynamic", "label": "动态阴影数", "type": "number", "min": 0, "max": 4, "hint": "0 关闭"},
    {"group": "阴影与光照", "key": "setting.shadow_depth_dimen_min", "label": "点光源阴影精度", "type": "number", "min": 0, "max": 1024, "step": 128, "hint": "0 最低"},
    {"group": "阴影与光照", "key": "setting.shadow_depth_upres_factor_max", "label": "阴影升采样", "type": "number", "min": 0, "max": 3, "hint": "0 关闭"},
    {"group": "阴影与光照", "key": "setting.csm_enabled", "label": "太阳阴影", "type": "select", "options": [["0", "关闭"], ["1", "开启"]], "hint": "游戏菜单最低档仍为 1，关闭只能改文件"},
    {"group": "阴影与光照", "key": "setting.csm_coverage", "label": "太阳阴影距离", "type": "select", "options": [["0", "0 (关闭)"], ["1", "1 (低)"], ["2", "2 (高)"]], "hint": "覆盖范围"},
    {"group": "阴影与光照", "key": "setting.csm_cascade_res", "label": "太阳阴影精度", "type": "select", "options": [["0", "0"], ["512", "512"], ["1024", "1024"], ["2048", "2048"]], "hint": "级联阴影贴图分辨率"},
    {"group": "阴影与光照", "key": "setting.volumetric_lighting", "label": "体积光", "type": "select", "options": [["0", "关闭"], ["1", "开启"]], "hint": "光束效果"},
    {"group": "阴影与光照", "key": "setting.volumetric_fog", "label": "体积雾", "type": "select", "options": [["0", "关闭"], ["1", "开启"]], "hint": "仅配置文件可调"},
    {"group": "阴影与光照", "key": "setting.ssao_quality", "label": "环境光遮蔽", "type": "select", "options": [["0", "关闭"], ["1", "1"], ["2", "2"], ["3", "3"], ["4", "4 (高)"]], "hint": "0 关闭"},
    {"group": "阴影与光照", "key": "setting.mat_antialias_mode", "label": "抗锯齿", "type": "select", "options": [["0", "关闭"], ["12", "TSAA"]], "hint": "0 关闭，12 TSAA"},
]

PRESET_META = [
    {"id": "competitive", "name": "竞技优先", "tag": "推荐 · 高帧率", "desc": "保留敌人与贴图清晰度，关闭阴影与特效，兼顾帧数与识别度。", "accent": "primary"},
    {"id": "balanced", "name": "均衡画质", "tag": "折中方案", "desc": "关闭绝大多数耗费性能的特效，保留太阳阴影与适度纹理质量。", "accent": "secondary"},
    {"id": "low", "name": "最低画质", "tag": "极限帧数", "desc": "对应游戏内最低档，并关闭仅配置文件可关的项，最大限度提帧。", "accent": "tertiary"},
    {"id": "high", "name": "最高画质", "tag": "画面优先", "desc": "对应游戏内最高档：TSAA、高纹理预算、全阴影与高光效。", "accent": "primary"},
]


def _is_readonly(path: Path) -> bool:
    try:
        return bool(os.stat(path).st_file_attributes & 0x00000001)
    except Exception:
        return False


def _set_readonly(path: Path, readonly: bool) -> None:
    import stat
    mode = os.stat(path).st_mode
    if readonly:
        os.chmod(path, mode & ~stat.S_IWRITE)
    else:
        os.chmod(path, mode | stat.S_IWRITE)


def mtime(path: Path) -> float:
    try:
        return path.stat().st_mtime
    except Exception:
        return 0.0


def saved_games_folders() -> list[dict[str, str]]:
    """Resolve Windows FOLDERID_SavedGames from registry + profile fallback."""
    result: dict[str, str] = {}
    try:
        import winreg
        key_paths = [
            (winreg.HKEY_CURRENT_USER, r"Software\Microsoft\Windows\CurrentVersion\Explorer\User Shell Folders"),
            (winreg.HKEY_CURRENT_USER, r"Software\Microsoft\Windows\CurrentVersion\Explorer\Shell Folders"),
        ]
        for hive, sub in key_paths:
            try:
                with winreg.OpenKey(hive, sub) as k:
                    for name in (SAVED_GAMES_GUID, "Saved Games"):
                        try:
                            val, _ = winreg.QueryValueEx(k, name)
                            if val:
                                expanded = os.path.expandvars(str(val))
                                if expanded and expanded not in result:
                                    result[expanded] = sub.split("\\")[-1] + " (注册表)"
                        except FileNotFoundError:
                            pass
            except FileNotFoundError:
                pass
    except ImportError:
        pass
    fallback = str(Path(os.environ.get("USERPROFILE", "")) / "Saved Games")
    if fallback and os.path.isdir(fallback) and fallback not in result:
        result[fallback] = "默认用户目录"
    return [{"path": p, "source": s} for p, s in result.items()]


def discover_configs() -> list[dict[str, Any]]:
    roots: list[str] = [x["path"] for x in saved_games_folders()]
    for letter in string.ascii_uppercase:
        drive = f"{letter}:\\"
        if not os.path.isdir(drive):
            continue
        for name in ("SavedGames", "Saved Games", "Games", "SteamLibrary"):
            roots.append(os.path.join(drive, name))

    found: dict[str, None] = {}
    for root in dict.fromkeys(roots):
        if not os.path.isdir(root):
            continue
        for base in (Path(root), *[p for p in Path(root).iterdir() if p.is_dir()]):
            cfg = base / TAIL
            if cfg.is_file():
                found[str(cfg.resolve())] = None

    items = []
    for p in found:
        cfg = Path(p)
        local = cfg.parent
        settings = local / "settings.cfg"
        pso = local / "psoCache.pso"
        stamps = [mtime(f) for f in (settings, pso) if f.is_file()]
        activity = max(stamps) if stamps else mtime(cfg)
        items.append({
            "path": p,
            "drive": cfg.drive.rstrip("\\"),
            "videoConfigTime": dt.datetime.fromtimestamp(mtime(cfg)).strftime("%Y-%m-%d %H:%M:%S"),
            "settingsCfgTime": dt.datetime.fromtimestamp(mtime(settings)).strftime("%Y-%m-%d %H:%M:%S") if settings.is_file() else "无",
            "activity": activity,
            "readOnly": _is_readonly(cfg),
        })
    items.sort(key=lambda x: x["activity"], reverse=True)
    for idx, item in enumerate(items):
        item["isActive"] = idx == 0
    return items


def parse_config(path: Path) -> tuple[list[str], dict[str, str]]:
    text = path.read_text(encoding="utf-8-sig")
    lines = text.splitlines()
    values: dict[str, str] = {}
    for line in lines:
        m = LINE_RE.match(line)
        if m and m.group(2) not in values:
            values[m.group(2)] = m.group(4)
    return lines, values


def apex_running() -> bool:
    try:
        out = subprocess.check_output(
            ["tasklist", "/FI", "IMAGENAME eq r5apex.exe", "/NH"],
            text=True, errors="ignore", timeout=5,
        )
        return "r5apex.exe" in out.lower()
    except Exception:
        return False


def list_backups(path: Path) -> list[dict[str, Any]]:
    folder = path.parent
    pattern = path.name + ".bak_*"
    items = []
    for f in folder.glob(pattern):
        if f.is_file():
            items.append({
                "path": str(f),
                "name": f.name,
                "time": dt.datetime.fromtimestamp(mtime(f)).strftime("%Y-%m-%d %H:%M:%S"),
                "size": f.stat().st_size,
            })
    # Also include legacy _backup_* folders
    apex_dir = folder.parent
    for bdir in apex_dir.glob("_backup_*"):
        if bdir.is_dir():
            for f in bdir.iterdir():
                if f.is_file() and "videoconfig" in f.name.lower():
                    items.append({
                        "path": str(f),
                        "name": bdir.name + "/" + f.name,
                        "time": dt.datetime.fromtimestamp(mtime(f)).strftime("%Y-%m-%d %H:%M:%S"),
                        "size": f.stat().st_size,
                    })
    items.sort(key=lambda x: x["time"], reverse=True)
    return items


def apply_values(path: Path, values: dict[str, str], make_backup: bool = True, set_readonly: bool | None = None) -> dict[str, Any]:
    lines, current = parse_config(path)
    output: list[str] = []
    changes: list[dict[str, str]] = []
    seen: set[str] = set()
    close_index = -1

    for line in lines:
        if close_index < 0 and CLOSE_RE.match(line):
            close_index = len(output)
        m = LINE_RE.match(line)
        if m:
            key, old = m.group(2), m.group(4)
            if key in values and key not in seen:
                seen.add(key)
                new = str(values[key])
                if old != new:
                    output.append(m.group(1) + '"' + key + '"' + m.group(3) + '"' + new + '"' + m.group(5))
                    changes.append({"key": key, "old": old, "new": new})
                    continue
                output.append(line)
                continue
        output.append(line)

    missing = sorted(k for k in values if k not in seen)
    if missing:
        if close_index < 0:
            raise ValueError("配置文件格式异常：找不到结束花括号")
        insert = [f'        "{k}" "{values[k]}"' for k in missing]
        output[close_index:close_index] = insert
        for k in missing:
            changes.append({"key": k, "old": "(缺失)", "new": str(values[k])})

    backup = None
    if make_backup:
        stamp = dt.datetime.now().strftime("%Y%m%d_%H%M%S")
        bpath = Path(str(path) + f".bak_{stamp}")
        shutil.copy2(path, bpath)
        backup = str(bpath)

    was_ro = _is_readonly(path)
    if was_ro:
        _set_readonly(path, False)
    try:
        path.write_text("\r\n".join(output) + "\r\n", encoding="utf-8")
    finally:
        if set_readonly is True or (set_readonly is None and was_ro):
            _set_readonly(path, True)

    return {"path": str(path), "changes": changes, "backup": backup, "readOnly": _is_readonly(path)}


class Api:
    def __init__(self) -> None:
        self.selected: str | None = None

    def report(self, message: str) -> dict[str, Any]:
        """Optional diagnostic hook enabled by APEX_UI_DEBUG=1."""
        if os.environ.get("APEX_UI_DEBUG") == "1":
            with open(os.path.join(os.environ.get("TEMP", "."), "apex_ui_debug.log"), "a", encoding="utf-8") as f:
                f.write(str(message) + "\n")
        return {"ok": True}

    def _target(self, path: str | None = None) -> Path:
        configs = discover_configs()
        chosen = path or self.selected or (configs[0]["path"] if configs else None)
        if not chosen:
            raise RuntimeError("未找到 videoconfig.txt，请先启动一次 Apex Legends 以生成配置文件")
        p = Path(chosen)
        if not p.is_file():
            raise RuntimeError(f"配置文件不存在：{chosen}")
        return p

    def get_state(self) -> dict[str, Any]:
        try:
            configs = discover_configs()
            if configs:
                target = self._target(configs[0]["path"])
                lines, values = parse_config(target)
                backups = list_backups(target)
            else:
                target, lines, values, backups = None, [], {}, []
            return {
                "ok": True,
                "savedGamesFolders": saved_games_folders(),
                "configs": configs,
                "activePath": str(target) if target else None,
                "values": values,
                "lineCount": len(lines),
                "backups": backups,
                "apexRunning": apex_running(),
                "presets": PRESETS,
                "presetMeta": PRESET_META,
                "settingDefs": SETTING_DEFS,
                "username": os.environ.get("USERNAME", ""),
            }
        except Exception as e:
            return {"ok": False, "error": str(e)}

    def preview(self, payload: dict[str, Any]) -> dict[str, Any]:
        try:
            p = self._target(payload.get("path"))
            _, current = parse_config(p)
            desired = dict(PRESETS.get(payload.get("preset"), {}))
            desired.update({k if k.startswith("setting.") else "setting." + k: str(v) for k, v in (payload.get("values") or {}).items()})
            if payload.get("width"):
                desired["setting.defaultres"] = str(payload["width"])
                desired["setting.last_display_width"] = str(payload["width"])
            if payload.get("height"):
                desired["setting.defaultresheight"] = str(payload["height"])
                desired["setting.last_display_height"] = str(payload["height"])
            changes = [
                {"key": k, "old": current.get(k, "(缺失)"), "new": str(v)}
                for k, v in sorted(desired.items()) if current.get(k) != str(v)
            ]
            return {"ok": True, "changes": changes, "path": str(p), "targetCount": len(payload.get("allPaths") or []) if payload.get("applyAll") else 1}
        except Exception as e:
            return {"ok": False, "error": str(e)}

    def apply(self, payload: dict[str, Any]) -> dict[str, Any]:
        try:
            if apex_running() and not payload.get("force"):
                return {"ok": False, "error": "Apex Legends 正在运行，请先退出游戏再应用设置（避免退出时覆盖）"}
            targets = [Path(p) for p in (payload.get("allPaths") or [])] if payload.get("applyAll") else [self._target(payload.get("path"))]
            if not targets:
                return {"ok": False, "error": "没有可写入的目标文件"}
            desired = dict(PRESETS.get(payload.get("preset"), {}))
            desired.update({k if k.startswith("setting.") else "setting." + k: str(v) for k, v in (payload.get("values") or {}).items()})
            if payload.get("width"):
                desired["setting.defaultres"] = str(payload["width"])
                desired["setting.last_display_width"] = str(payload["width"])
            if payload.get("height"):
                desired["setting.defaultresheight"] = str(payload["height"])
                desired["setting.last_display_height"] = str(payload["height"])
            results = [apply_values(t, desired, make_backup=not payload.get("noBackup"), set_readonly=payload.get("readOnly")) for t in targets]
            return {"ok": True, "results": results, "totalChanges": sum(len(r["changes"]) for r in results)}
        except Exception as e:
            return {"ok": False, "error": str(e)}

    def set_read_only_state(self, payload: dict[str, Any]) -> dict[str, Any]:
        """Apply read-only attribute to one or more config files after user confirmation."""
        try:
            paths = payload.get("paths") or []
            if not paths:
                paths = [str(self._target(payload.get("path")))]
            readonly = bool(payload.get("readOnly"))
            changed = []
            for p in paths:
                f = Path(p)
                if f.is_file():
                    _set_readonly(f, readonly)
                    changed.append(str(f))
            return {"ok": True, "paths": changed, "readOnly": readonly}
        except Exception as e:
            return {"ok": False, "error": str(e)}

    def select_target(self, path: str) -> dict[str, Any]:
        self.selected = path
        return {"ok": True}

    def create_backup(self, path: str | None = None) -> dict[str, Any]:
        try:
            p = self._target(path)
            stamp = dt.datetime.now().strftime("%Y%m%d_%H%M%S")
            b = Path(str(p) + f".bak_{stamp}")
            shutil.copy2(p, b)
            return {"ok": True, "backup": str(b)}
        except Exception as e:
            return {"ok": False, "error": str(e)}

    def restore_backup(self, payload: dict[str, Any]) -> dict[str, Any]:
        try:
            b = Path(payload["backup"])
            target = self._target(payload.get("target"))
            if not b.is_file():
                return {"ok": False, "error": "备份文件不存在"}
            # Validate format before replacing
            _, vals = parse_config(b)
            if not vals:
                return {"ok": False, "error": "备份文件格式无效，未执行恢复"}
            was_ro = _is_readonly(target)
            if was_ro:
                _set_readonly(target, False)
            shutil.copy2(b, target)
            if was_ro:
                _set_readonly(target, True)
            return {"ok": True, "path": str(target), "restoredFrom": str(b)}
        except Exception as e:
            return {"ok": False, "error": str(e)}

    def open_folder(self, path: str) -> dict[str, Any]:
        try:
            p = Path(path)
            folder = p.parent if p.is_file() else p
            os.startfile(str(folder))  # type: ignore[attr-defined]
            return {"ok": True}
        except Exception as e:
            return {"ok": False, "error": str(e)}


def resource_path(relative: str) -> Path:
    if getattr(sys, "frozen", False) and hasattr(sys, "_MEIPASS"):
        return Path(sys._MEIPASS) / relative  # type: ignore[attr-defined]
    return Path(__file__).parent / relative


def main() -> None:
    if webview is None:
        raise RuntimeError("pywebview is required for the webview entrypoint; run qt_app.py for the Qt UI")
    html = resource_path("ui/index.html")
    webview.create_window(
        "APEX 画质配置工具",
        url=html.as_uri(),
        js_api=Api(),
        width=1080,
        height=720,
        min_size=(900, 620),
        background_color="#F7F2FA",
        text_select=False,
    )
    webview.start()


if __name__ == "__main__":
    main()
