#!/usr/bin/env python3
"""Inspect or empty the throwaway Blender scene without going through a model.

  scene.py show    list every object with location, scale, materials and modifiers
  scene.py reset   delete all objects, meshes, materials, lights, cameras and curves
"""
import asyncio
import os
import sys

from _config import PORT, TOKEN_FILE

os.environ.setdefault("BLENDER_MCP_PORT", PORT)
os.environ.setdefault("BLENDER_MCP_TOKEN_FILE", str(TOKEN_FILE))
from blender_mcp_server.connection import BlenderConnection  # noqa: E402  (reads the variables above)

RESET = """
for block in list(bpy.data.objects):
    bpy.data.objects.remove(block)
for kind in ('meshes', 'materials', 'lights', 'cameras', 'curves'):
    for block in list(getattr(bpy.data, kind)):
        getattr(bpy.data, kind).remove(block)
__result__ = 'empty'
"""
SHOW = """
rows = []
for o in bpy.context.scene.objects:
    mats = [s.material.name for s in o.material_slots if s.material]
    rows.append(f"{o.name:16} {o.type:7} loc={tuple(round(v, 2) for v in o.location)} "
                f"scale={tuple(round(v, 2) for v in o.scale)} mats={mats} mods={[m.type for m in o.modifiers]}")
__result__ = rows
"""


async def run(code):
    connection = BlenderConnection()
    try:
        outcome = await connection.send_command("python.execute", {"code": code})
    finally:
        await connection.disconnect()
    if outcome["error"]:
        sys.exit(outcome["error"])
    return outcome["result"]


if __name__ == "__main__":
    command = sys.argv[1] if len(sys.argv) > 1 else "show"
    if command == "reset":
        print(asyncio.run(run(RESET)))
    elif command == "show":
        print("\n".join(asyncio.run(run(SHOW))) or "(empty scene)")
    else:
        sys.exit(__doc__)
