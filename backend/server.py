"""
SAMRAT JARVIS - Master Backend Server
FastAPI + Async Socket.IO supporting zero-lag audio streaming, 30-category capability dispatcher, and non-blocking system monitoring.
"""

import sys
import asyncio

# Fix for asyncio subprocess support on Windows
if sys.platform == 'win32':
    asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())

import datetime as _dt
if not hasattr(_dt, "UTC"):
    _dt.UTC = _dt.timezone.utc

import enum as _enum
if not hasattr(_enum, "StrEnum"):
    class _StrEnum(str, _enum.Enum):
        pass
    _enum.StrEnum = _StrEnum

if not hasattr(asyncio, "timeout"):
    try:
        import async_timeout
        asyncio.timeout = async_timeout.timeout
    except ImportError:
        pass

import socketio
import uvicorn
from fastapi import FastAPI
import threading
import os
import json
import time
import numpy as np
from datetime import datetime
from pathlib import Path
import signal

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

import Jarvis
from authenticator import FaceAuthenticator
from kasa_agent import KasaAgent
from pc_controller import pc_controller
from file_manager import file_manager
from automation_engine import automation_engine
from coding_robotics_agent import coding_robotics_agent
from vision_agent import vision_agent
from media_controller import media_controller

sio = socketio.AsyncServer(async_mode='asgi', cors_allowed_origins='*')
app = FastAPI()

@app.get("/status")
@app.get("/")
def get_status():
    return {
        "status": "online",
        "system": "SAMRAT JARVIS V2",
        "timestamp": datetime.now().isoformat(),
        "creator": "Samrat Prateek Raj"
    }

app_socketio = socketio.ASGIApp(sio, app)

def signal_handler(sig, frame):
    print(f"\n[SERVER] Shutdown signal {sig} received.")
    if audio_loop:
        try:
            audio_loop.stop()
        except Exception:
            pass
    os._exit(0)

signal.signal(signal.SIGINT, signal_handler)
signal.signal(signal.SIGTERM, signal_handler)

# Global Server State
audio_loop = None
loop_task = None
authenticator = None
kasa_agent = KasaAgent()
SETTINGS_FILE = "settings.json"

DEFAULT_SETTINGS = {
    "face_auth_enabled": False,
    "tool_permissions": {
        "generate_cad": True,
        "run_web_agent": True,
        "write_file": True,
        "read_directory": True,
        "read_file": True,
        "create_project": True,
        "switch_project": True,
        "list_projects": True,
        "get_daily_briefing": True,
        "toggle_dashboard": True,
        "change_language": True,
        "open_application": True,
        "execute_terminal_command": True,
        "take_screenshot": True,
        "get_system_info": True,
        "youtube_search": True,
        "whatsapp_call_desktop": True,
        "control_light": True,
        "iterate_cad": True,
        "print_stl": True,
        "discover_printers": True,
        "list_smart_devices": True
    },
    "printers": [],
    "kasa_devices": [],
    "camera_flipped": False,
    "language": "English",
    "persona": "Male",
    "voice": "Puck"
}

SETTINGS = DEFAULT_SETTINGS.copy()

def load_settings():
    global SETTINGS
    if os.path.exists(SETTINGS_FILE):
        try:
            with open(SETTINGS_FILE, 'r', encoding='utf-8') as f:
                loaded = json.load(f)
                for k, v in loaded.items():
                    if k == "tool_permissions" and isinstance(v, dict):
                        SETTINGS["tool_permissions"].update(v)
                    else:
                        SETTINGS[k] = v
        except Exception as e:
            print(f"Error loading settings: {e}")

def save_settings():
    try:
        with open(SETTINGS_FILE, 'w', encoding='utf-8') as f:
            json.dump(SETTINGS, f, indent=4)
    except Exception as e:
        print(f"Error saving settings: {e}")

load_settings()

@app.on_event("startup")
async def startup_event():
    print("[SERVER] Initializing SAMRAT JARVIS Subsystems...")
    asyncio.create_task(kasa_agent.initialize())
    asyncio.create_task(monitor_system_loop())

