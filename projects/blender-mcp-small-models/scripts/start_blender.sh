#!/bin/bash
# Starts a throwaway Blender (own preferences, port 9931) with the bridge add-on from a blender-mcp-server
# checkout. Your normal Blender is untouched.  Needs BLENDER_MCP_REPO=/path/to/blender-mcp-server.
set -eu
: "${BLENDER_MCP_REPO:?set BLENDER_MCP_REPO to your blender-mcp-server checkout}"
STATE="${BLENDER_SMALL_MODEL_STATE:-$HOME/.cache/blender-mcp-small-models}"
PORT="${BLENDER_MCP_PORT:-9931}"
mkdir -p "$STATE"
cat > "$STATE/start_addon.py" <<PY
import importlib.util, os, sys
d = "$BLENDER_MCP_REPO/addon"
spec = importlib.util.spec_from_file_location("blender_mcp_bridge", os.path.join(d, "__init__.py"), submodule_search_locations=[d])
m = importlib.util.module_from_spec(spec); sys.modules["blender_mcp_bridge"] = m
spec.loader.exec_module(m); m.register(); print("BRIDGE_READY", flush=True)
PY
rm -f "$STATE/blender.log"
BLENDER_USER_RESOURCES="$STATE/user" BLENDER_MCP_PORT="$PORT" BLENDER_MCP_TOKEN_FILE="$STATE/token" \
  setsid nohup "${BLENDER_BIN:-blender}" --factory-startup --python "$STATE/start_addon.py" > "$STATE/blender.log" 2>&1 &
for _ in $(seq 100); do
  if grep -q BRIDGE_READY "$STATE/blender.log" 2>/dev/null; then echo "Blender ready on port $PORT"; exit 0; fi
  sleep 0.3
done
echo "Blender did not start; see $STATE/blender.log" >&2
exit 1
