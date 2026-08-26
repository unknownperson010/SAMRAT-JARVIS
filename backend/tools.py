"""
SAMRAT JARVIS - Master Tool Declarations Schema
Comprehensive tool definitions across all 30 capability categories for Gemini Live.
"""

all_function_declarations = [
    # --- 1. PC Power & Session Control ---
    {
        "name": "lock_pc",
        "description": "Locks the Windows computer workstation immediately.",
        "parameters": {"type": "OBJECT", "properties": {}}
    },
    {
        "name": "sleep_pc",
        "description": "Puts the computer into sleep/suspend mode.",
        "parameters": {"type": "OBJECT", "properties": {}}
    },
    {
        "name": "shutdown_pc",
        "description": "Shuts down the PC. Can optionally set a delay in seconds.",
        "parameters": {
            "type": "OBJECT",
            "properties": {
                "delay_seconds": {"type": "INTEGER", "description": "Delay in seconds before shutdown (0 for instant)."}
            }
        }
    },
    {
        "name": "restart_pc",
        "description": "Restarts the PC. Can optionally set a delay in seconds.",
        "parameters": {
            "type": "OBJECT",
            "properties": {
                "delay_seconds": {"type": "INTEGER", "description": "Delay in seconds before restart (0 for instant)."}
            }
        }
    },
    {
        "name": "cancel_shutdown",
        "description": "Aborts any pending scheduled shutdown or restart.",
        "parameters": {"type": "OBJECT", "properties": {}}
    },

    # --- 2. Volume & Audio Control ---
    {
        "name": "set_volume",
        "description": "Sets master system volume percentage (0 to 100).",
        "parameters": {
            "type": "OBJECT",
            "properties": {
                "level": {"type": "INTEGER", "description": "Volume percentage from 0 to 100."}
            },
            "required": ["level"]
        }
    },
    {
        "name": "volume_up",
        "description": "Increases system volume.",
        "parameters": {
            "type": "OBJECT",
            "properties": {
                "step": {"type": "INTEGER", "description": "Step amount to increase (e.g. 10)."}
            }
        }
    },
    {
        "name": "volume_down",
        "description": "Decreases system volume.",
        "parameters": {
            "type": "OBJECT",
            "properties": {
                "step": {"type": "INTEGER", "description": "Step amount to decrease (e.g. 10)."}
            }
        }
    },
    {
        "name": "mute_volume",
        "description": "Toggles master audio mute/unmute.",
        "parameters": {"type": "OBJECT", "properties": {}}
    },
    {
        "name": "set_brightness",
        "description": "Sets screen brightness level from 0 to 100%.",
        "parameters": {
            "type": "OBJECT",
            "properties": {
                "percentage": {"type": "INTEGER", "description": "Brightness percentage from 0 to 100."}
            },
            "required": ["percentage"]
        }
    },

    # --- 3. Window & Application Management ---
    {
        "name": "open_application",
        "description": "Opens or launches any application, program, game, website, or tool (e.g. 'chrome', 'vs code', 'calculator', 'notepad', 'spotify', 'whatsapp', 'arduino', 'settings').",
        "parameters": {
            "type": "OBJECT",
            "properties": {
                "app_name": {"type": "STRING", "description": "The name or path of the program to launch."}
            },
            "required": ["app_name"]
        }
    },
    {
        "name": "close_application",
        "description": "Closes an active application or window by name.",
        "parameters": {
            "type": "OBJECT",
            "properties": {
                "app_name": {"type": "STRING", "description": "Name of the application to close."},
                "force": {"type": "BOOLEAN", "description": "True to force kill frozen applications."}
            },
            "required": ["app_name"]
        }
    },
    {
        "name": "minimize_window",
        "description": "Minimizes the active window or an application matching title query.",
        "parameters": {
            "type": "OBJECT",
            "properties": {
                "query": {"type": "STRING", "description": "Optional title or application name to minimize."}
            }
        }
    },
    {
        "name": "maximize_window",
        "description": "Maximizes the active window or a specific window matching query.",
        "parameters": {
            "type": "OBJECT",
            "properties": {
                "query": {"type": "STRING", "description": "Optional title or application name to maximize."}
            }
        }
    },
    {
        "name": "switch_to_window",
        "description": "Brings a running window matching query to the foreground.",
        "parameters": {
            "type": "OBJECT",
            "properties": {
                "query": {"type": "STRING", "description": "Title or app name to switch focus to."}
            },
            "required": ["query"]
        }
    },

    # --- 4. Smart File & Disk Management ---
    {
        "name": "search_files",
        "description": "Searches for files across the PC by filename or extension.",
        "parameters": {
            "type": "OBJECT",
            "properties": {
                "query": {"type": "STRING", "description": "File name search query."},
                "extension": {"type": "STRING", "description": "Optional file extension filter (e.g. 'pdf', 'py', 'ino', 'stl')."}
            }
        }
    },
    {
        "name": "write_file",
        "description": "Writes content to a file at the specified path.",
        "parameters": {
            "type": "OBJECT",
            "properties": {
                "path": {"type": "STRING", "description": "The destination file path."},
                "content": {"type": "STRING", "description": "The content to write to the file."}
            },
            "required": ["path", "content"]
        }
    },
    {
        "name": "read_file",
        "description": "Reads the content of a text or code file.",
        "parameters": {
            "type": "OBJECT",
            "properties": {
                "path": {"type": "STRING", "description": "Path of the file to read."}
            },
            "required": ["path"]
        }
    },
    {
        "name": "create_directory",
        "description": "Creates a new directory/folder.",
        "parameters": {
            "type": "OBJECT",
            "properties": {
                "path": {"type": "STRING", "description": "Path of the folder to create."}
            },
            "required": ["path"]
        }
    },
    {
        "name": "read_directory",
        "description": "Lists contents of a directory.",
        "parameters": {
            "type": "OBJECT",
            "properties": {
                "path": {"type": "STRING", "description": "Path of the directory to list."}
            },
            "required": ["path"]
        }
    },
    {
        "name": "organize_downloads",
        "description": "Automatically organizes Downloads or Desktop folder into categorized subfolders (Documents, Images, Code, Videos, Archives, Installers).",
        "parameters": {
            "type": "OBJECT",
            "properties": {
                "folder": {"type": "STRING", "description": "Optional folder to organize ('downloads' or 'desktop')."}
            }
        }
    },
    {
        "name": "clean_temp_files",
        "description": "Scans and cleans temporary cache and junk files from Windows temp directories.",
        "parameters": {"type": "OBJECT", "properties": {}}
    },
    {
        "name": "find_large_files",
        "description": "Scans for large files on the drive (e.g. >100MB) to help free disk space.",
        "parameters": {
            "type": "OBJECT",
            "properties": {
                "min_size_mb": {"type": "NUMBER", "description": "Minimum size in MB (default 100)."}
            }
        }
    },
    {
        "name": "compress_to_zip",
        "description": "Compresses a file or directory to a ZIP archive.",
        "parameters": {
            "type": "OBJECT",
            "properties": {
                "source_path": {"type": "STRING", "description": "File or folder path to compress."}
            },
            "required": ["source_path"]
        }
    },
    {
        "name": "extract_zip",
        "description": "Extracts a ZIP archive file.",
        "parameters": {
            "type": "OBJECT",
            "properties": {
                "zip_path": {"type": "STRING", "description": "Path of the ZIP file to extract."}
            },
            "required": ["zip_path"]
        }
    },

    # --- 5. Automation, Routines & Reminders ---
    {
        "name": "execute_routine",
        "description": "Triggers a preset multi-step routine such as 'Work Mode', 'Robotics Mode', 'Gaming Mode', or 'Night Routine'.",
        "parameters": {
            "type": "OBJECT",
            "properties": {
                "routine_name": {"type": "STRING", "description": "Name of the routine to execute (e.g. 'work', 'robotics', 'gaming', 'night')."}
            },
            "required": ["routine_name"]
        }
    },
    {
        "name": "add_reminder",
        "description": "Sets a reminder or alarm with title and time.",
        "parameters": {
            "type": "OBJECT",
            "properties": {
                "title": {"type": "STRING", "description": "The reminder description or note."},
                "minutes_from_now": {"type": "INTEGER", "description": "Optional time in minutes from now."},
                "due_time": {"type": "STRING", "description": "Optional exact time (e.g. '18:30' or '2026-08-27T10:00')."}
            },
            "required": ["title"]
        }
    },
    {
        "name": "list_reminders",
        "description": "Lists all upcoming active reminders and timers.",
        "parameters": {"type": "OBJECT", "properties": {}}
    },
    {
        "name": "cancel_reminder",
        "description": "Cancels an active reminder by ID.",
        "parameters": {
            "type": "OBJECT",
            "properties": {
                "reminder_id": {"type": "STRING", "description": "ID of the reminder to cancel."}
            },
            "required": ["reminder_id"]
        }
    },
    {
        "name": "read_clipboard",
        "description": "Reads and analyzes the current system clipboard text or copied code/error.",
        "parameters": {"type": "OBJECT", "properties": {}}
    },
    {
        "name": "set_clipboard",
        "description": "Copies text to the system clipboard.",
        "parameters": {
            "type": "OBJECT",
            "properties": {
                "text": {"type": "STRING", "description": "Text content to copy to clipboard."}
            },
            "required": ["text"]
        }
    },

    # --- 6. Coding & Robotics Assistant ---
    {
        "name": "generate_robotics_code",
        "description": "Generates verified embedded C++ code for Arduino, ESP32, ESP8266, sensors, OLED, servos, and Wi-Fi IoT servers.",
        "parameters": {
            "type": "OBJECT",
            "properties": {
                "board": {"type": "STRING", "description": "Target board ('esp32', 'arduino_uno', 'esp8266')."},
                "components": {"type": "ARRAY", "items": {"type": "STRING"}, "description": "List of hardware components (e.g. ['oled', 'ultrasonic', 'servo', 'wifi'])."},
                "project_description": {"type": "STRING", "description": "Detailed description of the robotics logic."}
            },
            "required": ["board"]
        }
    },
    {
        "name": "check_pin_conflicts",
        "description": "Analyzes hardware pin assignments for microcontrollers to prevent I2C, SPI, or strapping pin conflicts.",
        "parameters": {
            "type": "OBJECT",
            "properties": {
                "board": {"type": "STRING", "description": "Microcontroller board name."},
                "pin_assignments": {"type": "OBJECT", "description": "Key-value mapping of component to pin number."}
            },
            "required": ["board", "pin_assignments"]
        }
    },
    {
        "name": "scaffold_project",
        "description": "Generates complete multi-file project structures (files, folders, README, configurations).",
        "parameters": {
            "type": "OBJECT",
            "properties": {
                "project_name": {"type": "STRING", "description": "Name of the new project."},
                "tech_stack": {"type": "STRING", "description": "Tech stack (e.g. 'Python', 'Arduino C++', 'React Vite')."}
            },
            "required": ["project_name", "tech_stack"]
        }
    },

    # --- 7. Screen & Vision Intelligence ---
    {
        "name": "take_screenshot",
        "description": "Captures a full screenshot of the desktop for inspection or visual assistance.",
        "parameters": {
            "type": "OBJECT",
            "properties": {
                "filename": {"type": "STRING", "description": "Optional custom filename."}
            }
        }
    },
    {
        "name": "read_document",
        "description": "Reads and summarizes text from a document, PDF, markdown, or code file.",
        "parameters": {
            "type": "OBJECT",
            "properties": {
                "file_path": {"type": "STRING", "description": "Path to document file to read."}
            },
            "required": ["file_path"]
        }
    },

    # --- 8. Media & Communication ---
    {
        "name": "media_control",
        "description": "Controls active media playback (actions: 'play_pause', 'next', 'previous', 'stop').",
        "parameters": {
            "type": "OBJECT",
            "properties": {
                "action": {"type": "STRING", "description": "Action to perform: 'play_pause', 'next', 'previous', 'stop'."}
            },
            "required": ["action"]
        }
    },
    {
        "name": "youtube_search",
        "description": "Searches for a video on YouTube and opens the result.",
        "parameters": {
            "type": "OBJECT",
            "properties": {
                "query": {"type": "STRING", "description": "The search query for YouTube."}
            },
            "required": ["query"]
        }
    },
    {
        "name": "play_spotify",
        "description": "Launches Spotify or searches for an artist/track.",
        "parameters": {
            "type": "OBJECT",
            "properties": {
                "query": {"type": "STRING", "description": "Optional track or artist search query."}
            }
        }
    },
    {
        "name": "whatsapp_call_desktop",
        "description": "Initiates a WhatsApp call or chat to a contact on the PC.",
        "parameters": {
            "type": "OBJECT",
            "properties": {
                "contact_name": {"type": "STRING", "description": "The contact name or phone number."}
            },
            "required": ["contact_name"]
        }
    },
    {
        "name": "open_email",
        "description": "Opens default email client or draft compose window.",
        "parameters": {
            "type": "OBJECT",
            "properties": {
                "recipient": {"type": "STRING", "description": "Optional recipient email."},
                "subject": {"type": "STRING", "description": "Optional email subject."}
            }
        }
    },

    # --- 9. Hardware & Diagnostics ---
    {
        "name": "get_system_info",
        "description": "Returns real-time hardware status: CPU, GPU, RAM, Disk, Battery, and Network status.",
        "parameters": {"type": "OBJECT", "properties": {}}
    },
    {
        "name": "check_network",
        "description": "Checks internet connectivity, Wi-Fi SSID, signal, and latency.",
        "parameters": {"type": "OBJECT", "properties": {}}
    },
    {
        "name": "get_daily_briefing",
        "description": "Provides a comprehensive daily briefing with live news headlines, weather, and system health status.",
        "parameters": {
            "type": "OBJECT",
            "properties": {
                "location": {"type": "STRING", "description": "Location for weather info (e.g. 'India', 'New York')."}
            }
        }
    },
    {
        "name": "execute_terminal_command",
        "description": "Executes a safe shell command on the PC and returns the output.",
        "parameters": {
            "type": "OBJECT",
            "properties": {
                "command": {"type": "STRING", "description": "The command string to execute."}
            },
            "required": ["command"]
        }
    },
    {
        "name": "toggle_dashboard",
        "description": "Toggles visibility of the system performance dashboard on screen.",
        "parameters": {
            "type": "OBJECT",
            "properties": {
                "visible": {"type": "BOOLEAN", "description": "Whether dashboard is visible or hidden."}
            },
            "required": ["visible"]
        }
    },
    {
        "name": "change_language",
        "description": "Changes the primary communication language of Jarvis.",
        "parameters": {
            "type": "OBJECT",
            "properties": {
                "language": {"type": "STRING", "description": "Target language (e.g. 'Hindi', 'French', 'Spanish', 'Chinese', 'English')."}
            },
            "required": ["language"]
        }
    },
    {
        "name": "change_vocal_model",
        "description": "Toggles high-speed neural TTS vs standard Gemini voice.",
        "parameters": {
            "type": "OBJECT",
            "properties": {
                "enabled": {"type": "BOOLEAN", "description": "True for Google/Edge TTS, False for Gemini direct."}
            },
            "required": ["enabled"]
        }
    },

    # --- 10. 3D CAD, Printing & Smart Home ---
    {
        "name": "generate_cad",
        "description": "Generates a 3D CAD model based on a prompt.",
        "parameters": {
            "type": "OBJECT",
            "properties": {
                "prompt": {"type": "STRING", "description": "Description of the 3D model to generate."}
            },
            "required": ["prompt"]
        },
        "behavior": "NON_BLOCKING"
    },
    {
        "name": "iterate_cad",
        "description": "Modifies or iterates on the current CAD design based on user feedback.",
        "parameters": {
            "type": "OBJECT",
            "properties": {
                "prompt": {"type": "STRING", "description": "Modifications to apply to current 3D model."}
            },
            "required": ["prompt"]
        },
        "behavior": "NON_BLOCKING"
    },
    {
        "name": "run_web_agent",
        "description": "Opens browser and executes a multi-step web automation task.",
        "parameters": {
            "type": "OBJECT",
            "properties": {
                "prompt": {"type": "STRING", "description": "Detailed instructions for browser task."}
            },
            "required": ["prompt"]
        },
        "behavior": "NON_BLOCKING"
    },
    {
        "name": "control_light",
        "description": "Controls a smart light/plug device (turn_on, turn_off, set brightness/color).",
        "parameters": {
            "type": "OBJECT",
            "properties": {
                "target": {"type": "STRING", "description": "IP address or alias of device."},
                "action": {"type": "STRING", "description": "'turn_on', 'turn_off', or 'set'."},
                "brightness": {"type": "INTEGER", "description": "Brightness 0-100."},
                "color": {"type": "STRING", "description": "Color name or hex."}
            },
            "required": ["target", "action"]
        }
    },
    {
        "name": "list_smart_devices",
        "description": "Lists smart home devices on network.",
        "parameters": {"type": "OBJECT", "properties": {}}
    },
    {
        "name": "discover_printers",
        "description": "Discovers 3D printers on the local network.",
        "parameters": {"type": "OBJECT", "properties": {}}
    },
    {
        "name": "print_stl",
        "description": "Prints an STL model to a 3D printer.",
        "parameters": {
            "type": "OBJECT",
            "properties": {
                "stl_path": {"type": "STRING", "description": "Path to STL file or 'current'."},
                "printer": {"type": "STRING", "description": "Printer name or IP address."}
            },
            "required": ["stl_path", "printer"]
        }
    },
    {
        "name": "get_print_status",
        "description": "Gets current status of a 3D printer.",
        "parameters": {
            "type": "OBJECT",
            "properties": {
                "printer": {"type": "STRING", "description": "Printer name or IP."}
            },
            "required": ["printer"]
        }
    },
    {
        "name": "create_project",
        "description": "Creates a new organized project workspace.",
        "parameters": {
            "type": "OBJECT",
            "properties": {
                "name": {"type": "STRING", "description": "Name of the new project."}
            },
            "required": ["name"]
        }
    },
    {
        "name": "switch_project",
        "description": "Switches the active project context.",
        "parameters": {
            "type": "OBJECT",
            "properties": {
                "name": {"type": "STRING", "description": "Name of project to switch to."}
            },
            "required": ["name"]
        }
    },
    {
        "name": "list_projects",
        "description": "Lists all available project workspaces.",
        "parameters": {"type": "OBJECT", "properties": {}}
    }
]

tools_list = [{"function_declarations": all_function_declarations}]
