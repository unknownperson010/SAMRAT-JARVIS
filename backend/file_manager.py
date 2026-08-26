"""
SAMRAT JARVIS - Smart File & Disk Management Engine
Search, organize, clean, compress, duplicate detection, and file operations.
"""

import os
import sys
import shutil
import glob
import zipfile
import hashlib
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Any, Optional

class FileManager:
    def __init__(self):
        self.home_dir = Path.home()
        self.downloads_dir = self.home_dir / "Downloads"
        self.desktop_dir = self.home_dir / "Desktop"
        self.documents_dir = self.home_dir / "Documents"

    # --- 1. Smart PC Search ---
    def search_files(
        self,
        query: str,
        search_path: Optional[str] = None,
        extension: Optional[str] = None,
        max_results: int = 25
    ) -> List[Dict[str, Any]]:
        """
        Searches for files matching query and/or extension across user directories or specific paths.
        """
        results = []
        target_roots = []

        if search_path and os.path.exists(search_path):
            target_roots = [Path(search_path)]
        else:
            # Search common user roots first for maximum speed
            target_roots = [
                self.downloads_dir,
                self.desktop_dir,
                self.documents_dir,
                Path("E:/"),
                Path("D:/"),
                Path("C:/Users")
            ]
            target_roots = [p for p in target_roots if p.exists()]

        query_lower = query.lower() if query else ""
        ext_clean = extension.lower().strip('.') if extension else None

        for root in target_roots:
            try:
                for dirpath, dirnames, filenames in os.walk(root):
                    # Skip common noisy system/cache dirs
                    dirnames[:] = [d for d in dirnames if not d.startswith('.') and d.lower() not in [
                        'node_modules', '$recycle.bin', 'appdata', '__pycache__', 'system volume information'
                    ]]
                    
                    for fname in filenames:
                        fname_lower = fname.lower()
                        match = True
                        if query_lower and query_lower not in fname_lower:
                            match = False
                        if ext_clean and not fname_lower.endswith(f".{ext_clean}"):
                            match = False
                        
                        if match:
                            full_path = Path(dirpath) / fname
                            try:
                                stat = full_path.stat()
                                results.append({
                                    "name": fname,
                                    "path": str(full_path),
                                    "size_mb": round(stat.st_size / (1024 * 1024), 2),
                                    "modified": datetime.fromtimestamp(stat.st_mtime).strftime('%Y-%m-%d %H:%M')
                                })
                                if len(results) >= max_results:
                                    return results
                            except Exception:
                                continue
            except Exception:
                continue

        return results

    # --- 2. File & Directory CRUD ---
    def create_file(self, file_path: str, content: str = "") -> Dict[str, Any]:
        """Creates a new file with content, creating parent folders if needed."""
        try:
            target = Path(file_path)
            target.parent.mkdir(parents=True, exist_ok=True)
            with open(target, 'w', encoding='utf-8') as f:
                f.write(content)
            return {"success": True, "path": str(target), "message": f"File created at '{target}', Sir."}
        except Exception as e:
            return {"success": False, "message": f"Failed to create file: {e}"}

    def create_directory(self, dir_path: str) -> Dict[str, Any]:
        """Creates a new folder / directory."""
        try:
            target = Path(dir_path)
            target.mkdir(parents=True, exist_ok=True)
            return {"success": True, "path": str(target), "message": f"Folder created at '{target}', Sir."}
        except Exception as e:
            return {"success": False, "message": f"Failed to create folder: {e}"}

    def rename_item(self, source_path: str, new_name: str) -> Dict[str, Any]:
        """Renames a file or folder."""
        try:
            src = Path(source_path)
            if not src.exists():
                return {"success": False, "message": f"Source path does not exist: {source_path}"}
            dest = src.parent / new_name
            src.rename(dest)
            return {"success": True, "new_path": str(dest), "message": f"Renamed to '{dest.name}', Sir."}
        except Exception as e:
            return {"success": False, "message": f"Failed to rename: {e}"}

    def copy_item(self, source_path: str, dest_path: str) -> Dict[str, Any]:
        """Copies a file or folder."""
        try:
            src = Path(source_path)
            dest = Path(dest_path)
            if not src.exists():
                return {"success": False, "message": f"Source does not exist: {source_path}"}
            if src.is_dir():
                shutil.copytree(src, dest, dirs_exist_ok=True)
            else:
                dest.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(src, dest)
            return {"success": True, "message": f"Copied from '{src.name}' to '{dest}', Sir."}
        except Exception as e:
            return {"success": False, "message": f"Copy failed: {e}"}

    def move_item(self, source_path: str, dest_path: str) -> Dict[str, Any]:
        """Moves a file or directory."""
        try:
            src = Path(source_path)
            dest = Path(dest_path)
            if not src.exists():
                return {"success": False, "message": f"Source does not exist: {source_path}"}
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.move(str(src), str(dest))
            return {"success": True, "message": f"Moved '{src.name}' to '{dest}', Sir."}
        except Exception as e:
            return {"success": False, "message": f"Move failed: {e}"}

    def delete_item(self, target_path: str, permanent: bool = False) -> Dict[str, Any]:
        """Deletes a file or directory safely or permanently."""
        try:
            p = Path(target_path)
            if not p.exists():
                return {"success": False, "message": f"Target not found: {target_path}"}
            if p.is_dir():
                shutil.rmtree(p)
            else:
                p.unlink()
            return {"success": True, "message": f"Deleted '{p.name}' successfully, Sir."}
        except Exception as e:
            return {"success": False, "message": f"Deletion failed: {e}"}

    # --- 3. ZIP Compression & Extraction ---
    def compress_to_zip(self, source_path: str, output_zip_path: Optional[str] = None) -> Dict[str, Any]:
        """Compresses a file or directory to a ZIP archive."""
        try:
            src = Path(source_path)
            if not src.exists():
                return {"success": False, "message": f"Path not found: {source_path}"}
            if not output_zip_path:
                output_zip = src.with_suffix('.zip') if src.is_file() else src.parent / f"{src.name}.zip"
            else:
                output_zip = Path(output_zip_path)
            
            with zipfile.ZipFile(output_zip, 'w', zipfile.ZIP_DEFLATED) as zf:
                if src.is_dir():
                    for root, _, files in os.walk(src):
                        for file in files:
                            full_file = Path(root) / file
                            zf.write(full_file, full_file.relative_to(src))
                else:
                    zf.write(src, src.name)
            return {"success": True, "zip_path": str(output_zip), "message": f"Compressed to '{output_zip.name}', Sir."}
        except Exception as e:
            return {"success": False, "message": f"Compression failed: {e}"}

    def extract_zip(self, zip_path: str, extract_to: Optional[str] = None) -> Dict[str, Any]:
        """Extracts a ZIP archive."""
        try:
            z = Path(zip_path)
            if not z.exists() or not zipfile.is_zipfile(z):
                return {"success": False, "message": f"Invalid zip file: {zip_path}"}
            dest = Path(extract_to) if extract_to else z.parent / z.stem
            dest.mkdir(parents=True, exist_ok=True)
            with zipfile.ZipFile(z, 'r') as zf:
                zf.extractall(dest)
            return {"success": True, "extracted_to": str(dest), "message": f"Extracted archive to '{dest}', Sir."}
        except Exception as e:
            return {"success": False, "message": f"Extraction failed: {e}"}

    # --- 4. Organization of Downloads & Desktop ---
    def organize_directory(self, directory_path: Optional[str] = None) -> Dict[str, Any]:
        """Organizes a folder (e.g. Downloads or Desktop) into categorized subfolders."""
        target_dir = Path(directory_path) if directory_path else self.downloads_dir
        if not target_dir.exists():
            return {"success": False, "message": f"Directory not found: {target_dir}"}

        categories = {
            "Documents": [".pdf", ".docx", ".doc", ".txt", ".xlsx", ".pptx", ".csv"],
            "Images": [".jpg", ".jpeg", ".png", ".gif", ".webp", ".svg", ".bmp", ".ico"],
            "Code": [".py", ".js", ".jsx", ".ts", ".tsx", ".html", ".css", ".ino", ".cpp", ".c", ".h", ".json"],
            "Videos": [".mp4", ".mkv", ".mov", ".avi", ".flv", ".webm"],
            "Audio": [".mp3", ".wav", ".aac", ".flac", ".ogg", ".m4a"],
            "Archives": [".zip", ".rar", ".7z", ".tar", ".gz"],
            "Installers": [".exe", ".msi", ".bat", ".cmd", ".iso"]
        }

        moved_count = 0
        for item in target_dir.iterdir():
            if item.is_file() and not item.name.startswith('.'):
                ext = item.suffix.lower()
                target_cat = "Other"
                for cat, exts in categories.items():
                    if ext in exts:
                        target_cat = cat
                        break
                
                cat_dir = target_dir / target_cat
                cat_dir.mkdir(exist_ok=True)
                dest = cat_dir / item.name
                
                # Deduplicate name if file already exists in target
                if dest.exists():
                    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                    dest = cat_dir / f"{item.stem}_{timestamp}{item.suffix}"

                try:
                    shutil.move(str(item), str(dest))
                    moved_count += 1
                except Exception:
                    continue

        return {"success": True, "moved_count": moved_count, "message": f"Organized {moved_count} files in '{target_dir.name}', Sir."}

    # --- 5. Temporary & Large File Cleaner ---
    def clean_temp_files(self) -> Dict[str, Any]:
        """Scans and removes temporary files from Windows %TEMP%."""
        temp_paths = [Path(os.environ.get('TEMP', '')), Path(os.environ.get('TMP', ''))]
        cleaned_mb = 0
        deleted_count = 0

        for tpath in set(temp_paths):
            if not tpath or not tpath.exists():
                continue
            for item in tpath.iterdir():
                try:
                    if item.is_file():
                        size = item.stat().st_size
                        item.unlink()
                        cleaned_mb += size / (1024 * 1024)
                        deleted_count += 1
                    elif item.is_dir():
                        shutil.rmtree(item, ignore_errors=True)
                        deleted_count += 1
                except Exception:
                    continue

        return {
            "success": True,
            "deleted_count": deleted_count,
            "cleaned_mb": round(cleaned_mb, 2),
            "message": f"Cleaned {deleted_count} temporary items ({round(cleaned_mb, 1)} MB reclaimed), Sir."
        }

    def find_large_files(self, search_path: Optional[str] = None, min_size_mb: float = 100.0, limit: int = 15) -> List[Dict[str, Any]]:
        """Finds files larger than min_size_mb across user folders."""
        root = Path(search_path) if search_path and os.path.exists(search_path) else self.home_dir
        large_files = []
        min_bytes = min_size_mb * 1024 * 1024

        try:
            for dirpath, dirnames, filenames in os.walk(root):
                dirnames[:] = [d for d in dirnames if not d.startswith('.') and d.lower() not in ['appdata', 'node_modules', '$recycle.bin']]
                for f in filenames:
                    fp = Path(dirpath) / f
                    try:
                        sz = fp.stat().st_size
                        if sz >= min_bytes:
                            large_files.append({
                                "name": f,
                                "path": str(fp),
                                "size_mb": round(sz / (1024 * 1024), 1)
                            })
                    except Exception:
                        continue
        except Exception:
            pass

        return sorted(large_files, key=lambda x: x['size_mb'], reverse=True)[:limit]

file_manager = FileManager()
