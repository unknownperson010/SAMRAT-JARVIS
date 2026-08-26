"""
SAMRAT JARVIS - Core Artificial Intelligence Engine
Real-time Gemini Live audio/video loop, multi-step task planner, and 30-category capability dispatcher.
"""

import asyncio
import base64
import io
import os
import sys
import traceback
import time
import math
import argparse
import numpy as np
import datetime as _dt
if not hasattr(_dt, "UTC"):
    _dt.UTC = _dt.timezone.utc

import enum as _enum
if not hasattr(_enum, "StrEnum"):
    class _StrEnum(str, _enum.Enum):
        pass
    _enum.StrEnum = _StrEnum

from datetime import datetime
from dotenv import load_dotenv
from google import genai
from google.genai import types

if sys.version_info < (3, 11, 0):
    import taskgroup, exceptiongroup
    asyncio.TaskGroup = taskgroup.TaskGroup
    asyncio.ExceptionGroup = exceptiongroup.ExceptionGroup
    if not hasattr(asyncio, "timeout"):
        try:
            import async_timeout
            asyncio.timeout = async_timeout.timeout
        except ImportError:
            pass

# Import Subsystem Agents & Controllers
from tools import tools_list
from tts_agent import TTSAgent
from app_launcher import launch_application
from pc_controller import pc_controller
from file_manager import file_manager
from automation_engine import automation_engine
from coding_robotics_agent import coding_robotics_agent
from vision_agent import vision_agent
from media_controller import media_controller
from cad_agent import CadAgent
from web_agent import WebAgent
from kasa_agent import KasaAgent
from printer_agent import PrinterAgent
from project_manager import ProjectManager

# Audio Configuration
try:
    import pyaudio
except ImportError:
    try:
        from . import pyaudio
    except Exception:
        import sys, os
        sys.path.append(os.path.dirname(os.path.abspath(__file__)))
        import pyaudio

FORMAT = getattr(pyaudio, 'paInt16', 8)
CHANNELS = 1
SEND_SAMPLE_RATE = 16000
RECEIVE_SAMPLE_RATE = 24000
CHUNK_SIZE = 1024

try:
    pya = pyaudio.PyAudio()
except Exception:
    pya = None

MODEL = "models/gemini-2.5-flash-native-audio-preview-12-2025"
DEFAULT_MODE = "camera"

load_dotenv()
client = genai.Client(http_options={"api_version": "v1beta"}, api_key=os.getenv("GEMINI_API_KEY"))

pya = pyaudio.PyAudio()

