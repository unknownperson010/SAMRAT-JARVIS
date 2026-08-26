"""
Universal Application Launcher for Windows & Cross-Platform
Finds and launches ANY requested application, software, game, file, directory, or website.
"""

import os
import sys
import shutil
import subprocess
import webbrowser
from pathlib import Path
import re

# Comprehensive aliases for quick, reliable resolution
APP_ALIASES = {
    # System Utilities
    "calc": "calc.exe",
    "calculator": "calc.exe",
    "cal": "calc.exe",
    "kalkulator": "calc.exe",
    "notepad": "notepad.exe",
    "note": "notepad.exe",
    "notes": "notepad.exe",
    "text editor": "notepad.exe",
    "settings": "ms-settings:",
    "windows settings": "ms-settings:",
    "system settings": "ms-settings:",
    "control panel": "control.exe",
    "control": "control.exe",
    "task manager": "taskmgr.exe",
    "taskmgr": "taskmgr.exe",
    "task monitor": "taskmgr.exe",
    "file explorer": "explorer.exe",
    "explorer": "explorer.exe",
    "files": "explorer.exe",
    "my computer": "explorer.exe",
    "this pc": "explorer.exe",
    "cmd": "cmd.exe",
    "command prompt": "cmd.exe",
    "terminal": "wt.exe",
    "windows terminal": "wt.exe",
    "powershell": "powershell.exe",
    "power shell": "powershell.exe",
    "paint": "mspaint.exe",
    "mspaint": "mspaint.exe",
    "paint 3d": "ms-paint:",
    "snipping tool": "snippingtool.exe",
    "snip": "snippingtool.exe",
    "snip and sketch": "ms-ScreenSketch:",
    "screen sketch": "ms-ScreenSketch:",
    "camera": "microsoft.windows.camera:",
    "webcam": "microsoft.windows.camera:",
    "photos": "ms-photos:",
    "photo viewer": "ms-photos:",
    "clock": "ms-clock:",
    "alarm": "ms-clock:",
    "alarms": "ms-clock:",
    "timer": "ms-clock:",
    "stopwatch": "ms-clock:",
    "maps": "bingmaps:",
    "weather": "bingweather:",
    "store": "ms-windows-store:",
    "microsoft store": "ms-windows-store:",
    "windows store": "ms-windows-store:",
    "device manager": "devmgmt.msc",
    "disk management": "diskmgmt.msc",
    "registry editor": "regedit.exe",
    "regedit": "regedit.exe",
    "services": "services.msc",
    "resource monitor": "resmon.exe",
    "event viewer": "eventvwr.msc",

    # Web Browsers
    "chrome": "chrome.exe",
    "google chrome": "chrome.exe",
    "google-chrome": "chrome.exe",
    "edge": "msedge.exe",
    "microsoft edge": "msedge.exe",
    "msedge": "msedge.exe",
    "brave": "brave.exe",
    "brave browser": "brave.exe",
    "firefox": "firefox.exe",
    "mozilla firefox": "firefox.exe",
    "opera": "opera.exe",
    "opera gx": "opera.exe",
    "vivaldi": "vivaldi.exe",
    "arc": "arc.exe",
    "tor": "firefox.exe",

    # Development Tools & Code Editors
    "code": "code.cmd",
    "vscode": "code.cmd",
    "vs code": "code.cmd",
    "visual studio code": "code.cmd",
    "visual studio": "devenv.exe",
    "devenv": "devenv.exe",
    "notepad++": "notepad++.exe",
    "notepad plus plus": "notepad++.exe",
    "sublime": "subl.exe",
    "sublime text": "subl.exe",
    "cursor": "cursor.exe",
    "pycharm": "pycharm64.exe",
    "intellij": "idea64.exe",
    "clion": "clion64.exe",
    "webstorm": "webstorm64.exe",
    "android studio": "studio64.exe",
    "git bash": "git-bash.exe",
    "antigravity": "Antigravity.exe",

    # Communication & Social
    "whatsapp": "whatsapp:",
    "whatsapp desktop": "whatsapp:",
    "telegram": "telegram.exe",
    "telegram desktop": "telegram.exe",
    "discord": "discord.exe",
    "slack": "slack.exe",
    "teams": "msteams:",
    "microsoft teams": "msteams:",
    "skype": "skype.exe",
    "zoom": "zoom.exe",
    "signal": "signal.exe",

    # Media, Music & Video
    "spotify": "spotify:",
    "spotify music": "spotify:",
    "vlc": "vlc.exe",
    "vlc media player": "vlc.exe",
    "media player": "mswindowsmusic:",
    "windows media player": "wmplayer.exe",
    "itunes": "itunes.exe",
    "obs": "obs64.exe",
    "obs studio": "obs64.exe",
    "audacity": "audacity.exe",
    "davinci resolve": "Resolve.exe",
    "premiere": "Adobe Premiere Pro.exe",
    "after effects": "AfterFX.exe",
    "photoshop": "Photoshop.exe",
    "illustrator": "Illustrator.exe",
    "blender": "blender.exe",

    # Gaming & Launchers
    "steam": "steam:",
    "epic games": "com.epicgames.launcher:",
    "epic": "com.epicgames.launcher:",
    "epic launcher": "com.epicgames.launcher:",
    "riot client": "RiotClientServices.exe",
    "valorant": "valorant.exe",
    "tlauncher": "TLauncher.exe",
    "minecraft": "Minecraft.exe",
    "roblox": "roblox-player:",
    "battle.net": "Battle.net.exe",
    "ea": "EALauncher.exe",

    # Office & Productivity
    "word": "winword.exe",
    "ms word": "winword.exe",
    "microsoft word": "winword.exe",
    "excel": "excel.exe",
    "ms excel": "excel.exe",
    "microsoft excel": "excel.exe",
    "powerpoint": "powerpnt.exe",
    "ppt": "powerpnt.exe",
    "power point": "powerpnt.exe",
    "ms powerpoint": "powerpnt.exe",
    "outlook": "outlook.exe",
    "onenote": "onenote:",
    "notion": "notion.exe",
    "obsidian": "obsidian.exe",
    "acrobat": "AcroRd32.exe",
    "adobe reader": "AcroRd32.exe",
    "acrobat reader": "Acrobat.exe",

    # Popular Websites
    "youtube": "https://www.youtube.com",
    "google": "https://www.google.com",
    "github": "https://www.github.com",
    "chatgpt": "https://chatgpt.com",
    "gmail": "https://mail.google.com",
    "linkedin": "https://www.linkedin.com",
    "netflix": "https://www.netflix.com",
    "instagram": "https://www.instagram.com",
    "twitter": "https://x.com",
    "x": "https://x.com",
    "reddit": "https://www.reddit.com",
    "facebook": "https://www.facebook.com",
    "amazon": "https://www.amazon.com",
    "wiki": "https://www.wikipedia.org",
    "wikipedia": "https://www.wikipedia.org",
}

