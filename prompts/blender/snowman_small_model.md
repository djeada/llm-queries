# Blender snowman in six short prompts (small local model)

> **Status:** experimental

A scene built step by step through the Blender MCP server by a small local model. The point is the shape of the
prompts: concrete names, explicit coordinates and at most about six tool calls each, so a 4B model stays reliable.
Background, measurements and failed variants are in the
[small-model project report](../../projects/blender-mcp-small-models/REPORT.md).

## Best for

- Demonstrating that a small local model can drive Blender through MCP tools
- Testing how a model handles explicit coordinates, naming and chained prompts
- A starting point for other small scenes, by swapping the object list

## Required input

- Blender with the MCP bridge add-on, and `blender-mcp-server` started with these 48 tools listed directly (no
  search tools, no Python): `--profile compact --enable-groups modeling,materials,lighting,rendering --allow-groups core,modeling,materials,lighting,rendering`
- A local model through Ollama with a 16,384 token context window and thinking off
- An empty scene (`scripts/scene.py reset`), because the prompts add to whatever is there
- Run the prompts **one at a time, in order**, as separate conversations; the scene carries over

## Expected output

An upright snowman of three white spheres (diameters 2, 1.4 and 1, centers at Z 1, 2.5 and 3.5), two black eyes and
an orange cone nose facing -Y on the top sphere, a red torus scarf between the top two spheres, a 12-unit ground
plane, a sun light aimed at the snowman, a light blue world color, and a camera that renders a 1280 x 720 still image.
After the six prompts, `scene.py show` lists ten objects: Bottom, Middle, Top, EyeL, EyeR, Nose, Scarf, Ground, Sun
and Cam, plus any duplicates (see Notes).

![Result](../../projects/blender-mcp-small-models/images/snowman-final-1280.png)

## Prompt

System prompt (used for every prompt below):

```text
You control Blender by calling tools. Do exactly what the user asked, in order, then stop.
- Put every detail from the task into the arguments: names, colors, sizes, positions.
- Each step needs one call. If a call succeeded, never repeat it; go to the next step.
- When every step has succeeded, reply with the single word DONE and call no more tools.
- Use the bridge transport (the default); do not use headless.
```

1. Body. Sizes are diameters.

```text
Create a white material named Snow. Create three spheres named Bottom, Middle and Top with sizes 2, 1.4 and 1, located at (0,0,1), (0,0,2.5) and (0,0,3.5). Assign Snow to all three.
```

2. Eyes.

```text
Create a black material named Coal. Create two spheres named EyeL and EyeR with size 0.14 at (-0.2,-0.45,3.6) and (0.2,-0.45,3.6) and assign Coal to both.
```

3. Nose. A cone points up by default; the rotation turns it to face -Y.

```text
Create an orange material named Carrot. Create a cone named Nose with size 0.2 at (0,-0.6,3.5), assign Carrot to it, then rotate Nose 90 degrees around the X axis.
```

4. Scarf.

```text
Create a red material named Wool. Create a torus named Scarf with size 0.9 at (0,0,3.0) and assign Wool to it.
```

5. Surroundings and light. The aimed sun and the world color matter: a sun pointing straight down leaves the upper
spheres in shadow.

```text
Create a plane named Ground with size 12. Create a sun light named Sun at (4,-4,6) that looks at (0,0,2) with energy 4. Set the world color to light blue [0.5, 0.7, 1.0].
```

6. Camera and render.

```text
Create a camera named Cam at (6,-9,3) that looks at (0,0,2) and make it the active camera. Then render a still image to /tmp/snowman3.png with resolution 1280 by 720.
```

## Notes

- **Tested:** `qwen3:4b` (Ollama 0.30.8, temperature 0, seed 0, thinking off), blender-mcp-server 0.3.0, Blender
  5.1.1, on 2026-12-01. All six prompts completed in 228 s in total (83, 32, 45, 19, 25 and 25 s; the first includes
  loading the model).
- **Not always clean.** In that run prompt 1 repeated itself once and left duplicate, unassigned Bottom.001,
  Middle.001 and Top.001 at the same positions; the render looked fine. In two earlier runs of the same prompt (with
  slightly different Z values) it was clean. If a prompt duplicates, run `scene.py reset` and start over.
- **Why six prompts.** The same scene as one prompt made the model start over after the last result and build it
  twice. Prompts of two to seven tool calls were reliable here.
- **Wording that matters.** `size` is the overall diameter. Saying "scale" made the model pass the number as `size`
  and leave the scale at 1.
- **Other models.** `qwen3:8b` also completed the basic tasks; `qwen2.5:7b` looped on multi-object prompts. See the
  report.
- The prompts do not use recipes or scripting, so they cannot build organic shapes.