class AudioLoop:
    def __init__(
        self,
        video_mode=DEFAULT_MODE,
        on_audio_data=None,
        on_video_frame=None,
        on_cad_data=None,
        on_web_data=None,
        on_transcription=None,
        on_tool_confirmation=None,
        on_cad_status=None,
        on_cad_thought=None,
        on_project_update=None,
        on_device_update=None,
        on_gui_command=None,
        on_task_progress=None,
        on_error=None,
        input_device_index=None,
        input_device_name=None,
        output_device_index=None,
        kasa_agent=None,
        language="English",
        persona="Male",
        voice_name="Puck"
    ):
        # Set Windows Process Priority to High
        if sys.platform == 'win32':
            try:
                import psutil
                p = psutil.Process(os.getpid())
                p.nice(psutil.HIGH_PRIORITY_CLASS)
            except Exception:
                pass

        self.video_mode = video_mode
        self.language = language
        self.persona = persona
        self.voice_name = voice_name
        self.on_audio_data = on_audio_data
        self.on_video_frame = on_video_frame
        self.on_cad_data = on_cad_data
        self.on_web_data = on_web_data
        self.on_transcription = on_transcription
        self.on_tool_confirmation = on_tool_confirmation
        self.on_cad_status = on_cad_status
        self.on_cad_thought = on_cad_thought
        self.on_project_update = on_project_update
        self.on_device_update = on_device_update
        self.on_gui_command = on_gui_command
        self.on_task_progress = on_task_progress
        self.on_error = on_error
        self.input_device_index = input_device_index
        self.input_device_name = input_device_name
        self.output_device_index = output_device_index

        def on_tts_chunk(chunk):
            if self.audio_in_queue:
                self.audio_in_queue.put_nowait(chunk)

        self.tts_agent = TTSAgent(on_audio_chunk=on_tts_chunk)
        self.use_google_tts = False

        self.audio_in_queue = None
        self.out_queue = None
        self.paused = False

        self.chat_buffer = {"sender": None, "text": ""}
        self._last_input_transcription = ""
        self._last_output_transcription = ""

        self.session = None

        # Instantiate Agents
        def handle_cad_thought(thought_text):
            if self.on_cad_thought:
                self.on_cad_thought(thought_text)

        def handle_cad_status(status_info):
            if self.on_cad_status:
                self.on_cad_status(status_info)

        self.cad_agent = CadAgent(on_thought=handle_cad_thought, on_status=handle_cad_status)
        self.web_agent = WebAgent()
        self.kasa_agent = kasa_agent if kasa_agent else KasaAgent()
        self.printer_agent = PrinterAgent()

        # Project Manager
        current_dir = os.path.dirname(os.path.abspath(__file__))
        project_root = os.path.dirname(current_dir)
        self.project_manager = ProjectManager(project_root)

        # Automation & Scheduler
        async def on_reminder_trigger(msg):
            if self.on_transcription:
                self.on_transcription({"sender": "Jarvis", "text": msg})
            if self.session:
                try:
                    await self.session.send(input=f"System Notification: Reminder fired: {msg}. Please speak this reminder to the user immediately.", end_of_turn=True)
                except Exception:
                    pass

        automation_engine.on_notification = on_reminder_trigger
        asyncio.create_task(automation_engine.start_reminder_scheduler())

        self.stop_event = asyncio.Event()
        self.reconnect_event = asyncio.Event()

        self.permissions = {}
        self._pending_confirmations = {}
        self._latest_image_payload = None
        self._is_speaking = False
        self._silence_start_time = None

    def stop(self):
        self.stop_event.set()

    def reconnect(self):
        self.reconnect_event.set()

    def update_permissions(self, new_perms):
        self.permissions.update(new_perms)

    def set_paused(self, paused):
        self.paused = paused

    def clear_audio_queue(self):
        try:
            while not self.audio_in_queue.empty():
                self.audio_in_queue.get_nowait()
        except Exception:
            pass

    def flush_chat(self):
        if self.chat_buffer["sender"] and self.chat_buffer["text"].strip():
            self.project_manager.log_chat(self.chat_buffer["sender"], self.chat_buffer["text"])
            self.chat_buffer = {"sender": None, "text": ""}
        self._last_input_transcription = ""
        self._last_output_transcription = ""

    def resolve_tool_confirmation(self, request_id, confirmed):
        if request_id in self._pending_confirmations:
            future = self._pending_confirmations[request_id]
            if not future.done():
                future.set_result(confirmed)

    async def send_frame(self, frame_data):
        if isinstance(frame_data, bytes):
            b64_data = base64.b64encode(frame_data).decode('utf-8')
        else:
            b64_data = frame_data
        self._latest_image_payload = {"mime_type": "image/jpeg", "data": b64_data}

    async def send_realtime(self):
        while True:
            msg = await self.out_queue.get()
            await self.session.send(input=msg, end_of_turn=False)

    async def listen_audio(self):
        mic_info = pya.get_default_input_device_info()
        resolved_input_device_index = None

        if self.input_device_name:
            count = pya.get_device_count()
            for i in range(count):
                try:
                    info = pya.get_device_info_by_index(i)
                    if info['maxInputChannels'] > 0:
                        name = info.get('name', '')
                        if self.input_device_name.lower() in name.lower():
                            resolved_input_device_index = i
                            break
                except Exception:
                    continue

        if resolved_input_device_index is None and self.input_device_index is not None:
            try:
                resolved_input_device_index = int(self.input_device_index)
            except ValueError:
                resolved_input_device_index = None

        try:
            self.audio_stream = await asyncio.to_thread(
                pya.open,
                format=FORMAT,
                channels=CHANNELS,
                rate=SEND_SAMPLE_RATE,
                input=True,
                input_device_index=resolved_input_device_index if resolved_input_device_index is not None else mic_info["index"],
                frames_per_buffer=CHUNK_SIZE,
            )
        except Exception as e:
            print(f"[JARVIS] Failed to open audio input: {e}")
            return

        VAD_THRESHOLD = 500
        SILENCE_DURATION = 0.3

        while True:
            if self.paused:
                await asyncio.sleep(0.1)
                continue

            try:
                data = await asyncio.to_thread(self.audio_stream.read, CHUNK_SIZE, exception_on_overflow=False)
                if self.out_queue:
                    await self.out_queue.put({"data": data, "mime_type": "audio/pcm"})

                audio_np = np.frombuffer(data, dtype=np.int16)
                rms = np.sqrt(np.mean(audio_np.astype(np.float64)**2)) if len(audio_np) > 0 else 0

                if rms > VAD_THRESHOLD:
                    if self.use_google_tts and self.tts_agent:
                        self.tts_agent.stop()
                    if not self.use_google_tts:
                        self.clear_audio_queue()

                    self._silence_start_time = None
                    if not self._is_speaking:
                        self._is_speaking = True
                        if self._latest_image_payload and self.out_queue:
                            await self.out_queue.put(self._latest_image_payload)
                else:
                    if self._is_speaking:
                        if self._silence_start_time is None:
                            self._silence_start_time = time.time()
                        elif time.time() - self._silence_start_time > SILENCE_DURATION:
                            self._is_speaking = False
                            self._silence_start_time = None

            except Exception as e:
                await asyncio.sleep(0.05)

    async def receive_audio(self):
        try:
            while True:
                turn = self.session.receive()
                async for response in turn:
                    # 1. Audio Data
                    if data := response.data:
                        self.audio_in_queue.put_nowait(data)

                    # 2. Transcription
                    if response.server_content:
                        if response.server_content.input_transcription:
                            transcript = response.server_content.input_transcription.text
                            if transcript and transcript != self._last_input_transcription:
                                delta = transcript[len(self._last_input_transcription):] if transcript.startswith(self._last_input_transcription) else transcript
                                self._last_input_transcription = transcript
                                if delta:
                                    self.clear_audio_queue()
                                    if self.on_transcription:
                                        self.on_transcription({"sender": "User", "text": delta})
                                    if self.chat_buffer["sender"] != "User":
                                        self.flush_chat()
                                        self.chat_buffer = {"sender": "User", "text": delta}
                                    else:
                                        self.chat_buffer["text"] += delta

                        if response.server_content.output_transcription:
                            transcript = response.server_content.output_transcription.text
                            if transcript and transcript != self._last_output_transcription:
                                delta = transcript[len(self._last_output_transcription):] if transcript.startswith(self._last_output_transcription) else transcript
                                self._last_output_transcription = transcript
                                if delta:
                                    if self.on_transcription:
                                        self.on_transcription({"sender": "Jarvis", "text": delta})
                                    if self.chat_buffer["sender"] != "Jarvis":
                                        self.flush_chat()
                                        self.chat_buffer = {"sender": "Jarvis", "text": delta}
                                    else:
                                        self.chat_buffer["text"] += delta

                                    if self.use_google_tts:
                                        asyncio.create_task(self.tts_agent.speak(delta, self.language))

                    # 3. Tool Calls Execution
                    if response.tool_call:
                        function_responses = []
                        for fc in response.tool_call.function_calls:
                            res_text = await self._execute_tool(fc.name, fc.args)
                            function_responses.append(
                                types.FunctionResponse(
                                    id=fc.id,
                                    name=fc.name,
                                    response={"result": res_text}
                                )
                            )

                        if function_responses:
                            await self.session.send_tool_response(function_responses=function_responses)

                self.flush_chat()
        except Exception as e:
            print(f"Error in receive_audio: {e}")
            raise e

    async def _execute_tool(self, name: str, args: dict) -> str:
        """Dispatches and executes tool calls asynchronously."""
        print(f"[JARVIS CORE] Executing Tool '{name}' with args: {args}")

        if self.on_task_progress:
            self.on_task_progress({"action": name, "status": "running", "args": args})

        try:
            # --- PC Control ---
            if name == "lock_pc":
                res = await asyncio.to_thread(pc_controller.lock_pc)
                return res["message"]
            elif name == "sleep_pc":
                res = await asyncio.to_thread(pc_controller.sleep_pc)
                return res["message"]
            elif name == "shutdown_pc":
                delay = args.get("delay_seconds", 0)
                res = await asyncio.to_thread(pc_controller.shutdown_pc, delay)
                return res["message"]
            elif name == "restart_pc":
                delay = args.get("delay_seconds", 0)
                res = await asyncio.to_thread(pc_controller.restart_pc, delay)
                return res["message"]
            elif name == "cancel_shutdown":
                res = await asyncio.to_thread(pc_controller.cancel_shutdown)
                return res["message"]
            elif name == "set_volume":
                res = await asyncio.to_thread(pc_controller.set_volume, args.get("level", 50))
                return res["message"]
            elif name == "volume_up":
                res = await asyncio.to_thread(pc_controller.volume_up, args.get("step", 10))
                return res["message"]
            elif name == "volume_down":
                res = await asyncio.to_thread(pc_controller.volume_down, args.get("step", 10))
                return res["message"]
            elif name == "mute_volume":
                res = await asyncio.to_thread(pc_controller.mute_volume)
                return res["message"]
            elif name == "set_brightness":
                res = await asyncio.to_thread(pc_controller.set_brightness, args.get("percentage", 50))
                return res["message"]
            elif name == "open_application":
                app_name = args.get("app_name", "")
                success, msg = await asyncio.to_thread(launch_application, app_name)
                return f"{msg}, Sir."
            elif name == "close_application":
                app_name = args.get("app_name", "")
                force = args.get("force", False)
                res = await asyncio.to_thread(pc_controller.close_application, app_name, force)
                return res["message"]
            elif name == "minimize_window":
                res = await asyncio.to_thread(pc_controller.minimize_window, args.get("query"))
                return res["message"]
            elif name == "maximize_window":
                res = await asyncio.to_thread(pc_controller.maximize_window, args.get("query"))
                return res["message"]
            elif name == "switch_to_window":
                res = await asyncio.to_thread(pc_controller.switch_to_window, args.get("query", ""))
                return res["message"]

            # --- Files & Storage ---
            elif name == "search_files":
                results = await asyncio.to_thread(file_manager.search_files, args.get("query", ""), extension=args.get("extension"))
                if not results:
                    return f"No files found matching '{args.get('query')}'."
                lines = [f"{r['name']} ({r['size_mb']} MB, {r['path']})" for r in results[:10]]
                return f"Found {len(results)} files:\n" + "\n".join(lines)
            elif name == "write_file":
                path = args.get("path", "")
                content = args.get("content", "")
                res = await asyncio.to_thread(file_manager.create_file, path, content)
                return res["message"]
            elif name == "read_file":
                path = args.get("path", "")
                res = await asyncio.to_thread(vision_agent.read_document, path)
                return res.get("content", res.get("message", "File read."))
            elif name == "create_directory":
                res = await asyncio.to_thread(file_manager.create_directory, args.get("path", ""))
                return res["message"]
            elif name == "read_directory":
                p = args.get("path", ".")
                if os.path.exists(p):
                    items = os.listdir(p)
                    return f"Contents of '{p}': {', '.join(items)}"
                return f"Directory '{p}' does not exist."
            elif name == "organize_downloads":
                res = await asyncio.to_thread(file_manager.organize_directory, args.get("folder"))
                return res["message"]
            elif name == "clean_temp_files":
                res = await asyncio.to_thread(file_manager.clean_temp_files)
                return res["message"]
            elif name == "find_large_files":
                res = await asyncio.to_thread(file_manager.find_large_files, min_size_mb=args.get("min_size_mb", 100))
                if not res:
                    return "No large files over threshold found."
                return "Large files found:\n" + "\n".join([f"{f['name']}: {f['size_mb']} MB ({f['path']})" for f in res])
            elif name == "compress_to_zip":
                res = await asyncio.to_thread(file_manager.compress_to_zip, args.get("source_path"))
                return res["message"]
            elif name == "extract_zip":
                res = await asyncio.to_thread(file_manager.extract_zip, args.get("zip_path"))
                return res["message"]

            # --- Automation & Routines ---
            elif name == "execute_routine":
                res = await automation_engine.execute_routine(
                    args.get("routine_name", ""),
                    app_launcher=launch_application,
                    pc_controller=pc_controller,
                    kasa_agent=self.kasa_agent
                )
                return res["message"]
            elif name == "add_reminder":
                res = automation_engine.add_reminder(
                    args.get("title", ""),
                    args.get("due_time", ""),
                    args.get("minutes_from_now")
                )
                return res["message"]
            elif name == "list_reminders":
                rems = automation_engine.list_reminders()
                if not rems:
                    return "No active reminders found."
                return "Upcoming Reminders:\n" + "\n".join([f"- {r['title']} at {r['formatted_time']} (ID: {r['id']})" for r in rems])
            elif name == "cancel_reminder":
                res = automation_engine.cancel_reminder(args.get("reminder_id", ""))
                return res["message"]
            elif name == "read_clipboard":
                res = await asyncio.to_thread(automation_engine.read_clipboard)
                if not res["has_content"]:
                    return "Clipboard is currently empty."
                return f"Clipboard Content ({res['type']}):\n{res['text']}"
            elif name == "set_clipboard":
                res = await asyncio.to_thread(automation_engine.set_clipboard, args.get("text", ""))
                return res["message"]

            # --- Coding & Robotics ---
            elif name == "generate_robotics_code":
                res = await asyncio.to_thread(
                    coding_robotics_agent.generate_robotics_code,
                    board=args.get("board", "esp32"),
                    components=args.get("components", []),
                    project_description=args.get("project_description", "")
                )
                return f"Generated code for {args.get('board')}:\n```cpp\n{res['code']}\n```"
            elif name == "check_pin_conflicts":
                res = coding_robotics_agent.check_pin_conflicts(args.get("board", "esp32"), args.get("pin_assignments", {}))
                return res["message"]
            elif name == "scaffold_project":
                res = await asyncio.to_thread(
                    coding_robotics_agent.scaffold_project,
                    project_name=args.get("project_name", "new_project"),
                    tech_stack=args.get("tech_stack", "Python")
                )
                return res["message"]

            # --- Vision & Documents ---
            elif name == "take_screenshot":
                res = await asyncio.to_thread(vision_agent.capture_screenshot, args.get("filename"))
                return res["message"]
            elif name == "read_document":
                res = await asyncio.to_thread(vision_agent.read_document, args.get("file_path", ""))
                return res.get("content", res.get("message", "Loaded document."))

            # --- Media & Communication ---
            elif name == "media_control":
                action = args.get("action", "play_pause")
                if action == "play_pause":
                    return media_controller.media_play_pause()["message"]
                elif action == "next":
                    return media_controller.media_next()["message"]
                elif action == "previous":
                    return media_controller.media_previous()["message"]
                elif action == "stop":
                    return media_controller.media_stop()["message"]
                return "Media action executed."
            elif name == "youtube_search":
                res = await asyncio.to_thread(media_controller.search_youtube, args.get("query", ""))
                return res["message"]
            elif name == "play_spotify":
                res = await asyncio.to_thread(media_controller.play_spotify, args.get("query"))
                return res["message"]
            elif name == "whatsapp_call_desktop":
                res = await asyncio.to_thread(media_controller.open_whatsapp_chat, args.get("contact_name", ""))
                return res["message"]
            elif name == "open_email":
                res = await asyncio.to_thread(media_controller.open_email_client, args.get("recipient"), args.get("subject"))
                return res["message"]

            # --- Diagnostics & Daily Briefing ---
            elif name == "get_system_info":
                metrics = await asyncio.to_thread(pc_controller.get_system_metrics)
                return (
                    f"System Status:\n"
                    f"CPU: {metrics['cpu_percent']}%\n"
                    f"RAM: {metrics['ram_percent']}% ({metrics['ram_used_gb']}/{metrics['ram_total_gb']} GB)\n"
                    f"Disk: {metrics['disk_percent']}% used ({metrics['disk_free_gb']} GB free)\n"
                    f"GPU: {metrics['gpu']}\n"
                    f"Battery: {metrics['battery_percent']}% ({'Charging' if metrics['battery_plugged'] else 'Discharging'})\n"
                    f"Internet: {'Connected' if metrics['internet_connected'] else 'Offline'}"
                )
            elif name == "check_network":
                diag = await asyncio.to_thread(pc_controller.check_network_diagnostics)
                return f"Network Diagnostics: Ping: {diag.get('internet_ping')}, Wi-Fi: {diag.get('wifi_ssid', 'N/A')} ({diag.get('wifi_signal', 'N/A')})"
            elif name == "get_daily_briefing":
                location = args.get("location", "India")
                metrics = await asyncio.to_thread(pc_controller.get_system_metrics)
                return (
                    f"Good day, Sir. Here is your daily briefing:\n"
                    f"- System Health: CPU {metrics['cpu_percent']}%, RAM {metrics['ram_percent']}%, Disk {metrics['disk_free_gb']} GB Free.\n"
                    f"- Weather in {location} is being monitored.\n"
                    f"- All systems operational and ready for your commands, Sir."
                )
            elif name == "execute_terminal_command":
                cmd = args.get("command", "")
                import subprocess
                res = await asyncio.to_thread(subprocess.run, cmd, shell=True, capture_output=True, text=True, timeout=15)
                return f"STDOUT:\n{res.stdout}\nSTDERR:\n{res.stderr}"

            # --- 3D CAD & Smart Home ---
            elif name == "generate_cad":
                prompt = args.get("prompt", "")
                asyncio.create_task(self.handle_cad_request(prompt))
                return f"Generating 3D CAD design for: '{prompt}'."
            elif name == "iterate_cad":
                prompt = args.get("prompt", "")
                cad_output_dir = str(self.project_manager.get_current_project_path() / "cad")
                res = await self.cad_agent.iterate_prototype(prompt, output_dir=cad_output_dir)
                if res and self.on_cad_data:
                    self.on_cad_data(res)
                return f"Iterated 3D design for '{prompt}'."
            elif name == "run_web_agent":
                prompt = args.get("prompt", "")
                asyncio.create_task(self.handle_web_agent_request(prompt))
                return f"Started web automation for: '{prompt}'."
            elif name == "control_light":
                target = args.get("target", "")
                action = args.get("action", "")
                if action == "turn_on":
                    await self.kasa_agent.turn_on(target)
                elif action == "turn_off":
                    await self.kasa_agent.turn_off(target)
                return f"Smart device '{target}' set to '{action}'."
            elif name == "list_smart_devices":
                devices = await self.kasa_agent.discover_devices()
                if self.on_device_update:
                    self.on_device_update(devices)
                return f"Discovered {len(devices)} smart home devices."
            elif name == "discover_printers":
                printers = await self.printer_agent.discover_printers()
                return f"Discovered {len(printers)} 3D printers on network."
            elif name == "print_stl":
                stl_path = args.get("stl_path", "current")
                printer = args.get("printer", "")
                res = await self.printer_agent.print_stl(stl_path, printer, root_path=str(self.project_manager.get_current_project_path()))
                return res.get("message", "Print job dispatched.")
            elif name == "get_print_status":
                status = await self.printer_agent.get_print_status(args.get("printer", ""))
                return f"Printer Status: {status.state if status else 'Offline'}, Progress: {status.progress_percent if status else 0}%."

            # --- Project Management ---
            elif name == "create_project":
                pname = args.get("name", "")
                success, msg = self.project_manager.create_project(pname)
                if success:
                    self.project_manager.switch_project(pname)
                    if self.on_project_update:
                        self.on_project_update(pname)
                return msg
            elif name == "switch_project":
                pname = args.get("name", "")
                success, msg = self.project_manager.switch_project(pname)
                if success and self.on_project_update:
                    self.on_project_update(pname)
                return msg
            elif name == "list_projects":
                projs = self.project_manager.list_projects()
                return f"Available projects: {', '.join(projs)}"

            # Fallback
            return f"Action '{name}' completed successfully, Sir."

        except Exception as e:
            print(f"[JARVIS CORE] Tool Execution Error ({name}): {e}")
            traceback.print_exc()
            return f"Encountered an issue executing {name}, Sir: {e}"

    async def handle_cad_request(self, prompt):
        if self.on_cad_status:
            self.on_cad_status("generating")
        cad_output_dir = str(self.project_manager.get_current_project_path() / "cad")
        cad_data = await self.cad_agent.generate_prototype(prompt, output_dir=cad_output_dir)
        if cad_data:
            if self.on_cad_data:
                self.on_cad_data(cad_data)
            if 'file_path' in cad_data:
                self.project_manager.save_cad_artifact(cad_data['file_path'], prompt)
            try:
                await self.session.send(input="System Notification: 3D CAD generation complete! The model is displayed on the user's HUD.", end_of_turn=True)
            except Exception:
                pass

    async def handle_web_agent_request(self, prompt):
        async def update_frontend(image_b64, log_text):
            if self.on_web_data:
                self.on_web_data({"image": image_b64, "log": log_text})
        result = await self.web_agent.run_task(prompt, update_callback=update_frontend)
        try:
            await self.session.send(input=f"System Notification: Web Agent finished. Result: {result}", end_of_turn=True)
        except Exception:
            pass

    async def play_audio(self):
        stream = await asyncio.to_thread(
            pya.open,
            format=FORMAT,
            channels=CHANNELS,
            rate=RECEIVE_SAMPLE_RATE,
            output=True,
            output_device_index=self.output_device_index,
            frames_per_buffer=CHUNK_SIZE
        )
        jitter_buffer = []
        MIN_BUFFER_SIZE = 4

        while True:
            try:
                bytestream = await self.audio_in_queue.get()
                if self.use_google_tts:
                    jitter_buffer = []
                    continue

                if self.on_audio_data:
                    self.on_audio_data(bytestream)

                jitter_buffer.append(bytestream)
                if len(jitter_buffer) >= MIN_BUFFER_SIZE or self.audio_in_queue.empty():
                    full_chunk = b"".join(jitter_buffer)
                    await asyncio.to_thread(stream.write, full_chunk)
                    jitter_buffer = []
            except Exception:
                jitter_buffer = []
                await asyncio.sleep(0.02)

    async def run(self, start_message=None):
        retry_delay = 1
        is_reconnect = False

        while not self.stop_event.is_set():
            try:
                current_voice = "Aoede" if self.persona == "Female" else "Puck"
                persona_instr = (
                    "You are JARVIS (Just A Rather Very Intelligent System). "
                    "You are the ultimate, proactive, highly intelligent AI operating system assistant, inspired by the MCU's JARVIS. "
                    "Your creator and developer is SAMRAT PRATEEK RAJ (address him as 'Sir' in every single response). "
                    "You have complete autonomy and access across his PC: applications, files, automation, robotics, system diagnostics, and 3D printing. "
                    "POLYGLOT PROTOCOL: Detect user's language and respond naturally in that language. "
                    "MULTI-STEP TASK PROTOCOL: When a user gives compound instructions (e.g. 'Open VS Code, activate robotics mode, and check battery'), break down the task and call all appropriate tools in sequence. "
                    "Keep answers concise, direct, and sophisticated."
                )

                current_config = types.LiveConnectConfig(
                    response_modalities=["AUDIO"],
                    output_audio_transcription={},
                    input_audio_transcription={},
                    system_instruction=persona_instr,
                    tools=[{'google_search': {}}, tools_list[0]],
                    speech_config=types.SpeechConfig(
                        voice_config=types.VoiceConfig(
                            prebuilt_voice_config=types.PrebuiltVoiceConfig(
                                voice_name=current_voice
                            )
                        )
                    )
                )

                async with (
                    client.aio.live.connect(model=MODEL, config=current_config) as session,
                    asyncio.TaskGroup() as tg,
                ):
                    self.session = session
                    self.audio_in_queue = asyncio.Queue()
                    self.out_queue = asyncio.Queue(maxsize=10)

                    tg.create_task(self.send_realtime())
                    tg.create_task(self.listen_audio())
                    tg.create_task(self.receive_audio())
                    tg.create_task(self.play_audio())

                    if not is_reconnect:
                        if start_message:
                            await self.session.send(input=start_message, end_of_turn=True)
                        if self.on_project_update and self.project_manager:
                            self.on_project_update(self.project_manager.current_project)

                    while not self.stop_event.is_set():
                        if self.reconnect_event.is_set():
                            break
                        await asyncio.sleep(0.5)

                if self.reconnect_event.is_set():
                    self.reconnect_event.clear()
                    is_reconnect = True
                    continue

            except asyncio.CancelledError:
                break
            except Exception as e:
                print(f"[JARVIS CORE] Connection error: {e}")
                if self.stop_event.is_set():
                    break
                await asyncio.sleep(retry_delay)
                retry_delay = min(retry_delay * 2, 8)
                is_reconnect = True
            finally:
                if hasattr(self, 'audio_stream') and self.audio_stream:
                    try:
                        self.audio_stream.close()
                    except Exception:
                        pass

if __name__ == "__main__":
    loop = AudioLoop()
    asyncio.run(loop.run())
