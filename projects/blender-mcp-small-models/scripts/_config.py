"""Shared settings for the scripts in this folder. Everything can be overridden with environment variables."""
import os
import shutil
import sys
from pathlib import Path

PORT = os.environ.get("BLENDER_MCP_PORT", "9931")
STATE_DIR = Path(os.environ.get("BLENDER_SMALL_MODEL_STATE", Path.home() / ".cache" / "blender-mcp-small-models"))
TOKEN_FILE = STATE_DIR / "token"
OLLAMA_URL = os.environ.get("OLLAMA_URL", "http://127.0.0.1:11434")

# Tool groups advertised directly. Because every allowed group is also advertised, the server
# adds no discovery tools, and "scripting" is left out, so the model cannot run Python.
GROUPS = ("core", "modeling", "materials", "lighting", "rendering")

# System prompts. v0 is the benchmark's own discovery-oriented prompt (left unchanged).
PROMPTS = {
    "v0": None,
    "v1": (
        "You operate Blender through tools. Complete the user's task by calling the tools, "
        "then reply with the single word DONE."
    ),
    "v2": (
        "You control Blender by calling tools. Do exactly what the user asked, in order, then stop.\n"
        "- Put every detail from the task into the arguments: names, colors, sizes, positions.\n"
        "- Each step needs one call. If a call succeeded, never repeat it; go to the next step.\n"
        "- When every step has succeeded, reply with the single word DONE and call no more tools.\n"
        "- Use the bridge transport (the default); do not use headless."
    ),
}


def server_command() -> str:
    """The blender-mcp-server executable: $BLENDER_MCP_SERVER_BIN, else the one on PATH."""
    found = os.environ.get("BLENDER_MCP_SERVER_BIN") or shutil.which("blender-mcp-server")
    if not found:
        sys.exit("blender-mcp-server not found. Install it (pip install blender-mcp-server) "
                 "or set BLENDER_MCP_SERVER_BIN.")
    return found


def server_args() -> list[str]:
    return ["--profile", "compact", "--enable-groups", ",".join(GROUPS[1:]), "--allow-groups", ",".join(GROUPS)]


def server_env() -> dict[str, str]:
    return {**os.environ, "BLENDER_MCP_PORT": PORT, "BLENDER_MCP_TOKEN_FILE": str(TOKEN_FILE)}