_START_APPS_CACHE = None

def _get_start_apps():
    """Queries and caches Windows Start Menu Apps via PowerShell Get-StartApps."""
    global _START_APPS_CACHE
    if _START_APPS_CACHE is not None:
        return _START_APPS_CACHE
    
    _START_APPS_CACHE = []
    if os.name != 'nt':
        return _START_APPS_CACHE
        
    try:
        cmd = 'powershell.exe -NoProfile -ExecutionPolicy Bypass -Command "Get-StartApps | Select-Object Name, AppID | ConvertTo-Json -Compress"'
        proc = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=5)
        if proc.returncode == 0 and proc.stdout.strip():
            import json
            data = json.loads(proc.stdout)
            if isinstance(data, list):
                _START_APPS_CACHE = data
            elif isinstance(data, dict):
                _START_APPS_CACHE = [data]
    except Exception as e:
        print(f"[APP_LAUNCHER] Error querying Get-StartApps: {e}")
        
    return _START_APPS_CACHE


def _search_registry_app_paths(name):
    """Searches Windows Registry App Paths for registered application executables."""
    if os.name != 'nt':
        return None
    try:
        import winreg
        for root_key in (winreg.HKEY_CURRENT_USER, winreg.HKEY_LOCAL_MACHINE):
            try:
                with winreg.OpenKey(root_key, r'Software\Microsoft\Windows\CurrentVersion\App Paths') as key:
                    num_subkeys, _, _ = winreg.QueryInfoKey(key)
                    # 1. Exact match with .exe
                    try:
                        with winreg.OpenKey(key, f"{name}.exe") as app_key:
                            val, _ = winreg.QueryValueEx(app_key, '')
                            if val and os.path.exists(val):
                                return val
                    except Exception:
                        pass
                    
                    # 2. Substring match across registered applications
                    for i in range(num_subkeys):
                        try:
                            subkey_name = winreg.EnumKey(key, i)
                            if name.lower() in subkey_name.lower():
                                with winreg.OpenKey(key, subkey_name) as app_key:
                                    val, _ = winreg.QueryValueEx(app_key, '')
                                    if val and os.path.exists(val):
                                        return val
                        except Exception:
                            continue
            except Exception:
                continue
    except Exception:
        pass
    return None