@sio.event
async def connect(sid, environ):
    print(f"[SERVER] Client connected: {sid}")
    await sio.emit('status', {'msg': 'Connected to SAMRAT JARVIS Backend'}, room=sid)
    await sio.emit('settings', SETTINGS, room=sid)
    await sio.emit('auth_status', {'authenticated': True}, room=sid)

@sio.event
async def disconnect(sid):
    print(f"[SERVER] Client disconnected: {sid}")

# Rate Limiter for Audio Visualizer (Zero Lag Optimization)
last_audio_emit_time = 0

@sio.event
async def start_audio(sid, data=None):
    global audio_loop, loop_task
    print("[SERVER] Starting Audio Loop...")

    device_index = data.get('device_index') if data else None
    device_name = data.get('device_name') if data else None

    if audio_loop and loop_task and not loop_task.done():
        await sio.emit('status', {'msg': 'Jarvis Already Running'})
        return

    # Zero-Lag Throttled Audio Visualization Emitter
    def on_audio_data(data_bytes):
        global last_audio_emit_time
        now = time.time()
        # Cap visualization emit to ~30 FPS
        if now - last_audio_emit_time < 0.033:
            return
        last_audio_emit_time = now

        try:
            # Downsample raw bytes to 32 normalized amplitude bins
            arr = np.frombuffer(data_bytes, dtype=np.int16)
            if len(arr) == 0:
                return
            # Compute amplitude spectrum / envelope
            chunk_step = max(1, len(arr) // 32)
            bins = [int(min(255, abs(int(np.mean(arr[i:i+chunk_step])) // 128))) for i in range(0, len(arr), chunk_step)[:32]]
            asyncio.create_task(sio.emit('audio_data', {'data': bins}))
        except Exception:
            pass

    def on_cad_data(data):
        asyncio.create_task(sio.emit('cad_data', data))

    def on_web_data(data):
        asyncio.create_task(sio.emit('browser_frame', data))

    def on_transcription(data):
        asyncio.create_task(sio.emit('transcription', data))

    def on_tool_confirmation(data):
        asyncio.create_task(sio.emit('tool_confirmation_request', data))

    def on_gui_command(cmd, val):
        if cmd == "toggle_dashboard":
            asyncio.create_task(sio.emit('toggle_gui', {'element': 'dashboard', 'visible': val}))
        elif cmd == "change_language":
            SETTINGS["language"] = val
            save_settings()
            asyncio.create_task(sio.emit('settings', SETTINGS))

    def on_cad_status(status):
        payload = status if isinstance(status, dict) else {'status': status}
        asyncio.create_task(sio.emit('cad_status', payload))

    def on_cad_thought(thought_text):
        asyncio.create_task(sio.emit('cad_thought', {'text': thought_text}))

    def on_project_update(project_name):
        asyncio.create_task(sio.emit('project_update', {'project': project_name}))

    def on_device_update(devices):
        asyncio.create_task(sio.emit('kasa_devices', devices))

    def on_task_progress(task_info):
        asyncio.create_task(sio.emit('task_progress', task_info))

    def on_error(msg):
        asyncio.create_task(sio.emit('error', {'msg': msg}))

    try:
        audio_loop = Jarvis.AudioLoop(
            video_mode="none",
            on_audio_data=on_audio_data,
            on_cad_data=on_cad_data,
            on_web_data=on_web_data,
            on_transcription=on_transcription,
            on_tool_confirmation=on_tool_confirmation,
            on_cad_status=on_cad_status,
            on_cad_thought=on_cad_thought,
            on_project_update=on_project_update,
            on_device_update=on_device_update,
            on_gui_command=on_gui_command,
            on_task_progress=on_task_progress,
            on_error=on_error,
            input_device_index=device_index,
            input_device_name=device_name,
            kasa_agent=kasa_agent,
            language=SETTINGS.get("language", "English"),
            persona=SETTINGS.get("persona", "Male"),
            voice_name=SETTINGS.get("voice", "Puck")
        )

        audio_loop.update_permissions(SETTINGS["tool_permissions"])
        if data and data.get('muted', False):
            audio_loop.set_paused(True)

        loop_task = asyncio.create_task(audio_loop.run())
        await sio.emit('status', {'msg': 'Jarvis Started'})
        asyncio.create_task(monitor_printers_loop())

    except Exception as e:
        print(f"[SERVER ERROR] Failed to start Jarvis: {e}")
        await sio.emit('error', {'msg': f"Failed to start: {str(e)}"})
        audio_loop = None

@sio.event
async def stop_audio(sid):
    global audio_loop
    if audio_loop:
        audio_loop.stop()
        audio_loop = None
        await sio.emit('status', {'msg': 'Jarvis Stopped'})

@sio.event
async def pause_audio(sid):
    if audio_loop:
        audio_loop.set_paused(True)
        await sio.emit('status', {'msg': 'Audio Paused'})

@sio.event
async def resume_audio(sid):
    if audio_loop:
        audio_loop.set_paused(False)
        await sio.emit('status', {'msg': 'Audio Resumed'})

@sio.event
async def emergency_stop(sid):
    """Instant Emergency Stop protocol."""
    global audio_loop
    print("[SERVER] EMERGENCY STOP TRIGGERED!")
    if audio_loop:
        audio_loop.clear_audio_queue()
        audio_loop.stop()
        audio_loop = None
    await sio.emit('status', {'msg': 'EMERGENCY STOP EXECUTED'})

@sio.event
async def user_input(sid, data):
    text = data.get('text', '').strip()
    if not text:
        return
    if audio_loop and audio_loop.session:
        if audio_loop.project_manager:
            audio_loop.project_manager.log_chat("User", text)
        await audio_loop.session.send(input=text, end_of_turn=True)

@sio.event
async def video_frame(sid, data):
    image_data = data.get('image')
    if image_data and audio_loop:
        asyncio.create_task(audio_loop.send_frame(image_data))

# --- Routine & Automation Events ---
@sio.event
async def trigger_routine(sid, data):
    routine_name = data.get('routine', '')
    res = await automation_engine.execute_routine(
        routine_name,
        app_launcher=Jarvis.launch_application,
        pc_controller=pc_controller,
        kasa_agent=kasa_agent
    )
    await sio.emit('status', {'msg': res['message']})

@sio.event
async def add_reminder(sid, data):
    res = automation_engine.add_reminder(
        data.get('title', ''),
        data.get('due_time', ''),
        data.get('minutes_from_now')
    )
    await sio.emit('status', {'msg': res['message']})
    await sio.emit('reminders_update', automation_engine.list_reminders())

@sio.event
async def get_reminders(sid):
    await sio.emit('reminders_update', automation_engine.list_reminders())

@sio.event
async def cancel_reminder(sid, data):
    res = automation_engine.cancel_reminder(data.get('id', ''))
    await sio.emit('status', {'msg': res['message']})
    await sio.emit('reminders_update', automation_engine.list_reminders())

@sio.event
async def get_clipboard(sid):
    res = await asyncio.to_thread(automation_engine.read_clipboard)
    await sio.emit('clipboard_data', res)

@sio.event
async def set_clipboard(sid, data):
    res = await asyncio.to_thread(automation_engine.set_clipboard, data.get('text', ''))
    await sio.emit('status', {'msg': res['message']})

# --- System Control & PC Diagnostics ---
@sio.event
async def pc_action(sid, data):
    action = data.get('action', '')
    if action == "lock":
        res = await asyncio.to_thread(pc_controller.lock_pc)
    elif action == "sleep":
        res = await asyncio.to_thread(pc_controller.sleep_pc)
    elif action == "restart":
        res = await asyncio.to_thread(pc_controller.restart_pc, data.get('delay', 0))
    elif action == "shutdown":
        res = await asyncio.to_thread(pc_controller.shutdown_pc, data.get('delay', 0))
    elif action == "cancel_shutdown":
        res = await asyncio.to_thread(pc_controller.cancel_shutdown)
    elif action == "set_volume":
        res = await asyncio.to_thread(pc_controller.set_volume, data.get('level', 50))
    elif action == "set_brightness":
        res = await asyncio.to_thread(pc_controller.set_brightness, data.get('level', 50))
    elif action == "clean_temp":
        res = await asyncio.to_thread(file_manager.clean_temp_files)
    elif action == "organize_downloads":
        res = await asyncio.to_thread(file_manager.organize_directory)
    else:
        res = {"success": False, "message": "Unknown action"}
    await sio.emit('status', {'msg': res.get('message', 'Action executed')})

@sio.event
async def search_pc_files(sid, data):
    query = data.get('query', '')
    ext = data.get('extension')
    results = await asyncio.to_thread(file_manager.search_files, query, extension=ext)
    await sio.emit('search_results', results)

@sio.event
async def generate_robotics(sid, data):
    res = await asyncio.to_thread(
        coding_robotics_agent.generate_robotics_code,
        board=data.get('board', 'esp32'),
        components=data.get('components', []),
        project_description=data.get('description', '')
    )
    await sio.emit('robotics_code_result', res)

# --- 3D CAD & Smart Home Handlers ---
@sio.event
async def generate_cad(sid, data):
    prompt = data.get('prompt', '')
    if audio_loop:
        asyncio.create_task(audio_loop.handle_cad_request(prompt))

@sio.event
async def iterate_cad(sid, data):
    prompt = data.get('prompt', '')
    if audio_loop:
        cad_output_dir = str(audio_loop.project_manager.get_current_project_path() / "cad")
        res = await audio_loop.cad_agent.iterate_prototype(prompt, output_dir=cad_output_dir)
        if res:
            await sio.emit('cad_data', res)

@sio.event
async def discover_kasa(sid):
    devices = await kasa_agent.discover_devices()
    await sio.emit('kasa_devices', devices)

@sio.event
async def control_kasa(sid, data):
    ip = data.get('ip')
    action = data.get('action')
    if action == "on":
        await kasa_agent.turn_on(ip)
    elif action == "off":
        await kasa_agent.turn_off(ip)
    elif action == "brightness":
        await kasa_agent.set_brightness(ip, data.get('value', 100))

@sio.event
async def discover_printers(sid):
    if audio_loop and audio_loop.printer_agent:
        printers = await audio_loop.printer_agent.discover_printers()
        await sio.emit('printer_list', printers)

@sio.event
async def get_settings(sid):
    await sio.emit('settings', SETTINGS)

@sio.event
async def update_settings(sid, data):
    SETTINGS.update(data)
    save_settings()
    if audio_loop:
        if "tool_permissions" in data:
            audio_loop.update_permissions(SETTINGS["tool_permissions"])
        if "language" in data:
            audio_loop.language = data["language"]
        if "persona" in data:
            audio_loop.persona = data["persona"]
        if "voice" in data:
            audio_loop.voice_name = data["voice"]
    await sio.emit('settings', SETTINGS)

# Non-Blocking System Monitor Loop
async def monitor_system_loop():
    while True:
        try:
            metrics = await asyncio.to_thread(pc_controller.get_system_metrics)
            stats = {
                "cpu": metrics["cpu_percent"],
                "ram": metrics["ram_percent"],
                "ram_total": metrics["ram_total_gb"] * 1024,
                "ram_available": metrics["ram_free_gb"] if "ram_free_gb" in metrics else 0,
                "disk": metrics["disk_percent"],
                "battery": metrics["battery_percent"],
                "battery_plugged": metrics["battery_plugged"],
                "gpu": metrics["gpu"],
                "internet": metrics["internet_connected"],
                "timestamp": datetime.now().strftime("%H:%M:%S")
            }
            await sio.emit('system_stats', stats)
        except Exception:
            pass
        await asyncio.sleep(2)

async def monitor_printers_loop():
    while audio_loop and audio_loop.printer_agent:
        try:
            agent = audio_loop.printer_agent
            if agent.printers:
                tasks = [agent.get_print_status(h) for h in agent.printers.keys()]
                results = await asyncio.gather(*tasks, return_exceptions=True)
                for res in results:
                    if res and not isinstance(res, Exception):
                        await sio.emit('print_status_update', res.to_dict())
        except Exception:
            pass
        await asyncio.sleep(3)

if __name__ == "__main__":
    host = os.environ.get("HOST", "0.0.0.0")
    port = int(os.environ.get("PORT", 8000))
    print(f"[SERVER] Launching SAMRAT JARVIS Backend on {host}:{port}")
    uvicorn.run("server:app_socketio", host=host, port=port, reload=False, loop="asyncio")
