"""
SAMRAT JARVIS - Computer Vision, Screen & Document Intelligence Agent
Screen capture, OCR, visual error analysis, document reading and summarization.
"""

import os
import sys
import io
import base64
import time
from pathlib import Path
from typing import Dict, List, Any, Optional
from PIL import Image
import mss

class VisionAgent:
    def __init__(self):
        self.screenshots_dir = Path("screenshots")
        self.screenshots_dir.mkdir(exist_ok=True)

    # --- 1. Screen Capture & Analysis ---
    def capture_screenshot(self, filename: Optional[str] = None) -> Dict[str, Any]:
        """Captures a full desktop screenshot and saves to disk."""
        if not filename:
            filename = f"screenshot_{int(time.time())}.png"
        if not filename.endswith(".png"):
            filename += ".png"
        
        target_path = self.screenshots_dir / filename
        try:
            with mss.mss() as sct:
                sct.shot(output=str(target_path))
            
            # Read image data for base64
            with open(target_path, "rb") as f:
                img_bytes = f.read()
            b64 = base64.b64encode(img_bytes).decode('utf-8')

            return {
                "success": True,
                "file_path": str(target_path),
                "filename": filename,
                "base64": b64,
                "message": f"Screenshot captured and saved to '{target_path.name}', Sir."
            }
        except Exception as e:
            return {"success": False, "message": f"Failed to capture screen: {e}"}

    # --- 2. Document Reading & Summarization ---
    def read_document(self, file_path: str, max_chars: int = 10000) -> Dict[str, Any]:
        """Reads and extracts text from plain text, markdown, code, or PDF documents."""
        p = Path(file_path)
        if not p.exists():
            return {"success": False, "message": f"Document not found: {file_path}"}

        ext = p.suffix.lower()
        content = ""

        try:
            if ext in [".txt", ".md", ".py", ".js", ".jsx", ".ts", ".tsx", ".cpp", ".c", ".h", ".ino", ".json", ".html", ".css", ".csv", ".log"]:
                with open(p, 'r', encoding='utf-8', errors='ignore') as f:
                    content = f.read(max_chars)
            elif ext == ".pdf":
                # Basic PDF extraction
                try:
                    import pypdf
                    reader = pypdf.PdfReader(str(p))
                    for page in reader.pages[:10]: # Read first 10 pages
                        content += page.extract_text() or ""
                        if len(content) >= max_chars:
                            break
                except Exception:
                    content = f"[PDF Preview] Binary PDF document '{p.name}' ({round(p.stat().st_size / 1024, 1)} KB)."
            else:
                with open(p, 'r', encoding='utf-8', errors='ignore') as f:
                    content = f.read(max_chars)

            return {
                "success": True,
                "filename": p.name,
                "path": str(p),
                "content": content,
                "char_count": len(content),
                "message": f"Loaded content from '{p.name}' ({len(content)} chars), Sir."
            }
        except Exception as e:
            return {"success": False, "message": f"Failed to read document: {e}"}

    # --- 3. Image Metadata & Search ---
    def get_image_info(self, image_path: str) -> Dict[str, Any]:
        """Returns resolution, format, and metadata of an image file."""
        p = Path(image_path)
        if not p.exists():
            return {"success": False, "message": f"Image not found: {image_path}"}
        try:
            with Image.open(p) as img:
                return {
                    "success": True,
                    "filename": p.name,
                    "format": img.format,
                    "width": img.width,
                    "height": img.height,
                    "mode": img.mode,
                    "size_kb": round(p.stat().st_size / 1024, 1)
                }
        except Exception as e:
            return {"success": False, "message": f"Failed to inspect image: {e}"}

vision_agent = VisionAgent()
