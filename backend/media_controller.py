"""
SAMRAT JARVIS - Media & Communication Controller
Media key simulation, Spotify/YouTube controls, and communication application dispatch.
"""

import os
import sys
import subprocess
import webbrowser
import urllib.parse
from typing import Dict, Any, Optional

class MediaController:
    def __init__(self):
        self.is_windows = sys.platform == 'win32'

    # --- 1. Media Key Playback Controls ---
    def media_play_pause(self) -> Dict[str, Any]:
        """Toggles play / pause on active media players."""
        try:
            import pyautogui
            pyautogui.press('playpause')
            return {"success": True, "message": "Toggled media playback, Sir."}
        except Exception as e:
            return {"success": False, "message": f"Media control failed: {e}"}

    def media_next(self) -> Dict[str, Any]:
        """Skips to the next track."""
        try:
            import pyautogui
            pyautogui.press('nexttrack')
            return {"success": True, "message": "Skipped to next track, Sir."}
        except Exception as e:
            return {"success": False, "message": f"Next track failed: {e}"}

    def media_previous(self) -> Dict[str, Any]:
        """Returns to the previous track."""
        try:
            import pyautogui
            pyautogui.press('prevtrack')
            return {"success": True, "message": "Returned to previous track, Sir."}
        except Exception as e:
            return {"success": False, "message": f"Previous track failed: {e}"}

    def media_stop(self) -> Dict[str, Any]:
        """Stops active media playback."""
        try:
            import pyautogui
            pyautogui.press('stop')
            return {"success": True, "message": "Stopped media playback, Sir."}
        except Exception as e:
            return {"success": False, "message": f"Stop failed: {e}"}

    # --- 2. YouTube & Music Search ---
    def search_youtube(self, query: str, auto_play: bool = True) -> Dict[str, Any]:
        """Searches YouTube and opens the results in the default browser."""
        clean_q = urllib.parse.quote_plus(query)
        url = f"https://www.youtube.com/results?search_query={clean_q}"
        try:
            webbrowser.open(url)
            return {"success": True, "url": url, "message": f"Searching YouTube for '{query}', Sir."}
        except Exception as e:
            return {"success": False, "message": f"Failed to open YouTube: {e}"}

    def play_spotify(self, track_or_artist: Optional[str] = None) -> Dict[str, Any]:
        """Launches Spotify or searches for a specific track/artist."""
        try:
            if track_or_artist:
                uri = f"spotify:search:{urllib.parse.quote(track_or_artist)}"
                subprocess.run(f"start {uri}", shell=True)
                return {"success": True, "message": f"Searching Spotify for '{track_or_artist}', Sir."}
            else:
                subprocess.run("start spotify:", shell=True)
                return {"success": True, "message": "Opened Spotify, Sir."}
        except Exception as e:
            return {"success": False, "message": f"Failed to launch Spotify: {e}"}

    # --- 3. Communication Dispatch ---
    def open_whatsapp_chat(self, phone_or_contact: str) -> Dict[str, Any]:
        """Opens WhatsApp Desktop to a chat or phone number."""
        try:
            clean = phone_or_contact.strip().replace(" ", "").replace("-", "")
            if clean.isdigit() or clean.startswith("+"):
                url = f"https://wa.me/{clean}"
                webbrowser.open(url)
            else:
                subprocess.run("start whatsapp:", shell=True)
            return {"success": True, "message": f"Opening WhatsApp chat for '{phone_or_contact}', Sir."}
        except Exception as e:
            return {"success": False, "message": f"Failed to open WhatsApp: {e}"}

    def open_email_client(self, recipient: Optional[str] = None, subject: Optional[str] = None) -> Dict[str, Any]:
        """Opens the default email client or compose window."""
        try:
            mailto = "mailto:"
            params = []
            if recipient:
                mailto += recipient
            if subject:
                params.append(f"subject={urllib.parse.quote(subject)}")
            if params:
                mailto += "?" + "&".join(params)
            webbrowser.open(mailto)
            return {"success": True, "message": "Opened mail client, Sir."}
        except Exception as e:
            return {"success": False, "message": f"Failed to open email: {e}"}

media_controller = MediaController()
