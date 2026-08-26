"""
SAMRAT JARVIS - PC Controller Module
Comprehensive Windows PC management: volume, brightness, power, windows, processes, battery, and diagnostics.
"""

import os
import sys
import subprocess
import shutil
import ctypes
from typing import Dict, List, Any, Optional
import psutil

class PCController:
    def __init__(self):
        self.is_windows = sys.platform == 'win32'

    # --- 1. System Power & Session Management ---
    def lock_pc(self) -> Dict[str, Any]:
        """Locks the Windows workstation immediately."""
        if self.is_windows:
            try:
                ctypes.windll.user32.LockWorkStation()
                return {"success": True, "message": "Workstation locked successfully, Sir."}
            except Exception as e:
                return {"success": False, "message": f"Failed to lock workstation: {e}"}
        return {"success": False, "message": "Lock is only supported on Windows."}

    def sleep_pc(self) -> Dict[str, Any]:
        """Puts the computer into sleep / suspend mode."""
        if self.is_windows:
            try:
                subprocess.run("rundll32.exe powrprof.dll,SetSuspendState 0,1,0", shell=True)
                return {"success": True, "message": "System entering sleep mode, Sir."}
            except Exception as e:
                return {"success": False, "message": f"Failed to enter sleep mode: {e}"}
        return {"success": False, "message": "Sleep is only supported on Windows."}

    def hibernate_pc(self) -> Dict[str, Any]:
        """Puts the computer into hibernation."""
        if self.is_windows:
            try:
                subprocess.run("shutdown /h", shell=True)
                return {"success": True, "message": "System entering hibernation, Sir."}
            except Exception as e:
                return {"success": False, "message": f"Failed to hibernate: {e}"}
        return {"success": False, "message": "Hibernation is only supported on Windows."}

    def shutdown_pc(self, delay_seconds: int = 0) -> Dict[str, Any]:
        """Shuts down the PC, optionally with a timer delay in seconds."""
        if self.is_windows:
            try:
                subprocess.run(f"shutdown /s /t {max(0, int(delay_seconds))}", shell=True)
                if delay_seconds > 0:
                    return {"success": True, "message": f"System shutdown scheduled in {delay_seconds} seconds, Sir."}
                return {"success": True, "message": "System is shutting down, Sir. Goodbye."}
            except Exception as e:
                return {"success": False, "message": f"Shutdown command failed: {e}"}
        return {"success": False, "message": "Shutdown is only supported on Windows."}

    def restart_pc(self, delay_seconds: int = 0) -> Dict[str, Any]:
        """Restarts the PC, optionally with a timer delay in seconds."""
        if self.is_windows:
            try:
                subprocess.run(f"shutdown /r /t {max(0, int(delay_seconds))}", shell=True)
                if delay_seconds > 0:
                    return {"success": True, "message": f"System restart scheduled in {delay_seconds} seconds, Sir."}
                return {"success": True, "message": "System is restarting, Sir."}
            except Exception as e:
                return {"success": False, "message": f"Restart command failed: {e}"}
        return {"success": False, "message": "Restart is only supported on Windows."}

    def cancel_shutdown(self) -> Dict[str, Any]:
        """Aborts any pending scheduled shutdown or restart."""
        if self.is_windows:
            try:
                subprocess.run("shutdown /a", shell=True, capture_output=True)
                return {"success": True, "message": "Scheduled shutdown or restart has been cancelled, Sir."}
            except Exception as e:
                return {"success": False, "message": f"Failed to cancel shutdown: {e}"}
        return {"success": False, "message": "Cancel shutdown is only supported on Windows."}

    def sign_out(self) -> Dict[str, Any]:
        """Signs out the current user session."""
        if self.is_windows:
            try:
                subprocess.run("shutdown /l", shell=True)
                return {"success": True, "message": "Signing out current user session, Sir."}
            except Exception as e:
                return {"success": False, "message": f"Sign out failed: {e}"}
        return {"success": False, "message": "Sign out is only supported on Windows."}

    # --- 2. Volume & Audio Control ---
    def set_volume(self, level: int) -> Dict[str, Any]:
        """Sets the system master volume percentage (0 - 100)."""
        level = max(0, min(100, int(level)))
        if self.is_windows:
            try:
                cmd = f'powershell -Command "$v = {level / 100.0}; Add-Type -TypeDefinition @\'\nusing System.Runtime.InteropServices;\n[Guid(\\"5CDF2C82-841E-4546-9722-0CF74078229A\\"), InterfaceType(ComInterfaceType.InterfaceIsIUnknown)]\npublic interface IAudioEndpointVolume {{\nint f(); int g(); int h(); int j();\nint SetMasterVolumeLevelScalar(float fLevel, System.Guid pguidEventContext);\n}}\n[Guid(\\"D666063F-1587-4E43-81F1-B948E807363F\\"), InterfaceType(ComInterfaceType.InterfaceIsIUnknown)]\npublic interface IMMDevice {{\nint Activate(ref System.Guid id, int clsCtx, int pActivationParams, out IAudioEndpointVolume aev);\n}}\n[Guid(\\"A95664D2-9614-4F35-A746-DE8DB63617E6\\"), InterfaceType(ComInterfaceType.InterfaceIsIUnknown)]\npublic interface IMMDeviceEnumerator {{\nint f();\nint GetDefaultAudioEndpoint(int dataFlow, int role, out IMMDevice endpoint);\n}}\n[ComImport, Guid(\\"BCDE0395-E52F-467C-8E3D-C4579291692E\\")] public class MMDevApi {{ }}\npublic class Audio {{\npublic static void SetVolume(float vol) {{\nvar enumerator = (IMMDeviceEnumerator)(new MMDevApi());\nIMMDevice dev = null;\nenumerator.GetDefaultAudioEndpoint(0, 1, out dev);\nvar iid = typeof(IAudioEndpointVolume).GUID;\nIAudioEndpointVolume ep = null;\ndev.Activate(ref iid, 23, 0, out ep);\nep.SetMasterVolumeLevelScalar(vol, System.Guid.Empty);\n}}\n}}\n\'@; [Audio]::SetVolume({level / 100.0})"'
                subprocess.run(cmd, shell=True, capture_output=True, timeout=5)
                return {"success": True, "level": level, "message": f"Master volume set to {level}%, Sir."}
            except Exception as e:
                return {"success": False, "message": f"Failed to set volume: {e}"}
        return {"success": False, "message": "Volume control is supported on Windows."}

    def volume_up(self, step: int = 10) -> Dict[str, Any]:
        """Increases system volume."""
        try:
            import pyautogui
            for _ in range(max(1, step // 2)):
                pyautogui.press('volumeup')
            return {"success": True, "message": f"Volume increased by {step}%, Sir."}
        except Exception:
            return self.set_volume(min(100, int(self.get_system_metrics().get('volume', 50)) + step))

    def volume_down(self, step: int = 10) -> Dict[str, Any]:
        """Decreases system volume."""
        try:
            import pyautogui
            for _ in range(max(1, step // 2)):
                pyautogui.press('volumedown')
            return {"success": True, "message": f"Volume decreased by {step}%, Sir."}
        except Exception:
            return self.set_volume(max(0, int(self.get_system_metrics().get('volume', 50)) - step))

    def mute_volume(self) -> Dict[str, Any]:
        """Mutes or unmutes system volume."""
        try:
            import pyautogui
            pyautogui.press('volumemute')
            return {"success": True, "message": "Toggled master volume mute, Sir."}
        except Exception as e:
            return {"success": False, "message": f"Failed to toggle mute: {e}"}

    # --- 3. Brightness Control ---
    def set_brightness(self, percentage: int) -> Dict[str, Any]:
        """Sets display brightness (0-100%)."""
        percentage = max(0, min(100, int(percentage)))
        if self.is_windows:
            try:
                cmd = f"powershell (Get-WmiObject -Namespace root/WMI -Class WmiMonitorBrightnessMethods).WmiSetBrightness(1,{percentage})"
                subprocess.run(cmd, shell=True, capture_output=True, timeout=5)
                return {"success": True, "brightness": percentage, "message": f"Display brightness set to {percentage}%, Sir."}
            except Exception as e:
                return {"success": False, "message": f"Brightness adjustment failed: {e}"}
        return {"success": False, "message": "Brightness control is only supported on Windows."}

    # --- 4. Window Management ---
    def list_open_windows(self) -> List[Dict[str, Any]]:
        """Lists active visible application windows."""
        windows = []
        if not self.is_windows:
            return windows
        try:
            import win32gui
            def enum_handler(hwnd, extra):
                if win32gui.IsWindowVisible(hwnd):
                    title = win32gui.GetWindowText(hwnd)
                    if title and not title.isspace() and len(title) > 1:
                        windows.append({
                            "hwnd": hwnd,
                            "title": title
                        })
            win32gui.EnumWindows(enum_handler, None)
        except Exception:
            # PowerShell fallback
            ps_cmd = 'powershell "Get-Process | Where-Object {$_.MainWindowTitle -ne \"\"} | Select-Object Id, ProcessName, MainWindowTitle | ConvertTo-Json"'
            try:
                res = subprocess.run(ps_cmd, shell=True, capture_output=True, text=True, timeout=5)
                if res.stdout.strip():
                    import json
                    data = json.loads(res.stdout)
                    if isinstance(data, dict):
                        data = [data]
                    for item in data:
                        windows.append({
                            "id": item.get("Id"),
                            "process": item.get("ProcessName"),
                            "title": item.get("MainWindowTitle")
                        })
            except Exception:
                pass
        return windows

    def switch_to_window(self, query: str) -> Dict[str, Any]:
        """Switches focus to an open window matching the title query."""
        if not self.is_windows:
            return {"success": False, "message": "Window switching is only supported on Windows."}
        try:
            import win32gui, win32con
            found_hwnd = None
            query_lower = query.lower()
            def enum_handler(hwnd, extra):
                nonlocal found_hwnd
                if win32gui.IsWindowVisible(hwnd):
                    title = win32gui.GetWindowText(hwnd).lower()
                    if query_lower in title:
                        found_hwnd = hwnd
            win32gui.EnumWindows(enum_handler, None)
            if found_hwnd:
                win32gui.ShowWindow(found_hwnd, win32con.SW_RESTORE)
                win32gui.SetForegroundWindow(found_hwnd)
                return {"success": True, "message": f"Brought window '{query}' to front, Sir."}
        except Exception:
            pass
        # PowerShell Fallback
        try:
            cmd = f"""powershell "$p = Get-Process | Where-Object {{$_.MainWindowTitle -like '*{query}*' -or $_.ProcessName -like '*{query}*' }} | Select-Object -First 1; if ($p) {{ (New-Object -ComObject WScript.Shell).AppActivate($p.Id) }}" """
            subprocess.run(cmd, shell=True, capture_output=True, timeout=5)
            return {"success": True, "message": f"Activated window for '{query}', Sir."}
        except Exception as e:
            return {"success": False, "message": f"Could not find window matching '{query}': {e}"}

    def minimize_window(self, query: Optional[str] = None) -> Dict[str, Any]:
        """Minimizes active window or a window matching query."""
        try:
            import pyautogui
            if not query:
                pyautogui.hotkey('win', 'down')
                return {"success": True, "message": "Active window minimized, Sir."}
            else:
                self.switch_to_window(query)
                pyautogui.hotkey('win', 'down')
                return {"success": True, "message": f"Minimized window matching '{query}', Sir."}
        except Exception as e:
            return {"success": False, "message": f"Failed to minimize window: {e}"}

    def maximize_window(self, query: Optional[str] = None) -> Dict[str, Any]:
        """Maximizes active window or a window matching query."""
        try:
            import pyautogui
            if not query:
                pyautogui.hotkey('win', 'up')
                return {"success": True, "message": "Active window maximized, Sir."}
            else:
                self.switch_to_window(query)
                pyautogui.hotkey('win', 'up')
                return {"success": True, "message": f"Maximized window matching '{query}', Sir."}
        except Exception as e:
            return {"success": False, "message": f"Failed to maximize window: {e}"}

    def close_window(self, query: Optional[str] = None) -> Dict[str, Any]:
        """Closes active window or an app by title/process name."""
        if query:
            return self.close_application(query)
        try:
            import pyautogui
            pyautogui.hotkey('alt', 'f4')
            return {"success": True, "message": "Closed active window, Sir."}
        except Exception as e:
            return {"success": False, "message": f"Failed to close window: {e}"}

    # --- 5. Process & Application Control ---
    def close_application(self, app_name: str, force: bool = False) -> Dict[str, Any]:
        """Closes an application gracefully or forcibly."""
        app_name_lower = app_name.lower().replace(".exe", "").strip()
        killed = 0
        for proc in psutil.process_iter(['pid', 'name', 'exe']):
            try:
                name = (proc.info['name'] or "").lower().replace(".exe", "")
                if app_name_lower in name or name in app_name_lower:
                    if force:
                        proc.kill()
                    else:
                        proc.terminate()
                    killed += 1
            except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
                continue
        if killed > 0:
            action = "Force closed" if force else "Closed"
            return {"success": True, "killed_count": killed, "message": f"{action} {killed} process(es) matching '{app_name}', Sir."}
        return {"success": False, "message": f"No running application found matching '{app_name}', Sir."}

    def get_high_resource_processes(self, limit: int = 5) -> Dict[str, Any]:
        """Finds applications consuming the highest CPU and RAM."""
        procs = []
        for proc in psutil.process_iter(['pid', 'name', 'cpu_percent', 'memory_percent', 'memory_info']):
            try:
                info = proc.info
                mem_mb = info['memory_info'].rss / (1024 * 1024) if info['memory_info'] else 0
                procs.append({
                    "pid": info['pid'],
                    "name": info['name'],
                    "cpu": proc.cpu_percent(interval=None),
                    "memory_mb": round(mem_mb, 1),
                    "memory_percent": round(info['memory_percent'] or 0, 1)
                })
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                continue

        top_cpu = sorted(procs, key=lambda x: x['cpu'], reverse=True)[:limit]
        top_ram = sorted(procs, key=lambda x: x['memory_mb'], reverse=True)[:limit]
        return {
            "top_cpu": top_cpu,
            "top_ram": top_ram
        }

    # --- 6. Hardware & Network Diagnostics ---
    def get_system_metrics(self) -> Dict[str, Any]:
        """Returns comprehensive real-time system performance metrics."""
        cpu = psutil.cpu_percent(interval=None)
        mem = psutil.virtual_memory()
        disk = psutil.disk_usage('C:' if self.is_windows else '/')
        battery = psutil.sensors_battery()
        
        # GPU metric query
        gpu_info = "N/A"
        try:
            gpu_res = subprocess.run("nvidia-smi --query-gpu=name,utilization.gpu,memory.used,memory.total --format=csv,noheader,nounits", shell=True, capture_output=True, text=True, timeout=2)
            if gpu_res.returncode == 0 and gpu_res.stdout.strip():
                parts = [p.strip() for p in gpu_res.stdout.split('\n')[0].split(',')]
                if len(parts) >= 4:
                    gpu_info = f"{parts[0]} ({parts[1]}% load, {parts[2]}/{parts[3]} MB VRAM)"
        except Exception:
            pass

        # Network status
        net_connected = False
        try:
            import socket
            socket.create_connection(("8.8.8.8", 53), timeout=2)
            net_connected = True
        except Exception:
            pass

        return {
            "cpu_percent": cpu,
            "ram_percent": mem.percent,
            "ram_used_gb": round(mem.used / (1024**3), 2),
            "ram_total_gb": round(mem.total / (1024**3), 2),
            "disk_percent": disk.percent,
            "disk_free_gb": round(disk.free / (1024**3), 2),
            "disk_total_gb": round(disk.total / (1024**3), 2),
            "battery_percent": round(battery.percent, 1) if battery else None,
            "battery_plugged": battery.power_plugged if battery else None,
            "gpu": gpu_info,
            "internet_connected": net_connected
        }

    def check_network_diagnostics(self) -> Dict[str, Any]:
        """Runs basic ping and network diagnostics."""
        results = {}
        # 1. Ping Google DNS
        try:
            ping_cmd = "ping -n 2 8.8.8.8" if self.is_windows else "ping -c 2 8.8.8.8"
            res = subprocess.run(ping_cmd, shell=True, capture_output=True, text=True, timeout=5)
            results["internet_ping"] = "Online (Latency normal)" if res.returncode == 0 else "Offline / High packet loss"
        except Exception:
            results["internet_ping"] = "Unreachable"

        # 2. Wi-Fi SSID
        if self.is_windows:
            try:
                wlan_res = subprocess.run("netsh wlan show interfaces", shell=True, capture_output=True, text=True, timeout=5)
                for line in wlan_res.stdout.split('\n'):
                    if "SSID" in line and "BSSID" not in line:
                        results["wifi_ssid"] = line.split(":", 1)[-1].strip()
                    elif "Signal" in line:
                        results["wifi_signal"] = line.split(":", 1)[-1].strip()
            except Exception:
                pass
        return results

pc_controller = PCController()
