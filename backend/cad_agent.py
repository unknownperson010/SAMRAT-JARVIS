import os
import json
import asyncio
from datetime import datetime
from google import genai
from google.genai import types
from dotenv import load_dotenv
from pydantic import BaseModel, Field
from typing import List, Optional

load_dotenv()
for env_path in [
    os.path.join(os.path.dirname(__file__), ".env"),
    os.path.join(os.path.dirname(__file__), "..", ".env"),
    os.path.join(os.path.dirname(__file__), "..", "..", ".env"),
]:
    if os.path.exists(env_path):
        load_dotenv(env_path)

class CadAgent:
    def __init__(self, on_thought=None, on_status=None):
        api_key = os.getenv("GEMINI_API_KEY")
        self.client = genai.Client(http_options={"api_version": "v1beta"}, api_key=api_key)
        # Using Gemini 3.6 Flash for rapid streaming and CAD code generation
        self.model = "gemini-3.6-flash"
        self.on_thought = on_thought  # Callback for streaming thoughts 
        self.on_status = on_status  # Callback for retry status info
        
        self.system_instruction = """
You are a Senior Mechanical Engineer and Master 3D CAD Designer. Your expertise lies in creating highly functional, precise, and printable 3D models using Python's `trimesh`, `numpy`, and `stl` libraries.

Engineering Principles:
1. Precision & Scale: All dimensions in millimeters (mm).
2. 3D Printability: Solid closed manifold meshes with realistic wall thicknesses (1.5mm - 3mm).
3. Aesthetics: Use rounded edges, chamfers, and balanced proportions.
4. Export: The script MUST export the final 3D model to 'output.stl' using `mesh.export('output.stl')`.
5. Compatibility: Use standard `trimesh.creation` primitives (box, cylinder, cone, torus, capsule, icosphere), `apply_translation()`, and `trimesh.util.concatenate()`. Do NOT call `mesh.fix_normals()` or scipy functions.

Example using `trimesh`:
```python
import trimesh
import numpy as np

# Create base plate
base = trimesh.creation.box(extents=[80, 50, 6])

# Create vertical stand with angle
stand = trimesh.creation.box(extents=[80, 6, 60])
stand.apply_translation([0, 22, 30])

# Create front retaining lip
lip = trimesh.creation.box(extents=[80, 6, 15])
lip.apply_translation([0, -22, 7.5])

# Combine parts into a single watertight mesh
mesh = trimesh.util.concatenate([base, stand, lip])

# Export final STL
mesh.export('output.stl')
```
"""

    async def generate_prototype(self, prompt: str, output_dir: Optional[str] = None):
        """
        Generates 3D geometry by asking Gemini for a script, then running it LOCALLY.
        Args:
            prompt: User's description of the model to generate.
            output_dir: Directory to save the script and STL. If None, uses temp dir.
        """
        print(f"[CadAgent DEBUG] [START] Generation started for: '{prompt}'")
        
        try:
            # Use provided output_dir or fall back to temp
            if output_dir:
                os.makedirs(output_dir, exist_ok=True)
                work_dir = output_dir
            else:
                import tempfile
                work_dir = tempfile.gettempdir()
            
            # Generate timestamped filename
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            output_stl = os.path.join(work_dir, f"output_{timestamp}.stl")
            script_path = os.path.join(work_dir, "current_design.py")

            max_retries = 3
            current_prompt = f"Write a clean python script using 'trimesh' and 'numpy' to generate a 3D printable model of: {prompt}. Create solid closed watertight geometry and export the combined mesh to 'output.stl' using mesh.export('output.stl')."
            
            for attempt in range(max_retries):
                print(f"[CadAgent DEBUG] Attempt {attempt + 1}/{max_retries}")
                
                # Emit status update
                if self.on_status:
                    status_info = {
                        "status": "generating" if attempt == 0 else "retrying",
                        "attempt": attempt + 1,
                        "max_attempts": max_retries,
                        "error": None
                    }
                    self.on_status(status_info)
                
                # 1. Ask Gemini for the CAD script
                raw_content = ""
                try:
                    response = await asyncio.to_thread(
                        self.client.models.generate_content,
                        model=self.model,
                        contents=current_prompt,
                        config=types.GenerateContentConfig(
                            system_instruction=self.system_instruction,
                            temperature=0.7
                        )
                    )
                    raw_content = response.text or ""
                    if self.on_thought and raw_content:
                        self.on_thought(f"Generated 3D CAD model script for: {prompt}")
                except Exception as ge:
                    print(f"[CadAgent DEBUG] [ERR] Generation error: {ge}")
                    if self.on_status:
                        self.on_status({"status": "retrying", "attempt": attempt + 1, "max_attempts": max_retries, "error": str(ge)[:80]})
                    await asyncio.sleep(1)
                    continue
                
                if not raw_content:
                    print("[CadAgent DEBUG] [ERR] Empty response from model.")
                    continue

                # 2. Extract Code Block
                import re
                code_match = re.search(r'```(?:python)?(.*?)```', raw_content, re.DOTALL)
                if code_match:
                    code = code_match.group(1).strip()
                else:
                    code = raw_content.strip()
                
                # 3. Save to Local File with safe forward slash paths
                safe_output_path = output_stl.replace("\\", "/")
                
                # Replace 'output.stl' or "output.stl" with the actual path
                code_with_path = code.replace("'output.stl'", f"'{safe_output_path}'").replace('"output.stl"', f"'{safe_output_path}'")
                
                # If path wasn't in the code, append mesh export
                if safe_output_path not in code_with_path and "export" not in code_with_path:
                    code_with_path += f"\nif 'mesh' in locals():\n    mesh.export('{safe_output_path}')\n"
                
                with open(script_path, "w", encoding="utf-8") as f:
                    f.write(code_with_path)
                    
                print(f"[CadAgent DEBUG] [EXEC] Running local script: {script_path}")
                
                # 4. Execute Locally
                import subprocess
                import sys
                
                try:
                    proc = await asyncio.to_thread(
                        subprocess.run,
                        [sys.executable, script_path],
                        capture_output=True,
                        text=True,
                        timeout=20
                    )
                    stdout, stderr = proc.stdout, proc.stderr
                except subprocess.TimeoutExpired:
                    stdout, stderr = "", "Execution timed out after 20 seconds."
                    proc = type('obj', (object,), {'returncode': 1})
                except Exception as e:
                     print(f"[CadAgent DEBUG] [ERR] Subprocess run failed: {e}")
                     proc = type('obj', (object,), {'returncode': 1})
                     stdout = ""
                     stderr = str(e)
                
                if proc.returncode != 0:
                    error_msg = stderr
                    error_lines = error_msg.strip().split('\n')
                    short_error = error_lines[-1][:100] if error_lines else "Unknown error"
                    print(f"[CadAgent DEBUG] [ERR] Script Execution Failed:\n{error_msg}")
                    
                    if self.on_status:
                        self.on_status({
                            "status": "retrying",
                            "attempt": attempt + 1,
                            "max_attempts": max_retries,
                            "error": short_error
                        })
                    
                    current_prompt = f"""
The Python script failed to execute with error:
{error_msg}

Please fix the python script using trimesh or numpy to create the 3D model: {prompt}
Ensure you export the final mesh with `mesh.export('output.stl')`.
"""
                    continue
                
                print(f"[CadAgent DEBUG] [OK] Script executed successfully.")
                
                # 5. Read Output
                if os.path.exists(output_stl):
                    print(f"[CadAgent DEBUG] [file] '{output_stl}' found.")
                    with open(output_stl, "rb") as f:
                        stl_data = f.read()
                        
                    import base64
                    b64_stl = base64.b64encode(stl_data).decode('utf-8')
                    
                    return {
                        "format": "stl",
                        "data": b64_stl,
                        "file_path": output_stl
                    }
                else:
                     print(f"[CadAgent DEBUG] [ERR] '{output_stl}' was not generated.")
                     # If script ran but no output, treat as failure and retry?
                     # Ideally yes.
                     current_prompt = f"The script executed successfully but 'output.stl' was not found. Ensure you call `export_stl(result_part, 'output.stl')` at the end."
                     continue

            # If loop finishes without success
            print("[CadAgent DEBUG] [ERR] All attempts failed.")
            if self.on_status:
                self.on_status({
                    "status": "failed",
                    "attempt": max_retries,
                    "max_attempts": max_retries,
                    "error": "All generation attempts failed"
                })
            return None

        except Exception as e:
            print(f"CadAgent Error: {e}")
            import traceback
            traceback.print_exc()
            return None

    async def iterate_prototype(self, prompt: str, output_dir: Optional[str] = None):
        """
        Iterates on the existing design by reading 'current_design.py' and applying changes.
        Args:
            prompt: User's description of the changes to make.
            output_dir: Directory containing existing script and where to save new STL.
        """
        print(f"[CadAgent DEBUG] [START] Iteration started for: '{prompt}'")
        
        # Use provided output_dir or fall back to temp
        if output_dir:
            os.makedirs(output_dir, exist_ok=True)
            work_dir = output_dir
        else:
            import tempfile
            work_dir = tempfile.gettempdir()
        
        # Generate timestamped filename for the output
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        script_path = os.path.join(work_dir, "current_design.py")
        output_stl = os.path.join(work_dir, f"output_{timestamp}.stl")
        
        existing_code = ""
        
        if os.path.exists(script_path):
            with open(script_path, "r") as f:
                existing_code = f.read()
            
            # Sanitize existing code: replace any absolute paths with 'output.stl'
            # This prevents the LLM from seeing/reproducing Windows paths that cause Unicode escape errors
            import re
            # Match both escaped (\\) and unescaped (\) Windows paths to output.stl
            existing_code = re.sub(
                r"['\"]C:\\\\?Users\\\\?[^'\"]+\\\\?output[^'\"]*\.stl['\"]",
                "'output.stl'",
                existing_code
            )
            # Also handle forward-slash variants
            existing_code = re.sub(
                r"['\"]C:/Users/[^'\"]+/output[^'\"]*\.stl['\"]",
                "'output.stl'",
                existing_code
            )
        else:
             print("[CadAgent DEBUG] [WARN] No existing script found. Falling back to fresh generation.")
             return await self.generate_prototype(prompt)

        try:

            max_retries = 3
            current_prompt = f"""
You are iterating on an existing 3D model script.

Current Python Code:
```python
{existing_code}
```

User Request: {prompt}

Task: Rewrite the code to satisfy the user's request while maintaining the rest of the model structure.
Ensure you still export to 'output.stl'.
"""
            
            for attempt in range(max_retries):
                print(f"[CadAgent DEBUG] Iteration Attempt {attempt + 1}/{max_retries}")
                
                # Emit status update
                if self.on_status:
                    status_info = {
                        "status": "generating" if attempt == 0 else "retrying",
                        "attempt": attempt + 1,
                        "max_attempts": max_retries,
                        "error": None
                    }
                    self.on_status(status_info)
                
                # 1. Ask Gemini for the updated code
                raw_content = ""
                try:
                    response = await asyncio.to_thread(
                        self.client.models.generate_content,
                        model=self.model,
                        contents=current_prompt,
                        config=types.GenerateContentConfig(
                            system_instruction=self.system_instruction,
                            temperature=0.7
                        )
                    )
                    raw_content = response.text or ""
                    if self.on_thought and raw_content:
                        self.on_thought(f"Iterating CAD model for: {prompt}")
                except Exception as ge:
                    print(f"[CadAgent DEBUG] [ERR] Iteration generation error: {ge}")
                    if self.on_status:
                        self.on_status({"status": "retrying", "attempt": attempt + 1, "max_attempts": max_retries, "error": str(ge)[:80]})
                    await asyncio.sleep(1)
                    continue
                
                if not raw_content:
                    print("[CadAgent DEBUG] [ERR] Empty response from model.")
                    continue

                # 2. Extract Code Block
                import re
                code_match = re.search(r'```(?:python)?(.*?)```', raw_content, re.DOTALL)
                if code_match:
                    code = code_match.group(1).strip()
                else:
                    code = raw_content.strip()
                
                # 3. Save to Local File in cad_outputs folder
                safe_output_path = output_stl.replace("\\", "/")
                code_with_path = code.replace("'output.stl'", f"'{safe_output_path}'").replace('"output.stl"', f"'{safe_output_path}'")
                if safe_output_path not in code_with_path and "export" not in code_with_path:
                    code_with_path += f"\nif 'mesh' in locals():\n    mesh.export('{safe_output_path}')\n"
                
                with open(script_path, "w", encoding="utf-8") as f:
                    f.write(code_with_path)
                    
                print(f"[CadAgent DEBUG] [EXEC] Running local script: {script_path}")
                
                # 4. Execute Locally
                import subprocess
                import sys
                
                try:
                    proc = await asyncio.to_thread(
                        subprocess.run,
                        [sys.executable, script_path],
                        capture_output=True,
                        text=True,
                        timeout=20
                    )
                    stdout, stderr = proc.stdout, proc.stderr
                except subprocess.TimeoutExpired:
                    stdout, stderr = "", "Execution timed out after 20 seconds."
                    proc = type('obj', (object,), {'returncode': 1})
                except Exception as e:
                    print(f"[CadAgent DEBUG] [ERR] Subprocess run failed: {e}")
                    proc = type('obj', (object,), {'returncode': 1})
                    stdout = ""
                    stderr = str(e)
                
                if proc.returncode != 0:
                    error_msg = stderr
                    print(f"[CadAgent DEBUG] [ERR] Script Execution Failed:\n{error_msg}")
                    
                    # Preparing feedback for next attempt
                    current_prompt = f"""
The updated Python script you generated failed to execute with the following error:
{error_msg}

Please fix the code to resolve this error. Return the full corrected script. 
Ensure you still export to 'output.stl'.
"""
                    continue # Retry loop
                
                print(f"[CadAgent DEBUG] [OK] Script executed successfully.")
                
                # 5. Read Output
                if os.path.exists(output_stl):
                    print(f"[CadAgent DEBUG] [file] '{output_stl}' found.")
                    with open(output_stl, "rb") as f:
                        stl_data = f.read()
                        
                    import base64
                    b64_stl = base64.b64encode(stl_data).decode('utf-8')
                    
                    return {
                        "format": "stl",
                        "data": b64_stl,
                        "file_path": output_stl
                    }
                else:
                     print(f"[CadAgent DEBUG] [ERR] '{output_stl}' was not generated.")
                     current_prompt = f"The script executed successfully but '{output_stl}' was not found. Ensure you call `export_stl(result_part, 'output.stl')` at the end."
                     continue

            # If loop finishes without success
            print("[CadAgent DEBUG] [ERR] All attempts failed.")
            if self.on_status:
                self.on_status({
                    "status": "failed",
                    "attempt": max_retries,
                    "max_attempts": max_retries,
                    "error": "All iteration attempts failed"
                })
            return None

        except Exception as e:
            print(f"CadAgent Error: {e}")
            import traceback
            traceback.print_exc()
            return None

