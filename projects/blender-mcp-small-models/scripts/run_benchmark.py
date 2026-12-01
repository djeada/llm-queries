#!/usr/bin/env python3
"""Score a local model on small Blender tasks, reusing blender-mcp-server's scripts/context_benchmark.py.

Needs BLENDER_MCP_REPO=/path/to/blender-mcp-server (for that script) and a running throwaway Blender
(start_blender.sh). Quality is the fraction of checks that pass *in the Blender scene*, not what the model says.

  run_benchmark.py --model qwen3:4b --budgets 16384 --max-turns 8 \\
      --tasks two-shapes,red-cube,basic-prop,add-light,export --json ../results/mine.json

This wrapper adds: --groups (which tool groups are listed directly), --prompt (v0|v1|v2, see _config.py),
--think (let the model reason first; off by default), --probe (keep the benchmark's 64k prompt probe, which makes
Ollama reload the model every turn and inflates times) and four extra tasks: two-shapes, red-cube, add-light, pillar.
All other options are passed to context_benchmark.py model mode.
"""
import argparse
import contextlib
import os
import sys
from pathlib import Path

from _config import GROUPS, PROMPTS, TOKEN_FILE

repo = os.environ.get("BLENDER_MCP_REPO")
if not repo:
    sys.exit("set BLENDER_MCP_REPO to your blender-mcp-server checkout")
sys.path.insert(0, str(Path(repo) / "scripts"))
os.environ.setdefault("BLENDER_MCP_PORT", os.environ.get("BLENDER_MCP_PORT", "9931"))
os.environ.setdefault("BLENDER_MCP_TOKEN_FILE", str(TOKEN_FILE))

import context_benchmark as cb  # noqa: E402
from blender_mcp_server.capabilities import Exposure  # noqa: E402
from blender_mcp_server.server import mcp  # noqa: E402
from mcp.shared.memory import create_connected_server_and_client_session  # noqa: E402

own = argparse.ArgumentParser(add_help=False)
own.add_argument("--groups", default=",".join(GROUPS), help="tool groups to list directly (default: %(default)s)")
own.add_argument("--prompt", choices=list(PROMPTS), default="v2")
own.add_argument("--think", action="store_true")
own.add_argument("--probe", action="store_true")
mine, rest = own.parse_known_args()
groups = mine.groups.split(",")

MATERIAL_COLOR = """
mats = [s.material for s in {obj}.material_slots if s.material] if {obj} else []
col = None
if mats:
    n = next((n for n in mats[0].node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None) if mats[0].use_nodes else None
    col = list(n.inputs['Base Color'].default_value) if n else list(mats[0].diffuse_color)
"""


@contextlib.asynccontextmanager
async def open_session(profile, metrics, *, allow_python=True):
    previous = mcp.exposure
    mcp.exposure = Exposure.create("compact", enable=groups, allow=groups)
    mcp._mcp_server._tool_cache.clear()
    try:
        async with create_connected_server_and_client_session(mcp) as client:
            yield cb.Session(client, metrics)
    finally:
        mcp.exposure = previous
        mcp._mcp_server._tool_cache.clear()


def tasks(export_path):
    found = cb_tasks(export_path)
    extra = (
        ("two-shapes", "Create a cube named Box and a sphere named Ball, then move Ball up by 2 units on the Z axis.",
         "box = bpy.data.objects.get('Box'); ball = bpy.data.objects.get('Ball')\n"
         "__result__ = {'box_is_mesh': bool(box and box.type == 'MESH'), 'ball_is_mesh': bool(ball and ball.type == 'MESH'),\n"
         "  'ball_up_2': bool(ball and abs(ball.location.z - 2) < 0.05)}"),
        ("red-cube", "Create a cube named Gift and give it a red material.",
         "o = bpy.data.objects.get('Gift')\n" + MATERIAL_COLOR.format(obj="o") +
         "__result__ = {'gift_is_mesh': bool(o and o.type == 'MESH'), 'has_material': bool(mats),\n"
         "  'is_red': bool(col and col[0] > 0.5 and col[1] < 0.3 and col[2] < 0.3)}"),
        ("pillar", "Create a cylinder named Pillar, move it to x=3, and scale it to be twice as tall.",
         "o = bpy.data.objects.get('Pillar')\n"
         "__result__ = {'pillar_is_mesh': bool(o and o.type == 'MESH'), 'at_x3': bool(o and abs(o.location.x - 3) < 0.05),\n"
         "  'twice_as_tall': bool(o and abs(o.scale.z - 2) < 0.05 and abs(o.scale.x - 1) < 0.05)}"),
        ("add-light", "Add a point light named Lamp at location (0, 0, 4).",
         "o = bpy.data.objects.get('Lamp')\n"
         "__result__ = {'lamp_is_light': bool(o and o.type == 'LIGHT'),\n"
         "  'is_point': bool(o and o.type == 'LIGHT' and o.data.type == 'POINT'),\n"
         "  'at_z4': bool(o and abs(o.location.z - 4) < 0.05 and abs(o.location.x) < 0.05 and abs(o.location.y) < 0.05)}"),
    )
    for task_id, prompt, checks in extra:
        found[task_id] = cb.Task(task_id, prompt, (), checks)
    return found


cb_tasks = cb._tasks
cb._tasks = tasks
cb.open_session = open_session

original_post = cb._post


def post(url, payload, timeout):
    if url.endswith("/api/chat"):
        payload = {**payload, "think": mine.think}
    return original_post(url, payload, timeout)


cb._post = post
if not mine.probe:
    cb.count_prompt_tokens = lambda *args, **kwargs: 0  # the 64k probe forces an Ollama model reload every turn
if PROMPTS[mine.prompt]:
    cb.SYSTEM_PROMPT = PROMPTS[mine.prompt]

if __name__ == "__main__":
    cb.main(["model", "--profiles", "compact", *rest])