def _search_shortcuts(name):
    """Searches Start Menu and Desktop shortcuts (.lnk files)."""
    if os.name != 'nt':
        return None
        
    search_dirs = [
        Path(os.environ.get('APPDATA', '')) / r'Microsoft\Windows\Start Menu\Programs',
        Path(os.environ.get('PROGRAMDATA', r'C:\ProgramData')) / r'Microsoft\Windows\Start Menu\Programs',
        Path(os.environ.get('USERPROFILE', '')) / 'Desktop',
        Path(os.environ.get('PUBLIC', r'C:\Users\Public')) / 'Desktop',
        Path(os.environ.get('LOCALAPPDATA', '')) / 'Programs',
    ]
    
    clean_query = name.lower().replace(" ", "")
    best_match = None
    
    for sdir in search_dirs:
        if not sdir.exists():
            continue
        try:
            for item in sdir.rglob('*.lnk'):
                stem = item.stem.lower()
                clean_stem = stem.replace(" ", "")
                # Exact stem match
                if stem == name.lower():
                    return str(item)
                # Word match or contains match
                if clean_query in clean_stem or clean_stem in clean_query:
                    best_match = str(item)
        except Exception:
            continue
            
    return best_match


def launch_application(app_name: str) -> tuple[bool, str]:
    """
    Resolves and launches the requested application, website, or file.
    Returns (success: bool, message: str).
    """
    if not app_name or not str(app_name).strip():
        return False, "No application name specified."
        
    raw_name = str(app_name).strip().strip('"\'')
    clean_name = raw_name.lower()
    
    print(f"[APP_LAUNCHER] Attempting to launch: '{raw_name}' (normalized: '{clean_name}')")

    # 1. URL / Website Detection
    if clean_name.startswith(('http://', 'https://', 'www.')) or re.search(r'\.(com|org|net|io|in|ai|co|app|gov|edu|dev)($|/)', clean_name):
        url = raw_name if raw_name.startswith(('http://', 'https://')) else f"https://{raw_name}"
        try:
            webbrowser.open(url)
            return True, f"Successfully opened {raw_name}"
        except Exception as e:
            return False, f"Failed to open website {raw_name}: {e}"

    # 2. Known Alias Mapping
    target = APP_ALIASES.get(clean_name)
    if not target:
        # Check partial alias matches
        for alias, mapped in APP_ALIASES.items():
            if alias in clean_name or clean_name in alias:
                target = mapped
                break

    # 3. Direct Protocol / URI Launch (e.g. ms-settings:, calculator:, spotify:, https://)
    if target and (target.startswith(('http://', 'https://')) or (':' in target and not Path(target).is_absolute())):
        if target.startswith(('http://', 'https://')):
            try:
                webbrowser.open(target)
                return True, f"Successfully opened {raw_name}"
            except Exception as e:
                return False, f"Failed to open website {raw_name}: {e}"
        if os.name == 'nt':
            try:
                os.startfile(target)
                return True, f"Successfully opened {raw_name}"
            except Exception:
                pass

    # 4. Direct Existing Path on Disk
    if os.path.exists(raw_name):
        try:
            if os.name == 'nt':
                os.startfile(raw_name)
            else:
                subprocess.Popen(["xdg-open" if sys.platform != "darwin" else "open", raw_name])
            return True, f"Successfully opened {raw_name}"
        except Exception as e:
            return False, f"Failed to open path {raw_name}: {e}"

    # 5. Target from Alias (Check PATH & System)
    if target:
        path = shutil.which(target)
        if path:
            try:
                if os.name == 'nt':
                    os.startfile(path)
                else:
                    subprocess.Popen([path])
                return True, f"Successfully opened {raw_name}"
            except Exception as e:
                print(f"[APP_LAUNCHER] Failed direct launch of {path}: {e}")

    # 6. Check System PATH
    for ext in ("", ".exe", ".cmd", ".bat"):
        candidate = shutil.which(f"{clean_name}{ext}") or shutil.which(f"{raw_name}{ext}")
        if candidate:
            try:
                if os.name == 'nt':
                    os.startfile(candidate)
                else:
                    subprocess.Popen([candidate])
                return True, f"Successfully opened {raw_name}"
            except Exception as e:
                print(f"[APP_LAUNCHER] Failed PATH launch of {candidate}: {e}")

    # 7. Search Windows Registry App Paths
    reg_path = _search_registry_app_paths(clean_name) or (target and _search_registry_app_paths(Path(target).stem))
    if reg_path:
        try:
            os.startfile(reg_path)
            return True, f"Successfully opened {raw_name}"
        except Exception as e:
            print(f"[APP_LAUNCHER] Failed registry path launch of {reg_path}: {e}")

    # 8. Search Start Menu & Desktop Shortcuts (.lnk)
    shortcut = _search_shortcuts(raw_name) or _search_shortcuts(clean_name) or (target and _search_shortcuts(Path(target).stem))
    if shortcut:
        try:
            os.startfile(shortcut)
            return True, f"Successfully opened {raw_name}"
        except Exception as e:
            print(f"[APP_LAUNCHER] Failed shortcut launch of {shortcut}: {e}")

    # 9. Search Windows UWP / StartApps
    start_apps = _get_start_apps()
    for app in start_apps:
        app_title = app.get("Name", "").lower()
        app_id = app.get("AppID", "")
        if clean_name in app_title or app_title in clean_name:
            try:
                if app_id.startswith(('http://', 'https://')):
                    webbrowser.open(app_id)
                    return True, f"Successfully opened {raw_name}"
                if os.path.exists(app_id):
                    os.startfile(app_id)
                    return True, f"Successfully opened {raw_name}"
                # Launch via shell:AppsFolder
                os.startfile(f"shell:AppsFolder\\{app_id}")
                return True, f"Successfully opened {raw_name}"
            except Exception as e:
                print(f"[APP_LAUNCHER] Failed UWP launch of {app_id}: {e}")

    # 10. Fallback: Shell start command
    if os.name == 'nt':
        try:
            subprocess.Popen(f'start "" "{raw_name}"', shell=True)
            return True, f"Successfully launched {raw_name}"
        except Exception as e:
            return False, f"Could not find or open application '{raw_name}': {e}"
    else:
        try:
            subprocess.Popen(["xdg-open" if sys.platform != "darwin" else "open", raw_name])
            return True, f"Successfully launched {raw_name}"
        except Exception as e:
            return False, f"Could not find or open application '{raw_name}': {e}"
