#!/bin/bash
# Stops only the throwaway Blender that start_blender.sh started (whatever listens on the port).
PORT="${BLENDER_MCP_PORT:-9931}"
pid=$(ss -ltnp 2>/dev/null | grep ":$PORT " | grep -o 'pid=[0-9]*' | cut -d= -f2 | head -1)
if [ -n "$pid" ]; then kill "$pid" && echo "stopped $pid"; else echo "nothing listening on $PORT"; fi
