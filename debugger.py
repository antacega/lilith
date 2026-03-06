"""
Debugger utility script.

Provides a basic shell environment with module loading and command execution capabilities.
"""

import importlib
import logging
import subprocess
import traceback
from datetime import datetime
from typing import Dict, Any, Optional

import os

###############################################
# CONFIG
###############################################

API_KEY = os.getenv("DEBUGGER_ACCESS_KEY", "DEBUGGER_ACCESS_KEY")

MODULES = [
    "json",
    "math",
    "platform"
]

###############################################
# LOGGER (logcat style)
###############################################

logging.basicConfig(
    filename="debugger.log",
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s"
)

def logcat(tag: str, message: str) -> None:
    """Logs a message with a tag to both console and file."""
    log = f"{datetime.now()} | {tag} | {message}"
    print(log)
    logging.info(log)

###############################################
# AUTH
###############################################

def authenticate(key: str) -> bool:
    """Authenticates the user using the provided API key."""
    if key == API_KEY:
        logcat("AUTH", "Access granted")
        return True

    logcat("AUTH", "Access denied")
    return False

###############################################
# MODULE LOADER
###############################################

class ModuleManager:
    """Manages the dynamic loading of Python modules."""

    def __init__(self) -> None:
        self.modules: Dict[str, Any] = {}

    def load_modules(self) -> None:
        """Loads modules specified in the configuration."""
        for name in MODULES:
            try:
                module = importlib.import_module(name)
                self.modules[name] = module
                logcat("MODULE", f"Loaded {name}")
            except Exception as e:
                logcat("MODULE_ERROR", str(e))

###############################################
# COMMAND EXECUTOR
###############################################

class CommandRunner:
    """Executes shell commands."""

    def run(self, command: str) -> str:
        """Runs a given shell command and returns its output."""
        try:
            result = subprocess.check_output(
                command,
                shell=True,
                stderr=subprocess.STDOUT
            )
            output = result.decode()
            logcat("CMD", command)
            return output
        except subprocess.CalledProcessError as e:
            error_msg = f"Command '{command}' failed with exit status {e.returncode}:\n{e.output.decode() if e.output else ''}"
            logcat("CMD_ERROR", error_msg)
            return error_msg
        except Exception as e:
            logcat("CMD_ERROR", str(e))
            return str(e)

###############################################
# DEBUGGER CORE
###############################################

class DebuggerCore:
    """Core debugger system managing modules and command execution."""

    def __init__(self) -> None:
        self.module_manager = ModuleManager()
        self.runner = CommandRunner()

    def start(self) -> None:
        """Initializes and starts the debugger core."""
        logcat("SYSTEM", "Debugger starting")
        self.module_manager.load_modules()
        logcat("SYSTEM", "Debugger ready")

    def debug_exception(self, e: Exception) -> None:
        """Logs the traceback of an exception."""
        trace = traceback.format_exc()
        logcat("EXCEPTION", trace)

###############################################
# DEBUG SHELL
###############################################

def debug_shell(core: DebuggerCore) -> None:
    """Runs the interactive debug shell."""
    while True:
        try:
            cmd = input("debug> ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            break

        if not cmd:
            continue

        if cmd == "exit":
            break
        elif cmd == "modules":
            print(core.module_manager.modules)
        elif cmd.startswith("sudo "):
            command = cmd[5:]
            print(core.runner.run(f"sudo {command}"))
        elif cmd.startswith("chown "):
            parts = cmd.split()
            if len(parts) == 3:
                user = parts[1]
                path = parts[2]
                print(core.runner.run(f"chown {user} {path}"))
            else:
                print("Usage: chown <user> <path>")
        else:
            print(core.runner.run(cmd))

###############################################
# MAIN
###############################################

def main() -> None:
    """Main entry point for the debugger script."""
    try:
        key = input("API key: ")
    except (EOFError, KeyboardInterrupt):
        print("\nExiting...")
        return

    if not authenticate(key):
        print("Authentication failed")
        return

    core = DebuggerCore()
    core.start()
    debug_shell(core)

###############################################

if __name__ == "__main__":
    main()
