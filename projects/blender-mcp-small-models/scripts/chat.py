#!/usr/bin/env python3
"""Give a local Ollama model a task and let it drive Blender through the real blender-mcp-server.

  chat.py "Create a cube named Box"            one task
  chat.py -m qwen3:8b "Add a point light"      pick a model
  chat.py                                      interactive: type tasks, empty line quits

Each task starts a fresh conversation; the Blender scene carries over between tasks.
"""
import argparse
import asyncio
import json
import os
import sys
import urllib.error
import urllib.request

from _config import OLLAMA_URL, PROMPTS, server_args, server_command, server_env
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


class OllamaError(Exception):
    pass


def ollama(model, messages, tools, ctx):
    body = {"model": model, "messages": messages, "tools": tools, "stream": False, "think": False,
            "options": {"num_ctx": ctx, "temperature": 0, "seed": 0}}
    request = urllib.request.Request(f"{OLLAMA_URL}/api/chat", json.dumps(body).encode(),
                                     {"Content-Type": "application/json"})
    try:
        return json.load(urllib.request.urlopen(request, timeout=600))["message"]
    except urllib.error.HTTPError as error:
        detail = error.read().decode(errors="replace")[:300]
        hint = f"  ->  run: ollama pull {model}" if error.code == 404 else ""
        raise OllamaError(f"Ollama error {error.code}: {detail}{hint}") from None
    except urllib.error.URLError as error:
        raise OllamaError(f"Cannot reach Ollama at {OLLAMA_URL}: {error.reason}") from None


async def main(args):
    params = StdioServerParameters(command=server_command(), args=server_args(), env=server_env())
    async with stdio_client(params, errlog=open(os.devnull, "w")) as (read, write), ClientSession(read, write) as session:
        await session.initialize()
        tools = [{"type": "function", "function": {"name": t.name, "description": t.description,
                  "parameters": t.inputSchema}} for t in (await session.list_tools()).tools]
        print(f"[{args.model}: {len(tools)} tools]")
        tasks = [args.task] if args.task else iter(lambda: input("task> ").strip(), "")
        for task in tasks:
            messages = [{"role": "system", "content": PROMPTS[args.prompt]}, {"role": "user", "content": task}]
            for _ in range(args.max_turns):
                message = await asyncio.to_thread(ollama, args.model, messages, tools, args.ctx)
                messages.append(message)
                calls = message.get("tool_calls") or []
                if not calls:
                    # Some models leak their reasoning into the reply; show only what follows it.
                    print("model:", (message.get("content") or "").split("</think>")[-1].strip())
                    break
                for call in calls:
                    name, arguments = call["function"]["name"], call["function"]["arguments"]
                    result = await session.call_tool(name, arguments)
                    text = "\n".join(b.text for b in result.content if b.type == "text")
                    print(f"  {name}({json.dumps(arguments)}) -> {'ERROR ' if result.isError else ''}{text[:150]}")
                    messages.append({"role": "tool", "tool_name": name, "content": text})
            else:
                print("(stopped: turn limit)")


def leaves(error):
    return [x for sub in error.exceptions for x in leaves(sub)] if isinstance(error, BaseExceptionGroup) else [error]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("task", nargs="?")
    parser.add_argument("-m", "--model", default="qwen3:4b")
    parser.add_argument("--ctx", type=int, default=16384, help="context window in tokens (the tool list needs about 8k)")
    parser.add_argument("--max-turns", type=int, default=8)
    parser.add_argument("--prompt", choices=[k for k, v in PROMPTS.items() if v], default="v2")
    try:
        asyncio.run(main(parser.parse_args()))
    except BaseExceptionGroup as group:
        failures = [x for x in leaves(group) if isinstance(x, OllamaError)]
        if not failures:
            raise
        sys.exit(str(failures[0]))
    except OllamaError as failure:
        sys.exit(str(failure))
