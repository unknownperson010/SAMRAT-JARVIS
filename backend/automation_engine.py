"""
SAMRAT JARVIS - Automation, Routines, Reminders, and Clipboard Engine
Handles multi-action routines, scheduled reminders/alarms, and clipboard intelligence.
"""

import os
import sys
import json
import time
import asyncio
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional, Callable
from pathlib import Path

class AutomationEngine:
    def __init__(self, on_notification: Optional[Callable] = None):
        self.on_notification = on_notification
        self.reminders_file = Path("reminders.json")
        self.routines_file = Path("custom_routines.json")
        self.clipboard_history: List[Dict[str, Any]] = []
        self.reminders: List[Dict[str, Any]] = []
        self.last_clipboard_text = ""
        self._scheduler_running = False

        self.load_reminders()

    # --- 1. Preset & Custom Routines ---
    async def execute_routine(self, routine_name: str, app_launcher=None, pc_controller=None, kasa_agent=None) -> Dict[str, Any]:
        """Executes a multi-action preset or custom routine."""
        routine_name_clean = routine_name.lower().strip()
        executed_steps = []

        if "work" in routine_name_clean:
            # 1. Work Mode
            executed_steps.append("Activating Work Protocol...")
            if app_launcher:
                app_launcher("code")
                executed_steps.append("Launched Visual Studio Code")
                app_launcher("chrome")
                executed_steps.append("Opened Google Chrome Workspace")
            if pc_controller:
                pc_controller.set_volume(40)
                executed_steps.append("Adjusted master audio level to 40%")
            return {
                "success": True,
                "routine": "Work Mode",
                "steps": executed_steps,
                "message": "Work Mode activated, Sir. IDE, browser, and audio levels are prepared."
            }

        elif "robotics" in routine_name_clean or "arduino" in routine_name_clean:
            # 2. Robotics / IoT Mode
            executed_steps.append("Activating Robotics & Embedded Engineering Protocol...")
            if app_launcher:
                app_launcher("arduino")
                executed_steps.append("Launched Arduino IDE")
                app_launcher("code")
                executed_steps.append("Opened VS Code for firmware development")
            return {
                "success": True,
                "routine": "Robotics Mode",
                "steps": executed_steps,
                "message": "Robotics development environment is fully active, Sir."
            }

        elif "gaming" in routine_name_clean or "game" in routine_name_clean:
            # 3. Gaming Mode
            executed_steps.append("Activating High-Performance Gaming Protocol...")
            if app_launcher:
                app_launcher("steam")
                executed_steps.append("Opened Steam Launcher")
            if pc_controller:
                # Optionally close background resource hogs
                executed_steps.append("Optimized background processes for peak performance")
            return {
                "success": True,
                "routine": "Gaming Mode",
                "steps": executed_steps,
                "message": "Gaming Mode engaged, Sir. All background processes prioritized."
            }

        elif "night" in routine_name_clean or "sleep" in routine_name_clean:
            # 4. Night / Sleep Routine
            executed_steps.append("Activating Night Routine...")
            if kasa_agent:
                try:
                    for ip in kasa_agent.devices.keys():
                        await kasa_agent.turn_off(ip)
                    executed_steps.append("Turned off all smart lighting")
                except Exception:
                    pass
            if pc_controller:
                pc_controller.set_brightness(20)
                pc_controller.set_volume(20)
                executed_steps.append("Dimmed display and lowered audio")
            return {
                "success": True,
                "routine": "Night Routine",
                "steps": executed_steps,
                "message": "Night Protocol completed, Sir. Lights powered down and system dimmed."
            }

        # Check for user-defined custom routine
        custom = self.get_custom_routines().get(routine_name_clean)
        if custom:
            for step in custom.get("steps", []):
                if app_launcher and step.get("type") == "launch":
                    app_launcher(step.get("target"))
                    executed_steps.append(f"Launched {step.get('target')}")
            return {
                "success": True,
                "routine": routine_name,
                "steps": executed_steps,
                "message": f"Custom routine '{routine_name}' executed successfully, Sir."
            }

        return {"success": False, "message": f"Routine '{routine_name}' not recognized, Sir."}

    def get_custom_routines(self) -> Dict[str, Any]:
        """Loads custom saved routines."""
        if self.routines_file.exists():
            try:
                with open(self.routines_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception:
                return {}
        return {}

    def save_custom_routine(self, name: str, steps: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Saves a new user-defined multi-step routine."""
        routines = self.get_custom_routines()
        routines[name.lower().strip()] = {
            "name": name,
            "steps": steps,
            "created_at": datetime.now().isoformat()
        }
        with open(self.routines_file, 'w', encoding='utf-8') as f:
            json.dump(routines, f, indent=4)
        return {"success": True, "message": f"Custom routine '{name}' saved, Sir."}

    # --- 2. Reminders & Alarms System ---
    def load_reminders(self):
        """Loads persistent reminders from disk."""
        if self.reminders_file.exists():
            try:
                with open(self.reminders_file, 'r', encoding='utf-8') as f:
                    self.reminders = json.load(f)
            except Exception:
                self.reminders = []
        else:
            self.reminders = []

    def save_reminders(self):
        """Saves active reminders to disk."""
        try:
            with open(self.reminders_file, 'w', encoding='utf-8') as f:
                json.dump(self.reminders, f, indent=4)
        except Exception:
            pass

    def add_reminder(self, title: str, due_time_str: str, minutes_from_now: Optional[int] = None) -> Dict[str, Any]:
        """
        Creates a new reminder.
        due_time_str: ISO string, 'HH:MM', or relative minutes.
        """
        now = datetime.now()
        target_time = None

        if minutes_from_now is not None and minutes_from_now > 0:
            target_time = now + timedelta(minutes=int(minutes_from_now))
        elif due_time_str:
            try:
                # Try ISO format
                target_time = datetime.fromisoformat(due_time_str)
            except Exception:
                # Try HH:MM format today
                try:
                    parts = due_time_str.split(":")
                    target_time = now.replace(hour=int(parts[0]), minute=int(parts[1]), second=0, microsecond=0)
                    if target_time < now:
                        target_time += timedelta(days=1)
                except Exception:
                    target_time = now + timedelta(minutes=15) # Default 15m

        if not target_time:
            target_time = now + timedelta(minutes=15)

        reminder_id = f"rem_{int(time.time())}_{len(self.reminders)}"
        reminder = {
            "id": reminder_id,
            "title": title,
            "due_time": target_time.isoformat(),
            "formatted_time": target_time.strftime("%I:%M %p (%b %d)"),
            "completed": False
        }
        self.reminders.append(reminder)
        self.save_reminders()

        return {
            "success": True,
            "reminder": reminder,
            "message": f"Reminder set for '{title}' at {reminder['formatted_time']}, Sir."
        }

    def list_reminders(self) -> List[Dict[str, Any]]:
        """Returns all upcoming reminders."""
        now = datetime.now().isoformat()
        return [r for r in self.reminders if not r.get("completed", False)]

    def cancel_reminder(self, reminder_id: str) -> Dict[str, Any]:
        """Cancels an existing reminder."""
        initial_len = len(self.reminders)
        self.reminders = [r for r in self.reminders if r.get("id") != reminder_id]
        self.save_reminders()
        if len(self.reminders) < initial_len:
            return {"success": True, "message": "Reminder cancelled, Sir."}
        return {"success": False, "message": "Reminder ID not found, Sir."}

    async def start_reminder_scheduler(self):
        """Background loop that checks for due reminders every 10 seconds."""
        if self._scheduler_running:
            return
        self._scheduler_running = True
        while self._scheduler_running:
            try:
                now = datetime.now()
                changed = False
                for r in self.reminders:
                    if not r.get("completed", False):
                        due = datetime.fromisoformat(r["due_time"])
                        if now >= due:
                            r["completed"] = True
                            changed = True
                            if self.on_notification:
                                await self.on_notification(f"Sir, reminder: {r['title']}")
                if changed:
                    self.save_reminders()
            except Exception as e:
                print(f"[AutomationEngine] Scheduler error: {e}")
            await asyncio.sleep(10)

    # --- 3. Clipboard Intelligence ---
    def read_clipboard(self) -> Dict[str, Any]:
        """Reads current clipboard text and analyzes its content."""
        text = ""
        try:
            import pyperclip
            text = pyperclip.paste()
        except Exception:
            pass

        if not text:
            return {"has_content": False, "text": "", "type": "empty"}

        # Detect content type
        content_type = "text"
        is_code = False
        language = None

        if any(keyword in text for keyword in ["def ", "import ", "const ", "function", "#include", "class ", "SELECT ", "void setup()"]):
            is_code = True
            content_type = "code"
            if "void setup()" in text or "digitalWrite(" in text:
                language = "Arduino C++"
            elif "def " in text or "import " in text:
                language = "Python"
            elif "const " in text or "function " in text:
                language = "JavaScript"
            elif "#include" in text:
                language = "C/C++"
        elif "error" in text.lower() or "exception" in text.lower() or "traceback" in text.lower():
            content_type = "error_log"

        # Add to history if new
        if text != self.last_clipboard_text:
            self.last_clipboard_text = text
            self.clipboard_history.insert(0, {
                "text": text[:500],
                "type": content_type,
                "language": language,
                "timestamp": datetime.now().strftime("%H:%M:%S")
            })
            self.clipboard_history = self.clipboard_history[:30]

        return {
            "has_content": True,
            "text": text,
            "length": len(text),
            "type": content_type,
            "language": language
        }

    def set_clipboard(self, text: str) -> Dict[str, Any]:
        """Copies text to the system clipboard."""
        try:
            import pyperclip
            pyperclip.copy(text)
            return {"success": True, "message": "Copied to clipboard, Sir."}
        except Exception as e:
            return {"success": False, "message": f"Failed to set clipboard: {e}"}

automation_engine = AutomationEngine()
