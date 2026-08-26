"""
SAMRAT JARVIS - Coding & Robotics Embedded Agent
Specialist in multi-language software development, Arduino, ESP32/ESP8266, Raspberry Pi, and hardware pin mapping.
"""

import os
import sys
import json
from pathlib import Path
from typing import Dict, List, Any, Optional

class CodingRoboticsAgent:
    def __init__(self):
        # Microcontroller pin definitions for conflict validation
        self.pin_definitions = {
            "esp32": {
                "i2c": {"sda": 21, "scl": 22},
                "spi": {"mosi": 23, "miso": 19, "sck": 18, "cs": 5},
                "uart": {"tx": 1, "rx": 3, "tx2": 17, "rx2": 16},
                "dac": [25, 26],
                "adc": [32, 33, 34, 35, 36, 39],
                "strapping_avoid": [0, 2, 12, 15] # Boot pins to be cautious with
            },
            "arduino_uno": {
                "i2c": {"sda": "A4", "scl": "A5"},
                "spi": {"mosi": 11, "miso": 12, "sck": 13, "ss": 10},
                "uart": {"tx": 1, "rx": 0},
                "pwm": [3, 5, 6, 9, 10, 11],
                "analog": ["A0", "A1", "A2", "A3", "A4", "A5"]
            },
            "esp8266": {
                "i2c": {"sda": 4, "scl": 5}, # D2, D1
                "spi": {"mosi": 13, "miso": 12, "sck": 14, "cs": 15},
                "uart": {"tx": 1, "rx": 3}
            }
        }

    # --- 1. Arduino & Embedded Firmware Generator ---
    def generate_robotics_code(
        self,
        board: str = "esp32",
        components: Optional[List[str]] = None,
        project_description: str = ""
    ) -> Dict[str, Any]:
        """
        Generates robust, production-ready Arduino/ESP32 C++ firmware code.
        """
        board_clean = board.lower().strip()
        comp_list = [c.lower().strip() for c in (components or [])]
        
        includes = ["#include <Arduino.h>"]
        definitions = []
        setup_lines = ["  Serial.begin(115200);", "  delay(500);", '  Serial.println("[SYSTEM] Booting Robotics Firmware...");']
        loop_lines = []

        # 1. OLED Display (SSD1306)
        if any("oled" in c or "display" in c or "ssd1306" in c for c in comp_list):
            includes.extend(["#include <Wire.h>", "#include <Adafruit_GFX.h>", "#include <Adafruit_SSD1306.h>"])
            definitions.extend([
                "#define SCREEN_WIDTH 128",
                "#define SCREEN_HEIGHT 64",
                "#define OLED_RESET -1",
                "Adafruit_SSD1306 display(SCREEN_WIDTH, SCREEN_HEIGHT, &Wire, OLED_RESET);"
            ])
            setup_lines.extend([
                "  if(!display.begin(SSD1306_SWITCHCAPVCC, 0x3C)) {",
                '    Serial.println(F("[ERR] SSD1306 allocation failed"));',
                "  } else {",
                "    display.clearDisplay();",
                "    display.setTextSize(1);",
                "    display.setTextColor(WHITE);",
                "    display.setCursor(0, 10);",
                '    display.println("JARVIS ROBOTICS OK");',
                "    display.display();",
                "  }"
            ])

        # 2. Ultrasonic Sensor (HC-SR04)
        if any("ultrasonic" in c or "sonar" in c or "distance" in c or "hc-sr04" in c for c in comp_list):
            trig = 5 if "esp32" in board_clean else 9
            echo = 18 if "esp32" in board_clean else 10
            definitions.extend([
                f"#define TRIG_PIN {trig}",
                f"#define ECHO_PIN {echo}"
            ])
            setup_lines.extend([
                f"  pinMode(TRIG_PIN, OUTPUT);",
                f"  pinMode(ECHO_PIN, INPUT);"
            ])
            loop_lines.extend([
                "  // Ultrasonic Distance Measurement",
                "  digitalWrite(TRIG_PIN, LOW);",
                "  delayMicroseconds(2);",
                "  digitalWrite(TRIG_PIN, HIGH);",
                "  delayMicroseconds(10);",
                "  digitalWrite(TRIG_PIN, LOW);",
                "  long duration = pulseIn(ECHO_PIN, HIGH);",
                "  float distance_cm = duration * 0.034 / 2.0;",
                '  Serial.print("Distance: "); Serial.print(distance_cm); Serial.println(" cm");'
            ])

        # 3. Servo Motors
        if any("servo" in c for c in comp_list):
            includes.append("#include <ESP32Servo.h>" if "esp32" in board_clean else "#include <Servo.h>")
            definitions.extend([
                "Servo mainServo;",
                "#define SERVO_PIN 13" if "esp32" in board_clean else "#define SERVO_PIN 6"
            ])
            setup_lines.append("  mainServo.attach(SERVO_PIN);")
            loop_lines.extend([
                "  // Sweep Servo",
                "  mainServo.write(90);",
                "  delay(500);"
            ])

        # 4. Wi-Fi Web Server (ESP32 / ESP8266)
        if ("esp32" in board_clean or "esp8266" in board_clean) and any("wifi" in c or "iot" in c or "web" in c or "server" in c for c in comp_list):
            if "esp32" in board_clean:
                includes.extend(["#include <WiFi.h>", "#include <WebServer.h>"])
                definitions.extend([
                    'const char* ssid = "YOUR_WIFI_SSID";',
                    'const char* password = "YOUR_WIFI_PASSWORD";',
                    "WebServer server(80);"
                ])
            else:
                includes.extend(["#include <ESP8266WiFi.h>", "#include <ESP8266WebServer.h>"])
                definitions.extend([
                    'const char* ssid = "YOUR_WIFI_SSID";',
                    'const char* password = "YOUR_WIFI_PASSWORD";',
                    "ESP8266WebServer server(80);"
                ])
            
            definitions.extend([
                "void handleRoot() {",
                '  server.send(200, "text/html", "<h1>SAMRAT JARVIS - Robotics Controller Active</h1>");',
                "}"
            ])
            setup_lines.extend([
                "  WiFi.begin(ssid, password);",
                '  Serial.print("Connecting to WiFi");',
                "  while (WiFi.status() != WL_CONNECTED) {",
                "    delay(500);",
                '    Serial.print(".");',
                "  }",
                '  Serial.println(""); Serial.print("Connected! IP: "); Serial.println(WiFi.localIP());',
                '  server.on("/", handleRoot);',
                "  server.begin();"
            ])
            loop_lines.append("  server.handleClient();")

        # Assemble full C++ file
        if not loop_lines:
            loop_lines.append('  Serial.println("[HEARTBEAT] System nominal.");\n  delay(1000);')

        full_code = "// ==========================================================\n"
        full_code += f"// SAMRAT JARVIS - EMBEDDED FIRMWARE FOR {board.upper()}\n"
        full_code += f"// Project: {project_description or 'Autonomous Robotics Node'}\n"
        full_code += "// ==========================================================\n\n"
        full_code += "\n".join(dict.fromkeys(includes)) + "\n\n"
        if definitions:
            full_code += "\n".join(definitions) + "\n\n"
        full_code += "void setup() {\n" + "\n".join(setup_lines) + "\n}\n\n"
        full_code += "void loop() {\n" + "\n".join(loop_lines) + "\n}\n"

        return {
            "success": True,
            "board": board,
            "code": full_code,
            "pin_mapping": self.get_pin_mapping(board)
        }

    # --- 2. Pinout & Conflict Checker ---
    def get_pin_mapping(self, board: str = "esp32") -> Dict[str, Any]:
        """Returns verified hardware pin assignments."""
        b = board.lower()
        if "esp32" in b:
            return self.pin_definitions["esp32"]
        elif "uno" in b or "arduino" in b:
            return self.pin_definitions["arduino_uno"]
        elif "esp8266" in b or "nodemcu" in b:
            return self.pin_definitions["esp8266"]
        return self.pin_definitions["esp32"]

    def check_pin_conflicts(self, board: str, pin_assignments: Dict[str, Any]) -> Dict[str, Any]:
        """Checks for conflicting pin assignments on standard boards."""
        used_pins = {}
        conflicts = []

        for component, pin in pin_assignments.items():
            if pin in used_pins:
                conflicts.append(f"Conflict: Pin {pin} is assigned to both '{used_pins[pin]}' and '{component}'.")
            else:
                used_pins[pin] = component

        return {
            "has_conflicts": len(conflicts) > 0,
            "conflicts": conflicts,
            "message": "No pin conflicts detected, Sir." if not conflicts else "Pin conflicts found. Review assignments."
        }

    # --- 3. Full Project Scaffolding ---
    def scaffold_project(self, project_name: str, tech_stack: str, target_dir: Optional[str] = None) -> Dict[str, Any]:
        """Generates a complete multi-file project workspace template."""
        base_path = Path(target_dir) if target_dir else Path(f"projects/{project_name}")
        base_path.mkdir(parents=True, exist_ok=True)
        created_files = []

        # README.md
        readme = f"# {project_name}\n\nAutomated Project Workspace built by SAMRAT JARVIS.\n\n## Tech Stack\n- {tech_stack}\n\n## Getting Started\nExecute startup commands in terminal.\n"
        with open(base_path / "README.md", 'w', encoding='utf-8') as f:
            f.write(readme)
        created_files.append("README.md")

        # Python Project
        if "python" in tech_stack.lower():
            main_py = '"""\nMain entry point\n"""\n\ndef main():\n    print("SAMRAT JARVIS Project Running...")\n\nif __name__ == "__main__":\n    main()\n'
            with open(base_path / "main.py", 'w', encoding='utf-8') as f:
                f.write(main_py)
            with open(base_path / "requirements.txt", 'w', encoding='utf-8') as f:
                f.write("# Project dependencies\n")
            created_files.extend(["main.py", "requirements.txt"])

        # Arduino / ESP32 Project
        elif "arduino" in tech_stack.lower() or "esp32" in tech_stack.lower():
            firmware = self.generate_robotics_code(board="esp32" if "esp32" in tech_stack.lower() else "arduino_uno")
            with open(base_path / f"{project_name}.ino", 'w', encoding='utf-8') as f:
                f.write(firmware["code"])
            created_files.append(f"{project_name}.ino")

        return {
            "success": True,
            "project_path": str(base_path),
            "created_files": created_files,
            "message": f"Scaffolded project '{project_name}' with {len(created_files)} files, Sir."
        }

coding_robotics_agent = CodingRoboticsAgent()
